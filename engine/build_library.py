"""Footage SHOT LIBRARY: every clip we ever fetched / downloaded, kept for reuse in later reels (user, 2026-12-05:
"keep it safe because sometimes we will use some shots in some videos if it match the songs lyrics").

python engine/build_library.py          (re-run after every reel: it only adds; never deletes anything)

- Scans input/<Song>/{clips,picks,pexels,unused,picks_v*} + test/clips, one entry per unique clip (MD5).
- HARD-LINKS each clip into library/<theme>/<theme>_<what>_<source><id>.mp4 (same bytes on disk, no extra space; the
  library copy survives if the input/ folder is cleaned later).
- Writes library/catalog.csv (theme, what, source, link, author, licence, size, duration, used in which reel + word,
  tags) and library/sheets/<theme>.jpg (numbered contact sheets) to find a shot by eye.
- Descriptions: pick names (<n>_<word>_<what>.mp4) > PEXELS_NOTES below > Pixabay query + tags.
"""
import csv, glob, hashlib, json, os, re, subprocess
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INP = os.path.join(ROOT, "input")
LIB = os.path.join(ROOT, "library")
SUBS = ["picks", "pexels", "unused", "clips", "picks_v1_stock", "picks_v2_pixabay"]   # picks first: best names
SUBS += ["footage/pixabay", "footage/coverr", "footage/manual"]  # persistent provider workflow; preserve every download

# Pexels downloads that were never used in a reel: described by eye (contact sheet), Pexels id -> what
PEXELS_NOTES = {
    "14218010": "pink roses against a white house, looking up, day",
    "15232112": "boat on a lake between old houses, cloudy sky, day",
    "16854451": "sunset behind dark storm clouds over rooftops",
    "18014589": "busy rainy street, umbrellas + rickshaws, from above",
    "15277736": "rainy night street, lamp posts, wet road with fallen leaves (landscape 4K)",
    "4603941": "couple walking on a beach at sunset, palm trees, wide sky",
}

# keyword -> theme, first match wins (looked for in description + query + tags)
THEMES = [
    ("moon_stars", r"moon|crescent|star|milky|taare"),
    ("night_road_city", r"road|street|highway|drive|car |car$|traffic|city|train|rail|windshield|rickshaw"),
    ("rain_water", r"rain|drop|puddle|storm|monsoon|wet|sea|wave|water|barsaat|lake|boat"),
    ("sunset_sun", r"sunset|sunrise|sun |sun$|sun_|dusk|golden"),
    ("flowers", r"rose|flower|jasmine|bloom|petal|gulab|blossom|lotus"),
    ("lamps_lights", r"lamp|bulb|candle|light|lantern|arches|diya"),
    ("home_window", r"curtain|window|room|door|home|interior|table"),
    ("birds_animals", r"bird|pigeon|moth|gull|butterfly|insect"),
    ("night_road_city", r"night"),
    ("trees_nature", r"tree|leaves|leaf|forest|palm|grass|garden|nature|sky|cloud"),
]


def theme_of(c):
    """the clip's own description decides first (car rain = road), then the search words, then the stock tags"""
    for text in (c["what"], c["query"], c["tags"]):
        t = next((t for t, rx in THEMES if re.search(rx, text.lower())), None)
        if t and text not in ("?", ""):
            return t
    return "other"


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-show_entries", "format=duration", "-of", "json", p], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    s = (j.get("streams") or [{}])[0]
    return s.get("width", 0), s.get("height", 0), float(j.get("format", {}).get("duration", 0) or 0)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:48]


def main():
    catalog_path = os.path.join(LIB, "catalog.csv")
    previous = []
    if os.path.exists(catalog_path):
        with open(catalog_path, encoding="utf-8-sig", newline="") as f:
            previous = list(csv.DictReader(f))
    previous_by_md5 = {r["md5"]: r for r in previous}
    clips = {}                                              # md5 -> info
    for song in sorted(os.listdir(INP)):
        sd = os.path.join(INP, song)
        if not os.path.isdir(sd) or song == "fonts":
            continue
        cred = {}
        provider_credits = {}
        cp = os.path.join(sd, "credits.json")
        if os.path.exists(cp):
            cred = json.load(open(cp, encoding="utf-8"))
        progress_path = os.path.join(sd, "footage", "progress.json")
        if os.path.exists(progress_path):
            with open(progress_path, encoding="utf-8") as handle:
                progress = json.load(handle)
            for shot in progress.get("shots", {}).values():
                for record in shot.get("candidates", {}).values():
                    candidate = record.get("candidate", {})
                    if not candidate.get("path"):
                        continue
                    digest = candidate.get("md5")
                    if not digest and os.path.exists(candidate["path"]):
                        digest = md5(candidate["path"])
                    if not digest:
                        continue
                    provider_credits[digest] = dict(source=candidate.get("source_url", ""),
                        author=candidate.get("author", ""), licence=candidate.get("licence", ""),
                        tags=candidate.get("tags", ""), query=candidate.get("title") or candidate.get("description", ""),
                        source_id=candidate.get("source_id", ""))
        for sub in SUBS:
            for p in sorted(glob.glob(os.path.join(sd, sub, "*.mp4"))):
                name = os.path.basename(p)
                h = md5(p)
                c = clips.setdefault(h, dict(path=p, songs=set(), used=[], what="", query="", tags="", source="",
                                             author="", licence="", sid="", status="candidate"))
                c["songs"].add(song)
                m = re.match(r"(\d+)_([^_]+)_(.+)\.mp4$", name)
                if m and sub in ("picks", "unused", "picks_v1_stock", "picks_v2_pixabay"):
                    if not c["what"]:
                        c["what"] = m.group(3)
                    if sub == "picks":
                        c["used"].append(f"{song} #{m.group(1)} {m.group(2).upper()}")
                        c["status"] = "USED"
                    elif c["status"] != "USED":
                        c["status"] = "shortlisted"
                if h in provider_credits or name in cred:
                    k = provider_credits.get(h) or cred[name]
                    c["query"] = c["query"] or k.get("query", "")
                    c["tags"] = c["tags"] or k.get("tags", "")
                    c["source"] = c["source"] or k.get("source", "")
                    c["author"] = c["author"] or k.get("author", "")
                    c["licence"] = c["licence"] or k.get("licence", "")
                    if k.get("source_id", "").startswith("coverr:"):
                        c["sid"] = "coverr" + re.sub(r"[^a-zA-Z0-9_-]", "", k["source_id"].split(":", 1)[1])
                pm = re.match(r"(\d{5,9})[-_]", name) if sub == "pexels" else None
                if pm:
                    c["sid"] = "pexels" + pm.group(1)
                    c["source"] = c["source"] or f"https://www.pexels.com/video/{pm.group(1)}/"
                    c["licence"] = c["licence"] or "Pexels License"
                    c["author"] = c["author"] or "(user download)"
                    c["what"] = c["what"] or PEXELS_NOTES.get(pm.group(1), "")
                xm = re.search(r"_(\d{2,7})\.mp4$", name)
                if xm and not c["sid"] and sub == "clips":
                    c["sid"] = "pixabay" + xm.group(1)
                if not c["query"] and sub == "clips":
                    c["query"] = re.sub(r"_\d+\.mp4$", "", name).replace("_", " ")
    # pixabay id from source url when the clip only came in through picks
    for c in clips.values():
        m = re.search(r"pixabay\.com/videos/id-(\d+)", c["source"])
        if m and not c["sid"]:
            c["sid"] = "pixabay" + m.group(1)
        m = re.search(r"pexels\.com/video/[^/]*?(\d+)/?$", c["source"])
        if m and not c["sid"]:
            c["sid"] = "pexels" + m.group(1)
        c["sid"] = c["sid"] or "x" + hashlib.md5(c["path"].encode()).hexdigest()[:6]
        if not c["what"]:
            c["what"] = c["query"] or "?"

    os.makedirs(LIB, exist_ok=True)
    rows, by_theme = [], defaultdict(list)
    seen_sid = set()
    for h, c in sorted(clips.items(), key=lambda kv: (kv[1]["status"] != "USED", kv[1]["what"])):
        if c["sid"] in seen_sid:                           # same stock clip at two sizes: keep the first
            continue
        seen_sid.add(c["sid"])
        prior = previous_by_md5.get(h)
        theme = prior["theme"] if prior else theme_of(c)
        fn = os.path.basename(prior["file"]) if prior else f'{theme}_{slug(c["what"])}_{c["sid"]}.mp4'
        relative = prior['file'] if prior else f'{theme}/{fn}'
        dst = os.path.join(LIB, relative)             # preserve the complete path, including nested archives
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst):
            try:
                os.link(c["path"], dst)
            except OSError:
                import shutil; shutil.copy2(c["path"], dst)
        w, hgt, d = probe(dst)
        row = dict(theme=theme, file=relative, what=c["what"], status=c["status"], used_in="; ".join(c["used"]),
                   size=f"{w}x{hgt}", seconds=round(d, 1), source=c["source"], author=c["author"], licence=c["licence"],
                   search=c["query"], tags=c["tags"], from_song=", ".join(sorted(c["songs"])), md5=h)
        rows.append(row)
        by_theme[theme].append(row)
    # Preserve catalogued clips even when their input/ originals have been cleaned up.
    # Library video files are never removed or renamed by this updater.
    present = {r["md5"] for r in rows}
    for old in previous:
        if old["md5"] not in present:
            old = dict(old)
            old["seconds"] = float(old["seconds"])
            rows.append(old)
            by_theme[old["theme"]].append(old)
            present.add(old["md5"])
    # Keep user-confirmed Pinterest discovery metadata through every library rebuild.
    pinterest_catalog = os.path.join(LIB, "pinterest", "catalog.json")
    if os.path.exists(pinterest_catalog):
        from pinterest_library import apply_collection_metadata, refresh
        apply_collection_metadata(rows, refresh(LIB))
    rows.sort(key=lambda r: (r["theme"], r["status"] != "USED", r["what"]))
    with open(os.path.join(LIB, "catalog.csv"), "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader(); wr.writerows(rows)
    sheets(by_theme)
    for t in sorted(by_theme):
        print(f"{t:16s} {len(by_theme[t]):3d} clips ({sum(r['status'] == 'USED' for r in by_theme[t])} used in reels)")
    print("total", len(rows), "->", LIB)


def sheets(by_theme):
    from PIL import Image, ImageDraw, ImageFont
    os.makedirs(os.path.join(LIB, "sheets"), exist_ok=True)
    try:
        fnt = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        fnt = ImageFont.load_default()
    TW, TH = 180, 320
    for t, rs in by_theme.items():
        rs = sorted(rs, key=lambda r: (r["status"] != "USED", r["what"]))
        cols = 8
        sheet = Image.new("RGB", (TW * cols, (TH + 40) * ((len(rs) + cols - 1) // cols)), (16, 16, 16))
        for i, r in enumerate(rs):
            p = os.path.join(LIB, r["file"])
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(min(2.0, r["seconds"] / 2)), "-i", p, "-frames:v", "1",
                                  "-map", "0:v:0", "-vf", f"crop='min(iw,ih*9/16)':'min(ih,iw*16/9)',scale={TW}:{TH}",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            x, y = (i % cols) * TW, (i // cols) * (TH + 40)
            if len(raw) == TW * TH * 3:
                sheet.paste(Image.frombytes("RGB", (TW, TH), raw), (x, y))
            d = ImageDraw.Draw(sheet)
            col = (120, 230, 120) if r["status"] == "USED" else (230, 230, 230)
            d.text((x + 4, y + TH + 2), f'{i + 1}. {r["what"][:22]}', fill=col, font=fnt)
            d.text((x + 4, y + TH + 20), r["file"].split("_")[-1][:-4][:22], fill=(150, 150, 150), font=fnt)
        sheet.save(os.path.join(LIB, "sheets", f"{t}.jpg"), quality=85)
        print(f"sheet {t}: {len(rs)} clips", flush=True)


if __name__ == "__main__":
    main()
