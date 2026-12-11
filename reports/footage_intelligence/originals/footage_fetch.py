"""Footage Reels: search + download free stock clips from Pixabay for a lyric edit.

Usage:
  python engine/footage_fetch.py <project> "moon night sky" "street lamp night" ... [--per 15] [--get 6]

- Searches Pixabay videos (API key from C:/footage-reels/.env PIXABAY_KEY), keeps clips that can give a sharp
  1080x1920 frame (portrait >= 1080 wide, or landscape >= 3400 high-res so a 9:16 crop is >= 1080 wide... see score),
  4-30 s long, ranks them, downloads the best per query into input/<project>/clips/,
  writes credits.json (source page, author, licence) and a contact sheet per query.
"""
import argparse, json, os, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def key():
    for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("PIXABAY_KEY="):
            return line.split("=", 1)[1].strip()
    sys.exit("PIXABAY_KEY missing in .env")


def search(q, per):
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
        {"key": key(), "q": q, "per_page": per, "safesearch": "true", "order": "popular",
         "video_type": "film"})
    req = urllib.request.Request(url, headers={"User-Agent": "footage-fetch/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["hits"]


def best_rendition(hit):
    """Pick the rendition that gives the sharpest 9:16 crop; return (variant, crop_width)."""
    best = None
    for name in ("large", "medium"):
        v = hit["videos"].get(name) or {}
        w, h = v.get("width", 0), v.get("height", 0)
        if not v.get("url") or not w or not h:
            continue
        crop_w = min(w, h * 9 / 16)          # width of a full-height 9:16 crop
        if best is None or crop_w > best[1]:
            best = (v, crop_w)
    return best


FAKE = ("ai generated", "ai-generated", "generated", "artificial intelligence", "3d", "render",
        "cgi", "animation", "animated", "digital art", "fantasy", "futuristic", "sci-fi", "cyberpunk")


def score(hit, crop_w):
    if hit.get("isAiGenerated") is True:
        return -999                                  # film results can still carry Pixabay's AI flag
    s = min(crop_w / 1080, 1.4) * 50                 # sharpness of the vertical frame
    d = hit["duration"]
    s += 20 if 6 <= d <= 20 else (8 if 4 <= d <= 30 else -50)
    s += min(hit.get("likes", 0), 400) / 20          # crowd taste
    tags = hit.get("tags", "").lower()
    if any(t in tags for t in FAKE):
        return -999                                  # AI / CGI / 3D: not the real phone look
    if any(t in tags for t in ("people", "woman", "man", "girl", "boy", "person", "logo", "text")):
        s -= 25                                      # faces / text are unwanted
    # PERSONAL LOOK (user, 2026-12-05): clips must look like someone filmed them on a phone, not downloaded stock
    s -= 30 * sum(t in tags for t in STOCKY)
    s += 12 * sum(t in tags for t in PERSONAL)
    return s


STOCKY = ("black background", "isolated", "studio", "drone", "aerial", "time lapse", "timelapse", "time-lapse",
          "milky way", "telescope", "astronomy", "astrophotography", "galaxy", "lunar", "macro", "slow motion studio",
          "copy space", "background", "wallpaper", "abstract")
PERSONAL = ("pov", "handheld", "window", "car", "street", "city", "balcony", "rooftop", "hand", "walking", "road",
            "home", "room", "table", "lamp", "phone", "vlog", "traffic", "building", "house", "cafe", "train")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--per", type=int, default=30, help="results looked at per query")
    ap.add_argument("--get", type=int, default=5, help="clips downloaded per query")
    ap.add_argument("--min-crop", type=int, default=720, help="min width of the 9:16 crop")
    a = ap.parse_args()

    out = ROOT / "input" / a.project
    clips = out / "clips"; clips.mkdir(parents=True, exist_ok=True)
    cred_p = out / "credits.json"
    credits = json.loads(cred_p.read_text(encoding="utf-8")) if cred_p.exists() else {}

    for q in a.queries:
        hits = search(q, a.per)
        ranked = []
        for h in hits:
            br = best_rendition(h)
            if not br or br[1] < a.min_crop:
                continue
            sc = score(h, br[1])
            words = [w for w in q.lower().split() if len(w) > 2]
            hits_w = sum(w.rstrip("s") in h.get("tags", "").lower() for w in words)
            if hits_w < max(1, (len(words) + 1) // 2):
                continue                             # tags must carry the search words
            sc += 10 * hits_w
            if sc > -500:
                ranked.append((sc, h, br))
        ranked.sort(key=lambda t: -t[0])
        slug = "_".join(q.split())[:30]
        got = []
        for sc, h, (v, crop_w) in ranked[:a.get]:
            name = f"{slug}_{h['id']}.mp4"
            dst = clips / name
            if not dst.exists():
                req = urllib.request.Request(v["url"], headers={"User-Agent": "footage-fetch/1.0"})
                with urllib.request.urlopen(req, timeout=120) as r, open(dst, "wb") as f:
                    f.write(r.read())
                time.sleep(0.5)
            credits[name] = {"query": q, "source": h["pageURL"], "author": h["user"],
                             "licence": "Pixabay Content License", "duration": h["duration"],
                             "size": f"{v['width']}x{v['height']}", "crop_w": int(crop_w),
                             "tags": h["tags"], "score": round(sc, 1)}
            got.append(dst)
            print(f"  {name}  {v['width']}x{v['height']}  {h['duration']}s  score {sc:.0f}")
        print(f"[{q}] {len(hits)} found, {len(ranked)} usable, {len(got)} kept")
        if got:
            sheet(got, out / f"sheet_{slug}.jpg")
    cred_p.write_text(json.dumps(credits, indent=1, ensure_ascii=False), encoding="utf-8")
    print("credits ->", cred_p)


def sheet(files, dst):
    """One 9:16 centre-cropped frame from the middle of each clip, side by side."""
    tmp = []
    for i, f in enumerate(files):
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout or 2)
        t = dst.with_name(f"_t{i}.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur/2:.2f}", "-i", str(f), "-frames:v", "1",
                        "-vf", "crop='min(iw,ih*9/16)':ih,scale=270:480", str(t)], check=True)
        tmp.append(t)
    args = sum([["-i", str(t)] for t in tmp], [])
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex",
                    f"hstack=inputs={len(tmp)}" if len(tmp) > 1 else "null", str(dst)], check=True)
    for t in tmp:
        t.unlink()


if __name__ == "__main__":
    main()
