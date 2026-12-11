"""Create review evidence; never label image statistics as an AI/authenticity detector."""
import io
import json
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .config import file_hash, fingerprint, finite_number, write_json


def probe(path):
    result = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams',
                             '-show_format', '-of', 'json', str(path)], capture_output=True, text=True, timeout=45)
    if result.returncode:
        raise ValueError('ffprobe could not read the first video stream')
    data = json.loads(result.stdout)
    stream = data['streams'][0]
    rotation = next((s.get('rotation', 0) for s in stream.get('side_data_list', []) if 'rotation' in s),
                    stream.get('tags', {}).get('rotate', 0))
    w, h = stream['width'], stream['height']
    if abs(float(rotation)) % 180 == 90:
        w, h = h, w
    return dict(width=w, height=h, duration=float(stream.get('duration') or data['format']['duration']),
                codec=stream.get('codec_name'), stream_index=stream['index'])


def frame(path, second):
    result = subprocess.run(['ffmpeg', '-v', 'error', '-threads', '2', '-filter_threads', '1',
        '-ss', f'{second:.6f}', '-i', str(path), '-map', '0:v:0', '-t', '1', '-frames:v', '1',
        '-vf', 'scale=960:960:force_original_aspect_ratio=decrease', '-f', 'image2pipe', '-c:v', 'png', '-'],
        capture_output=True, timeout=60)
    if result.returncode or not result.stdout:
        raise ValueError(f'Could not decode first video stream at {second:.3f}s')
    return Image.open(io.BytesIO(result.stdout)).convert('RGB')


def crop_box(width, height, override=None):
    if override is not None:
        if (len(override) != 4 or not all(finite_number(v) and 0 <= v <= 1 for v in override)
                or override[0] >= override[2] or override[1] >= override[3]):
            raise ValueError('Crop must be a normalized [left, top, right, bottom] box')
        box = list(override)
    else:
        cw, ch = min(width, height*9/16), min(height, width*16/9)
        box = [(width-cw)/2/width, (height-ch)/2/height, (width+cw)/2/width, (height+ch)/2/height]
    cw, ch = (box[2]-box[0])*width, (box[3]-box[1])*height
    if abs(cw/ch - 9/16) > .006:
        raise ValueError('Proposed crop must be 9:16')
    return box, cw


def cropped(image, box):
    return image.crop(tuple(round(v * (image.width if i % 2 == 0 else image.height)) for i, v in enumerate(box)))


def statistics(image, region):
    rgb = np.asarray(image.resize((180, 320)), dtype=np.float32) / 255
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    left, top, right, bottom = region
    patch = gray[int(top*320):max(int(top*320)+1, int(bottom*320)), int(left*180):max(int(left*180)+1, int(right*180))]
    return dict(luminance=round(float(gray.mean()), 4), temperature=round(float((rgb[:,:,0]-rgb[:,:,2]).mean()), 4),
        clipped_white_fraction=round(float(np.mean(np.min(rgb, axis=2) > .98)), 4),
        lyric_region_contrast=round(float(patch.std()), 4),
        lyric_edge_density=round(float(np.mean(cv2.Canny((patch*255).astype('uint8'), 50, 100) > 0)), 4))


def make_evidence(path, shot, out, profile, in_point=0., speed=1., crop=None, benchmark=False):
    path, out = Path(path).resolve(), Path(out).resolve()
    if not finite_number(in_point) or not finite_number(speed) or speed <= 0 or in_point < 0:
        raise ValueError('Invalid source interval/speed')
    if path.is_relative_to(out):
        raise ValueError('Evidence output cannot contain the source clip')
    info = probe(path)
    original_hash = file_hash(path)
    length = shot['required_duration'] * speed
    if in_point + length > info['duration'] + .001:
        raise ValueError('Source interval is shorter than the planned shot; no silent looping or truncation')
    box, crop_width = crop_box(info['width'], info['height'], crop)
    if not benchmark and crop_width < profile['minimum_crop_width']:
        raise ValueError('Proposed crop lacks native 1080p detail')
    out.mkdir(parents=True, exist_ok=True)
    count = max(5, profile['minimum_review_frames'])
    last_time = in_point + max(0, length-.05)
    times = np.linspace(min(in_point + min(.04, length*.02), last_time), last_time, count)
    rows, files, metrics = [], [], []
    sheet = Image.new('RGB', (count*240, 2*450+70), (15, 18, 22))
    draw = ImageDraw.Draw(sheet)
    draw.text((8, 5), 'UNVERIFIED evidence | top: full source context | bottom: proposed 9:16 crop', fill='white')
    for i, second in enumerate(times):
        full = frame(path, float(second))
        vertical = cropped(full, box)
        for kind, im in [('context', full), ('crop', vertical)]:
            target = out / f'{i:02}_{kind}.jpg'; im.save(target, quality=94)
            files.append(dict(id=f'{i:02}_{kind}', path=str(target), sha256=file_hash(target), time=round(float(second), 6)))
        metrics.append(statistics(vertical, shot['lyric_region']))
        for row, im in enumerate([full, vertical]):
            im = im.copy(); im.thumbnail((232, 412))
            sheet.paste(im, (i*240+(240-im.width)//2, 50+row*450))
            draw.text((i*240+7, 28+row*450), f'{i:02} | {second:.3f}s', fill='white')
    sheet.save(out/'frames.jpg', quality=94)
    # Three short bursts span the proposed interval. They reveal motion between
    # nearby frames; they do not claim playback or a full-duration authenticity scan.
    motion = Image.new('RGB', (6*180, 3*345), (15,18,22)); d = ImageDraw.Draw(motion)
    motion_files = []
    motion_differences = []
    span = min(1., length*.25)
    for row, start in enumerate([in_point, in_point+(length-span)/2, in_point+length-span]):
        previous = None
        for col in range(6):
            second = max(in_point, min(start+col*span/5, last_time))
            im = cropped(frame(path, second), box).resize((180,320))
            arr = np.asarray(im).astype(float)
            if previous is not None:
                motion_differences.append(float(np.abs(arr-previous).mean()/255))
            previous = arr
            motion.paste(im, (col*180, row*345+23))
            d.text((col*180+4, row*345+4), f'{second:.3f}s', fill='white')
    motion.save(out/'motion.jpg', quality=92)
    aggregate = {key: round(float(np.mean([m[key] for m in metrics])), 4) for key in metrics[0]}
    aggregate['sampled_motion_difference'] = round(float(np.mean(motion_differences)), 4)
    warnings = []
    if max(m['clipped_white_fraction'] for m in metrics) > .025:
        warnings.append('Possible large clipped highlights; inspect rather than try to fix in grading')
    if aggregate['lyric_edge_density'] > .15:
        warnings.append('Busy proposed lyric region; inspect readability')
    if file_hash(path) != original_hash:
        raise ValueError('Source bytes changed during evidence extraction; repeat the review')
    evidence = dict(schema_version=1, clip_path=str(path), clip_sha256=original_hash, shot_id=shot['id'],
        shot_fingerprint=shot['fingerprint'], source_info=info, in_point=in_point, speed=speed, crop=box,
        required_duration=shot['required_duration'], native_crop_width=round(crop_width, 2), frames=files,
        motion_sheet=dict(path=str(out/'motion.jpg'), sha256=file_hash(out/'motion.jpg'),
                          sampling='3 bursts x 6 ordered frames; not full video playback'),
        frame_sheet=dict(path=str(out/'frames.jpg'), sha256=file_hash(out/'frames.jpg')),
        statistics=aggregate, warnings=warnings, status='benchmark_only' if benchmark else 'unverified',
        limitation='Sparse frames cannot prove provenance or detect all AI, logos, cuts or brief camera shake.')
    evidence['evidence_id'] = fingerprint(evidence)
    write_json(out/'evidence.json', evidence)
    template = dict(evidence_id=evidence['evidence_id'], clip_sha256=evidence['clip_sha256'],
        shot_fingerprint=shot['fingerprint'], reviewer='', method='manual_frames', inspected_frames=[],
        motion_inspected=False, confidence='uncertain', authenticity='uncertain', violations=[],
        checks={k: None for k in REQUIRED_CHECKS},
        scores={k: None for k in profile['weights']}, observations={k: '' for k in profile['weights']},
        notes='Fill only after actually inspecting the full context, proposed crops and ordered motion samples.')
    template_path = out/'review_template.json'
    write_json(template_path, template)
    return evidence


REQUIRED_CHECKS = ('natural_lighting', 'plausible_objects_scale', 'no_synthetic_signs', 'no_space_fantasy',
    'no_drone_timelapse', 'no_polished_commercial_look', 'no_embedded_text_logos', 'gentle_motion',
    'scene_emotion_relevant', 'crop_preserves_subject', 'lyric_space_usable')


def validate_review(evidence, review, shot, profile, verify_files=True):
    """Hash-bind observations to the actual bytes, shot, interval, crop and evidence."""
    errors = []
    stored = dict(evidence); identity = stored.pop('evidence_id', None)
    if identity != fingerprint(stored):
        errors.append('evidence_manifest_changed')
    for name, expected in [('evidence_id', identity), ('clip_sha256', evidence['clip_sha256']),
                           ('shot_fingerprint', shot['fingerprint'])]:
        if review.get(name) != expected:
            errors.append(f'stale_or_mismatched_{name}')
    if evidence['shot_fingerprint'] != shot['fingerprint']:
        errors.append('evidence_for_different_shot')
    if not str(review.get('reviewer', '')).strip() or review.get('method') not in ('manual_frames', 'vision_agent_frames', 'manual_video'):
        errors.append('identified_actual_visual_reviewer_required')
    needed = {f['id'] for f in evidence['frames']}
    if not needed.issubset(set(review.get('inspected_frames', []))) or len(needed) < profile['minimum_review_frames']*2:
        errors.append('inspect_all_context_and_crop_frames')
    if profile['require_motion_review'] and review.get('motion_inspected') is not True:
        errors.append('motion_review_missing')
    if review.get('authenticity') != 'real_world' or review.get('confidence') not in ('high', 'medium'):
        errors.append('authenticity_uncertain_or_rejected')
    for name in REQUIRED_CHECKS:
        if review.get('checks', {}).get(name) is not True:
            errors.append('visual_check_failed_or_missing:'+name)
    for name, maximum in profile['weights'].items():
        value = review.get('scores', {}).get(name)
        if not finite_number(value) or not 0 <= value <= maximum:
            errors.append('invalid_score:'+name)
        if not str(review.get('observations', {}).get(name, '')).strip():
            errors.append('missing_visual_observation:'+name)
    if verify_files:
        for item in [dict(path=evidence['clip_path'], sha256=evidence['clip_sha256']),
                     *evidence['frames'], evidence['motion_sheet'], evidence['frame_sheet']]:
            try:
                if file_hash(item['path']) != item['sha256']:
                    errors.append('changed_evidence_file:'+item['path'])
            except OSError:
                errors.append('missing_evidence_file:'+item['path'])
    return errors
