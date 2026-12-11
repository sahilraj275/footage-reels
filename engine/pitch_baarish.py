"""Stage the proposed library shots and a graded storyboard for clip approval."""
from pathlib import Path
import csv
import hashlib
import io
import json
import math
import shutil
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import looks
import watermark

ROOT = Path(__file__).resolve().parent.parent
P = ROOT / 'input/BaarishMeinPhir'
T = 28.352971
FPS = 30
CUTS = [0, 3.62, 7.23, 14.10, 17.67, 21.31, 24.93, T]
LOOP_FRAMES = math.ceil(T * FPS) - math.ceil(CUTS[-2] * FPS)
# (source id, name, source in-point, gamma, base zoom, saturation, shot description)
PICKS = [
    ('263333', '1_thehro_rain_window.mp4', 7.0, .88, 1.0, 1.10, 'Rain resting on the window'),
    ('134054', '2_boondon_balcony_rain.mp4', 7.5, 1.08, 1.0, 1.0, 'Drops breaking into ripples'),
    ('143565', '3_khwahish_crescent_city.mp4', 1.6, .78, 1.0, 1.3, 'A crescent beside a neighborhood rooftop'),
    ('215086', '4_kehdo_candle_table.mp4', 2.3, .88, 1.0, 1.0, 'A candle on a real courtyard table'),
    ('190805', '5_aankhon_wet_street.mp4', 1.0, 1.03, 1.0, 1.0, 'Looking into the rain-soaked street'),
    ('10531277', '6_saansein_curtain.mp4', 2.0, 1.35, 1.0, 1.0, 'A curtain lifting like a breath'),
    ('263333', '7_chalein_window_return.mp4', 7.0 - LOOP_FRAMES / FPS, .88, 1.0, 1.10, 'Return to the same window for the loop'),
]


def digest(path):
    return hashlib.md5(Path(path).read_bytes()).hexdigest()


def frame(path, sec, crop_override=None):
    info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_streams',
                                              '-show_format', '-of', 'json', str(path)]))
    v = info['streams'][0]
    sw, sh = v['width'], v['height']
    cw = min(sw, round(sh * 9 / 16)); ch = min(sh, round(cw * 16 / 9))
    cw, ch, cx, cy = crop_override or (cw, ch, (sw-cw)//2, (sh-ch)//2)
    vf = f'crop={cw}:{ch}:{cx}:{cy},scale=1080:1920:flags=lanczos'
    data = subprocess.check_output(['ffmpeg', '-v', 'error', '-threads', '2', '-filter_threads', '1', '-ss', str(sec),
                                    '-i', str(path), '-map', '0:v:0', '-t', '1', '-frames:v', '1', '-vf', vf,
                                    '-f', 'image2pipe', '-c:v', 'png', '-'])
    return np.array(Image.open(io.BytesIO(data)).convert('RGB')), info


def main():
    picks = P / 'picks'; picks.mkdir(exist_ok=True)
    stills = P / 'pitch_stills'; stills.mkdir(exist_ok=True)
    with (ROOT / 'library/catalog.csv').open(encoding='utf-8-sig', newline='') as f:
        catalog = list(csv.DictReader(f))
    lyric_plan = json.loads((P / 'lyric_plan.json').read_text(encoding='utf-8'))
    manifest, credits, tiles = [], {}, []
    for i, (sid, name, src_in, gamma, zoom, saturation, description) in enumerate(PICKS):
        row = next(r for r in catalog if Path(r['file']).stem.endswith(('pixabay'+sid, 'pexels'+sid)))
        assert 'WohBaharein #' not in row['used_in'], 'No source from the immediately previous reel'
        source = ROOT / 'library' / row['file']
        target = picks / name
        if not target.exists():
            shutil.copy2(source, target)
        assert digest(target) == row['md5'] == digest(source)
        crop_override = (1170, 2080, 300, 0) if i == 2 else None  # sky + roof; keep the lower signs outside the crop
        rgb, info = frame(target, src_in + .35, crop_override)
        assert int(info['streams'][0]['height']) >= 1080
        assert src_in >= 0 and src_in + (math.ceil(CUTS[i+1]*FPS)-math.ceil(CUTS[i]*FPS))/FPS <= float(info['format']['duration'])
        if zoom != 1:
            matrix = cv2.getRotationMatrix2D((540, 960), 0, zoom)
            rgb = cv2.warpAffine(rgb, matrix, (1080, 1920), borderMode=cv2.BORDER_REFLECT)
        x = (rgb.astype(np.float32) / 255) ** gamma
        x = looks.grade(x, 'moody_cinema', np.random.default_rng(7))
        grey = x.mean(2, keepdims=True)
        x = grey + (x-grey) * saturation
        image = (np.clip(x, 0, 1)*255+.5).astype(np.uint8)
        watermark.apply(image)
        image = Image.fromarray(image)
        image.save(stills / f'{i+1:02}.jpg', quality=96)
        label = lyric_plan['lyrics'][i]['roman']
        tiles.append((image, f'{i+1}. {CUTS[i]:.1f}-{CUTS[i+1]:.1f}s | {label}', description))
        item = dict(start=CUTS[i], end=CUTS[i+1], pick=name, library_file=row['file'], source_in=src_in, speed=1,
                    crop_center=.5, gamma=gamma, base_zoom=zoom, saturation=saturation, description=description,
                    lyric=label, source=row['source'], author=row['author'], licence=row['licence'], md5=row['md5'],
                    native_size=f"{info['streams'][0]['width']}x{info['streams'][0]['height']}",
                    crop_override=crop_override,
                    source_seconds=float(info['format']['duration']), status='proposed; awaiting clip approval')
        manifest.append(item)
        credits[name] = dict(source=row['source'], author=row['author'], licence=row['licence'], query=row['search'],
                             tags=row['tags'], library_file=row['file'], md5=row['md5'])
        print('Staged', i+1, description, flush=True)
    (P / 'picks_manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    (P / 'credits.json').write_text(json.dumps(credits, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    font = ImageFont.truetype(str(watermark.FONT), 17)
    small = ImageFont.truetype(str(watermark.FONT), 15)
    header = ImageFont.truetype(str(watermark.FONT), 25)
    sheet = Image.new('RGB', (1080, 80 + 3*714), (17, 21, 26))
    d = ImageDraw.Draw(sheet)
    d.text((18, 8), 'A WISH HELD IN THE RAIN | proposed footage', font=header, fill=(240, 238, 231))
    d.text((18, 45), '28.35s | Moody Cinema | 7 shots, 6 library sources | full audio | @scenebysahil', font=font, fill=(177, 187, 194))
    for i, (image, label, desc) in enumerate(tiles):
        x, y = i % 3 * 360, 80 + i // 3 * 714
        d.text((x+8, y+2), label.split(' | ')[0], font=font, fill=(245, 240, 226))
        d.text((x+8, y+25), label.split(' | ')[1][:44], font=small, fill=(197, 204, 208))
        d.text((x+8, y+46), desc[:44], font=small, fill=(154, 166, 175))
        sheet.paste(image.resize((360, 640), Image.Resampling.LANCZOS), (x, y+70))
    d.text((385, 1530), 'The rain is still falling.', font=font, fill=(225, 224, 216))
    d.text((385, 1560), 'The wish is still unspoken.', font=font, fill=(225, 224, 216))
    d.text((385, 1600), 'Returning to the window brings the story full circle.', font=small, fill=(166, 181, 191))
    sheet.save(P / 'picks_storyboard.jpg', quality=95)
    print('Storyboard ready:', P / 'picks_storyboard.jpg', flush=True)


if __name__ == '__main__':
    main()
