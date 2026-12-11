"""Shaped text sprites through headless Edge (Pillow here has no raqm, so Devanagari conjuncts/matras break).
render(items, out_dir) -> list of RGBA PIL images, one per item.
item = dict(text, font (path to ttf), size (px), color (r,g,b), weight (css, optional), italic (bool), pad (px),
            tracking (px, optional), fixed_v (bool: crop every word on the same line box = shared baseline)).
All items go on one tall transparent page (one browser launch), each in its own fixed row, then are cut out by alpha.
Robust for Claude AND Codex runs (2026-11-30): its own throw-away browser profile (works while the user's Edge is open),
a virtual-time budget so the @font-face files are loaded before the screenshot, Chrome as a fallback, and a clear error
if a font file is missing. Check it with `python engine/selfcheck_looks.py`.
"""
import os, subprocess, tempfile, pathlib, shutil
import numpy as np
from PIL import Image

BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Google\Chrome\Application\chrome.exe"]
EDGE = next((b for b in BROWSERS if os.path.exists(b)), BROWSERS[0])
ROW, PAGE_W = 360, 1400


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "output", "_html_text")     # inside the repo: writable from the Codex sandbox too


def _shot(html_path, png, height):
    os.makedirs(WORK, exist_ok=True)
    prof = tempfile.mkdtemp(prefix="profile_", dir=WORK)
    try:
        cmd = [EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
               "--no-first-run", "--no-default-browser-check", "--disable-extensions", f"--user-data-dir={prof}",
               "--virtual-time-budget=4000", "--default-background-color=00000000", f"--window-size={PAGE_W},{height}",
               f"--screenshot={png}", pathlib.Path(html_path).resolve().as_uri()]
        subprocess.run(cmd, check=True, capture_output=True, timeout=180)
    finally:
        shutil.rmtree(prof, ignore_errors=True)


def render(items, workdir=None):
    os.makedirs(WORK, exist_ok=True)
    workdir = os.path.abspath(workdir or tempfile.mkdtemp(prefix="page_", dir=WORK))
    os.makedirs(workdir, exist_ok=True)
    faces, rows = {}, []
    for i, it in enumerate(items):
        assert os.path.exists(it["font"]), f"font file missing: {it['font']}"
        fam = faces.setdefault(os.path.abspath(it["font"]), f"F{len(faces)}")
        col = "rgb(%d,%d,%d)" % tuple(it.get("color", (255, 255, 255)))
        st = "italic" if it.get("italic") else "normal"
        rows.append(f'<div style="position:absolute;left:60px;top:{i * ROW + 60}px;font-family:{fam};'
                    f'font-size:{it["size"]}px;font-weight:{it.get("weight", 400)};font-style:{st};color:{col};'
                    f'white-space:nowrap;line-height:1.6;letter-spacing:{it.get("tracking", 0)}px">{it["text"]}</div>')
    css = "".join(f"@font-face{{font-family:{f};src:url('{pathlib.Path(p).resolve().as_uri()}');}}" for p, f in faces.items())
    html = (f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}html,body{{margin:0;background:transparent;}}"
            f"</style></head><body>{''.join(rows)}</body></html>")
    hp = os.path.join(workdir, "page.html"); png = os.path.join(workdir, "page.png")
    open(hp, "w", encoding="utf-8").write(html)
    if os.path.exists(png):
        os.remove(png)                         # never cut sprites out of an old screenshot
    H = ROW * len(items) + 60
    _shot(hp, png, H)
    if not os.path.exists(png):                # one retry (a slow first launch)
        _shot(hp, png, H)
    assert os.path.exists(png), f"browser screenshot failed ({EDGE})"
    page = np.asarray(Image.open(png).convert("RGBA"))
    out = []
    for i, it in enumerate(items):
        band = page[i * ROW:(i + 1) * ROW]
        ys, xs = np.nonzero(band[..., 3] > 0)
        assert len(ys), f"empty text sprite {it['text']!r}"
        pad = it.get("pad", 24)
        y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, ROW)
        if it.get("fixed_v"):                      # same line box for every word = shared baseline
            y0, y1 = 30, min(ROW, 60 + int(it["size"] * 1.6) + 30)
        x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, PAGE_W)
        out.append(Image.fromarray(band[y0:y1, x0:x1].copy()))
    return out
