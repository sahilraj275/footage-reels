"""Still-only approval sheet for the user's single rain shot / gold quote request.

No video is rendered and no audio is selected by this script.
"""
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'engine'))
import looks

P = Path(__file__).resolve().parent
OUT = P / 'approval'
OUT.mkdir(exist_ok=True)
SOURCE = ROOT / 'library/rain_water/rain_water_roof-rain_pixabay188929.mp4'
QUOTE = ['Give it your all,', 'And then let it go.']
GOLD = (229, 185, 97)
CROP = [0.64, 0, 0.95640625, 1]
TIMES = [3, 8, 14]


def decode(t):
    # Native 1215x2160 crop -> 1080x1920, source has no synthetic rain.
    cmd = ['ffmpeg', '-v', 'error', '-threads', '2', '-filter_threads', '1',
           '-ss', str(t), '-i', str(SOURCE), '-map', '0:v:0', '-frames:v', '1',
           '-vf', 'crop=1215:2160:2458:0,scale=1080:1920:flags=lanczos',
           '-f', 'image2pipe', '-c:v', 'png', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True, timeout=60).stdout
    return Image.open(io.BytesIO(raw)).convert('RGB')


def quote_layer(font_name='LaBelleAurore-Regular.ttf', width=450):
    layer = Image.new('RGBA', (1080, 1920))
    d = ImageDraw.Draw(layer)
    font_path = P / 'fonts' / font_name
    size = 88
    while True:
        font = ImageFont.truetype(str(font_path), size)
        if max(d.textlength(line, font=font) for line in QUOTE) <= width:
            break
        size -= 1
    # Position matches the user's reference: two lines around 41% down.
    for line, y in zip(QUOTE, (742, 811)):
        d.text((540, y), line, font=font, fill=GOLD + (255,), anchor='mt',
               stroke_width=0)
    return layer, size


def main():
    layer, size = quote_layer()
    layer.save(OUT / 'quote_overlay.png')
    frames = []
    for t in TIMES:
        native = decode(t)
        graded = looks.grade(np.array(native).astype(np.float32)/255,
                             'moody_cinema', np.random.default_rng(7))
        plate = Image.fromarray(np.uint8(np.clip(graded, 0, 1) * 255))
        plate.save(OUT / f'plate_{t:02d}.jpg', quality=96)
        still = Image.alpha_composite(plate.convert('RGBA'), layer).convert('RGB')
        still.save(OUT / f'shot_{t:02d}.jpg', quality=97, subsampling=0)
        frames.append(still)
    frames[0].resize((390, 693), Image.Resampling.LANCZOS).save(OUT/'phone_check.jpg', quality=96)
    sheet = Image.new('RGB', (1420, 1040), (14, 16, 18))
    d = ImageDraw.Draw(sheet)
    title = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 28)
    small = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 18)
    d.text((45, 25), 'ONE SHOT  /  HEAVY RAIN', fill=(233, 222, 202), font=title)
    d.text((45, 69), 'Same continuous shot at three moments. Gold quote stays fixed.', fill=(158, 165, 170), font=small)
    for i, (t, still) in enumerate(zip(TIMES, frames)):
        im = still.resize((450, 800), Image.Resampling.LANCZOS)
        x = 20 + i*470
        sheet.paste(im, (x, 118))
        d.text((x+8, 936), f'SAME SHOT  /  source {t:02d}s', fill=(229,185,97), font=small)
    d.text((28, 990), 'IMAGE REVIEW ONLY  |  Full 11.68s audio  |  Final video waits for your approval', fill=(158,165,170), font=small)
    sheet.save(OUT/'Rain_Quote_Shot_Image_Sheet.jpg', quality=97, subsampling=0)
    metadata = {
        'date': '2026-12-07', 'status': 'IMAGE_REVIEW_PENDING_USER_APPROVAL',
        'audio': str(P/'song.mp3'), 'audio_duration': 11.681043, 'video_rendered': False,
        'quote': '\n'.join(QUOTE), 'look': 'real filmed night rain; existing moody_cinema grade',
        'user_override': 'One continuous rain shot and thin gold English handwriting from user reference; no lyric typography or cuts.',
        'source': str(SOURCE), 'source_url': 'https://pixabay.com/videos/id-188929/',
        'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'crop_native': [2458, 0, 1215, 2160],
        'source_duration_approximately_seconds': 60,
        'quote_font': 'La Belle Aurore', 'font_size': size,
        'font_source': 'https://github.com/google/fonts/tree/main/ofl/labelleaurore',
        'quote_rgb': GOLD, 'text_position_y': [742,811], 'sheet_sample_times': TIMES,
        'full_interval_visual_review': 'not yet completed; only stills for requested image sheet',
        'source_in_point': 3.0, 'source_speed': 1.0,
        'next': 'Get user shot/typography approval; then verify source interval/motion and render full unchanged audio.',
    }
    (P/'review_state.json').write_text(json.dumps(metadata, indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'sheet': str(OUT/'Rain_Quote_Shot_Image_Sheet.jpg'), 'font_size': size}))


if __name__ == '__main__':
    main()
