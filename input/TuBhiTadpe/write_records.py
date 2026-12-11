"""Writes selected_sources.json, credits.json (library intake), typography_override.json, approved_assets.json."""
import hashlib, json, os

P = os.path.dirname(os.path.abspath(__file__))
DL = r"C:\Users\shahi\Downloads"
EVID = "Actual downloaded frames compared with the shortlisted Pexels page preview still (same scene/objects); filename number is a Pexels file id, not the page id."
SRC = [
    ("S01", "01_tadpe_bonfire-sparks-night.mp4", "13763597_1080_1920_30fps.mp4",
     "https://www.pexels.com/video/vibrant-outdoor-bonfire-under-night-sky-32271707/", "pexels:32271707", "",
     "bonfire with flying sparks at night", "unverified", EVID),
    ("S02", "02_tadpan_streetlamp-heavy-rain-balcony.mp4", "15118312_1080_1920_30fps.mp4",
     "https://www.pexels.com/video/heavy-rainfall-on-city-street-at-night-35675329/", "pexels:35675329", "Alena Evseenko (search snippet)",
     "street lamp in heavy night rain seen from a balcony; camera pans to a parking sign after ~5 s (not used)", "unverified (European signage)", EVID),
    ("S03", "03_dil_lamp-behind-orange-leaves-night.mp4", "191441-890098915.mp4",
     "https://pixabay.com/videos/id-191441/", "pixabay:191441", "NickyPe",
     "glowing lantern behind orange leaves at night, light snow", "unverified", "Pixabay filename id + API metadata (1080x1920, 18 s)."),
    ("S04", "04_bacheya_palm-trees-fairy-lights-dusk.mp4", "14690584_1080_1920_60fps.mp4",
     "https://www.pexels.com/video/palm-trees-decorated-with-twinkling-lights-at-dusk-34658520/", "pexels:34658520", "",
     "palm trees wrapped in fairy lights against a blue dusk sky", "unverified", EVID),
    ("S05", "05_kuch_india-night-street-autorickshaws.mp4", "14736145_1080_1920_30fps.mp4",
     "https://www.pexels.com/video/bustling-night-street-in-urban-india-34759747/", "pexels:34759747", "Raaj Ugar (search snippet)",
     "night street with auto-rickshaws, scooters and street trees, moving forward", "India (page title/description)",
     EVID + " Same MD5 as library night_road_city_night-street_pexels14744463.mp4 (AashiqDil): library reuse 1 of max 3; its recorded page id 14744463 appears to be wrong."),
    ("S06", "06_dil_lone-boat-sunset-lake.mp4", "14999896_1080_1920_30fps.mp4",
     "https://www.pexels.com/video/tranquil-lake-boat-at-sunset-35403119/", "pexels:35403119", "Ozan Çelik (search snippet)",
     "lone rowboat on a still lake under an orange sunset", "unverified", EVID),
]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


sel, cred = [], {}
for sid, f, dl, url, src_id, creator, what, country, ev in SRC:
    path = os.path.join(P, "picks", f)
    sel.append(dict(shot_id=sid, file=f, download=os.path.join(DL, dl), source_url=url, source_id=src_id,
                    creator=creator, what=what, country=country, native="1080x1920 portrait",
                    sha256=sha(path), identity_evidence=ev))
    cred[f] = dict(source=url, author=creator or "(user download)",
                   licence="Pixabay Content License" if "pixabay" in url else "Pexels License", query=what, tags="")
json.dump(sel, open(os.path.join(P, "selected_sources.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(cred, open(os.path.join(P, "credits.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
json.dump(dict(date="2026-12-09", scope="This Tu Bhi Tadpe reel",
               authorization="User: 'textgraphy should be similar to this reference and make the final video' (image: big red DIL, white Urdu line across it)",
               reference="User image: large deep-red DIL, white Urdu crossing its middle over a night lamp + flowers",
               roman=dict(font="Bebas Neue", rgb=[180, 8, 8], opacity=0.9, cap_height_px=210),
               urdu=dict(font="Noto Nastaliq Urdu", size=92, size_note="58 in Saiyaara; 92 matches the user reference image (Urdu ~42% frame width)", weight=400, thinning=".65 alpha + .35 eroded alpha", colour="warm white"),
               same_as="input/NewSong_Everyday_DfTX4/typography_override.json (Saiyaara)", shared_style_changed=False),
          open(os.path.join(P, "typography_override.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
files = {k: sha(os.path.join(P, k)) for k in ["song.mp3", "lyrics_layout.json", "verified_lyrics.txt", "typography_override.json"]}
files.update({"picks/" + s[1]: sha(os.path.join(P, "picks", s[1])) for s in SRC})
json.dump(dict(authorization="User downloaded six portrait shots + song and asked for the final video with the reference typography (2026-12-09).",
               files=files, typography="Red Roman override local to this reel; shared defaults unchanged",
               visual_qa="Required before render"),
          open(os.path.join(P, "approved_assets.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", len(files))
