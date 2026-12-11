"""Shared, constant @scenebysahil watermark for footage reels and stills."""
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TEXT = "© @scenebysahil"
OPACITY = 0.38
FONT_SIZE = 32
CENTER = (540, 1470)  # User reference: fixed horizontal centre, about 76.6% down.
FONT = Path(r"C:\Windows\Fonts\segoeui.ttf")
COLOR = (248, 247, 243)
SHADOW_OPACITY = 0.12


def style():
    return dict(text=TEXT, opacity=OPACITY, center=list(CENTER), font=FONT.name,
                font_size=FONT_SIZE, color=list(COLOR), shadow_opacity=SHADOW_OPACITY)


@lru_cache(maxsize=4)
def sprite(width=1080, height=1920):
    scale = width / 1080
    font = ImageFont.truetype(str(FONT), round(FONT_SIZE * scale))
    box = font.getbbox(TEXT)
    pad = max(8, round(10 * scale))
    size = (box[2] - box[0] + 2 * pad, box[3] - box[1] + 2 * pad)
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).text((pad - box[0], pad - box[1]), TEXT, font=font, fill=255)
    shadow = mask.filter(ImageFilter.GaussianBlur(2 * scale)).point(lambda v: round(v * SHADOW_OPACITY))
    result = Image.new("RGBA", size, (0, 0, 0, 0))
    result.putalpha(shadow)
    ink = Image.new("RGBA", size, (*COLOR, 0))
    ink.putalpha(mask.point(lambda v: round(v * OPACITY)))
    result = Image.alpha_composite(result, ink)
    pos = (round(width / 2 - size[0] / 2), round(CENTER[1] * height / 1920 - size[1] / 2))
    return result, pos


def plan(groups, shots, duration, width=1080, height=1920):
    """Keep the reference position fixed through every word, cut and loop."""
    return [(0.0, round(CENTER[1] * height / 1920))]


def center_at(t, placement=None):
    return next((y for start, y in reversed(placement or []) if t + 1e-6 >= start), CENTER[1])


def apply(rgb, t=0, placement=None):
    """Composite in place onto an RGB uint8 frame; watermark never fades at cuts/loop."""
    im, (left, top) = sprite(rgb.shape[1], rgb.shape[0])
    top += round(center_at(t, placement) - CENTER[1] * rgb.shape[0] / 1920)
    rgba = np.asarray(im).astype(np.float32)
    region = rgb[top:top + im.height, left:left + im.width]
    alpha = rgba[..., 3:4] / 255
    region[:] = (region * (1 - alpha) + rgba[..., :3] * alpha + 0.5).astype(np.uint8)
    return rgb


def save_png(path):
    im, pos = sprite()
    im.save(path)
    return pos
