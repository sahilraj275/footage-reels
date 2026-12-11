"""Contact sheet: one frame per shot (columns) x each look (rows), to pick a grade.
usage: python engine/compare_looks.py [look ...] [--renderer render_terebadle]
Writes looks_sheet.jpg and graded shot frames into the selected renderer's output folder.
The default renderer remains render_footage_ishq."""
import os, sys, argparse, importlib
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import looks

ap = argparse.ArgumentParser()
ap.add_argument("names", nargs="*")
ap.add_argument("--renderer", default="render_footage_ishq")
args = ap.parse_args()
R = importlib.import_module(args.renderer)
os.makedirs(R.OUT, exist_ok=True)
names = args.names or list(looks.LOOKS)
frames = []
for i in range(len(R.SHOTS)):
    if hasattr(R, "read_frame"):
        end = R.SHOTS[i + 1][0] if i + 1 < len(R.SHOTS) else R.T
        fr = R.read_frame(i, int((end - R.SHOTS[i][0]) * R.FPS * .45))
    else:
        shot = R.read_shot(i)
        fr = shot[int(len(shot) * 0.45)]
    x = fr.astype(np.float32) / 255
    if len(R.SHOTS[i]) > 5 and R.SHOTS[i][5] != 1:
        x = x ** R.SHOTS[i][5]
    frames.append(x)
    print("shot", i + 1, flush=True)

cw, ch = 270, 480
rows = []
for nm in names:
    rng = np.random.default_rng(7)
    cells = []
    for i, f in enumerate(frames):
        g = np.clip(looks.grade(f.copy(), nm, rng), 0, 1)
        if i in getattr(R, "SAT", {}):
            mono = g.mean(2, keepdims=True)
            g = np.clip(mono + (g - mono) * R.SAT[i], 0, 1)
        full = (g * 255 + .5).astype(np.uint8)
        cv2.imwrite(os.path.join(R.OUT, f"look_{nm}_shot{i + 1}.jpg"), cv2.cvtColor(full, cv2.COLOR_RGB2BGR),
                    [cv2.IMWRITE_JPEG_QUALITY, 92])
        cells.append(cv2.resize(full, (cw, ch), interpolation=cv2.INTER_AREA))
    row = np.hstack(cells)
    lab = np.full((44, row.shape[1], 3), 18, np.uint8)
    cv2.putText(lab, nm.replace("_", " ").upper(), (12, 31), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (235, 225, 210), 2,
                cv2.LINE_AA)
    rows.append(np.vstack([lab, row]))
sheet = np.vstack(rows)
cv2.imwrite(os.path.join(R.OUT, "looks_sheet.jpg"), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("sheet", sheet.shape)
