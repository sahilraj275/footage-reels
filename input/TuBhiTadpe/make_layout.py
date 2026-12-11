"""Builds lyrics_layout.json + verified_lyrics.txt for Tu Bhi Tadpe.
Words and onsets read frame-by-frame from the user's reference reel (same audio, corr 0.99998, lag 0).
Urdu line 7 corrected from the reference's typo (دڑھکے) to دھڑکے; Roman DHADKE likewise (reference: TADKE).
"""
import json, os

P = os.path.dirname(os.path.abspath(__file__))
LINES = [  # (line start, Urdu, [(Roman word, onset)])
    (2.900, "تو بھی تڑپے", [("TU", 2.900), ("BHI", 3.233), ("TADPE", 3.600)]),
    (4.700, "جیویں میں تڑپاں", [("JIVE", 4.700), ("MAIN", 5.133), ("TADPAN", 5.433)]),
    (6.600, "تیرا دل نا لگے", [("TERA", 6.600), ("DIL", 7.000), ("NA", 7.333), ("LAGE", 7.433)]),
    (8.333, "لگے زہن وی نا", [("LAGE", 8.333), ("ZEHAN", 8.633), ("VI", 9.133), ("NA", 9.400)]),
    (10.000, "بچیا کی ہُن", [("BACHEYA", 10.000), ("KI", 10.833), ("HUN", 11.033)]),
    (11.533, "کچھ کہن نو ہاں", [("KUCH", 11.533), ("KEHN", 12.033), ("NU", 12.533), ("HAAN", 12.833)]),
    (13.433, "دل دھڑکے نا تے", [("DIL", 13.433), ("DHADKE", 13.833), ("NA", 14.433), ("TE", 14.933)]),
    (15.233, "میں مر جاں", [("MAIN", 15.233), ("MAR", 15.633), ("JAA", 16.000)]),
]
UR_CY, EN_CY, UR_SIZE, EN_SIZE = 0.46, 0.485, 92, 210


def el(kind, text, cy, size, on, end, force):
    return dict(kind=kind, text=text, cx=0.5, cy=cy, size=size, on=on, end=end, force=force)


groups = []
for i, (start, ur, words) in enumerate(LINES):
    g_start = 0 if i == 0 else start            # frame-0 hook: first Urdu line readable from frame 0
    g_end = LINES[i + 1][0] if i + 1 < len(LINES) else None
    els = [el("urp", ur, UR_CY, UR_SIZE, g_start, None, "white")]
    for j, (w, on) in enumerate(words):
        end = words[j + 1][1] if j + 1 < len(words) else None
        els.append(el("en", w, EN_CY, EN_SIZE, on, end, "red"))
    groups.append([g_start, g_end, els])

json.dump(groups, open(os.path.join(P, "lyrics_layout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
with open(os.path.join(P, "verified_lyrics.txt"), "w", encoding="utf-8") as f:
    f.write("# Source: on-screen lyrics of the user's reference reel; audio identical to song.mp3.\n")
    f.write("# Song title/singer NOT verified (audio filename: Instagram 'track on loop' clip).\n")
    for start, ur, words in LINES:
        f.write(f"{start:6.3f}  {ur}  |  {' '.join(w for w, _ in words)}\n")
print(len(groups), "groups")
