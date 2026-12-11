"""Writes selected_sources.json, credits.json (library intake), typography_override.json, approved_assets.json."""
import hashlib, json, os

P = os.path.dirname(os.path.abspath(__file__))
DL = r"C:\Users\shahi\Downloads"
SRC = [
    ("S01", "01_mohabbat_diyas-glowing-night.mp4", "14652705_1080_1920_25fps.mp4",
     "https://www.pexels.com/video/34579328/", "pexels:34579328 (inferred)", "",
     "rows of clay diyas glowing in the dark",
     "unverified (diyas/Diwali are not country proof)",
     "Downloaded after the 34579328 shortlist link; page id inferred, page not opened by agent."),
    ("S02", "02_aakar_balcony-curtain-sunset.mp4", "12007843_1080_1920_30fps.mp4",
     "", "pexels-file:12007843", "",
     "sheer curtain moving at an open balcony door at sunset, apartment block across the street",
     "unverified (chimney/roofline look European); explicit user download/choice",
     "User-found Pexels download; filename number is a Pexels file id; page URL not supplied yet."),
    ("S03", "03_tere_mumbai-night-rain-street.mp4", "12518558-hd_1080_1920_30fps.mp4",
     "https://www.pexels.com/video/12518558/", "pexels:12518558", "",
     "night street in heavy rain from a doorway: shop neon, parked bikes, a scooter mirror in the foreground",
     "India likely: Mumbai tag (earlier search snippet) + 'Chai' shop sign in frame; page not opened by agent (Cloudflare)",
     "images.pexels.com/videos/12518558 preview stills show the same street/shops as the downloaded file."),
    ("S04", "04_tujh_firepit-embers-night.mp4", "385002_small.mp4",
     "https://pixabay.com/videos/id-385002/", "pixabay:385002", "asifsharif",
     "firepit flames over glowing embers at night", "unverified (no country tag)",
     "Pixabay filename id + API metadata (2160x3840 native; 1080x1920 download)."),
    ("S05", "05_dil_roadside-lamp-bird-dusk.mp4", "17438653_1080_1920_60fps.mp4",
     "https://www.pexels.com/video/serene-sunset-with-streetlight-silhouette-40818060/", "pexels:40818060", "",
     "lone roadside lamp post with a perched bird against a dusk gradient", "unverified",
     "Same MD5 as library night_road_city_a-roadside-lamp-and-perched-bird-against-the-dus_pexels40818060.mp4: library reuse 1 of max 3."),
    ("S06", "06_ishq_ganga-sunset-rishikesh.mp4", "371629_small.mp4",
     "https://pixabay.com/videos/id-371629/", "pixabay:371629", "CAPTURETHEVIBE",
     "Ganga at Rishikesh at sunset from the stony bank, town on the far side",
     "India (Pixabay tags: ganga, rishikesh, uttarakhand, india)",
     "Pixabay filename id + API metadata (2160x3840 native; 1080x1920 download)."),
]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


sel, cred = [], {}
for sid, f, dl, url, src_id, creator, what, country, ev in SRC:
    path = os.path.join(P, "picks", f)
    sel.append(dict(shot_id=sid, file=f, download=os.path.join(DL, dl), source_url=url, source_id=src_id,
                    creator=creator, what=what, country=country, native="1080x1920 portrait (downloaded file)",
                    sha256=sha(path), identity_evidence=ev))
    cred[f] = dict(source=url or "(Pexels page not supplied; file " + dl + ")", author=creator or "(user download)",
                   licence="Pixabay Content License" if "pixabay" in url else "Pexels License", query=what, tags="")
json.dump(sel, open(os.path.join(P, "selected_sources.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(cred, open(os.path.join(P, "credits.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(dict(date="2026-12-09", scope="This Mohabbat Ki Raahon reel",
               authorization="User: 'make the final video ... typography should match to the previous video' (Tu Bhi Tadpe)",
               roman=dict(font="Bebas Neue", rgb=[180, 8, 8], opacity=0.9, cap_height_px=210),
               urdu=dict(font="Noto Nastaliq Urdu", size=92, weight=400, thinning=".65 alpha + .35 eroded alpha", colour="warm white"),
               same_as="input/TuBhiTadpe/typography_override.json", shared_style_changed=False),
          open(os.path.join(P, "typography_override.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
files = {k: sha(os.path.join(P, k)) for k in ["song.mp3", "lyrics_layout.json", "verified_lyrics.txt", "typography_override.json"]}
files.update({"picks/" + s[1]: sha(os.path.join(P, "picks", s[1])) for s in SRC})
json.dump(dict(authorization="User downloaded six portrait shots and asked for the final video with the previous video's typography (2026-12-09).",
               files=files, typography="Same red Roman / white Urdu override as Tu Bhi Tadpe; shared defaults unchanged",
               visual_qa="Required before render"),
          open(os.path.join(P, "approved_assets.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", len(files))
