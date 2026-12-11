"""Builds lyrics_layout.json for Mohabbat Ki Raahon (Tumhe Dillagi lineage).
Typography identical to Tu Bhi Tadpe (user 2026-12-09: "typography should match to the previous video"):
white Urdu phrase 92 px at cy .46, one red Bebas Roman word (cap 210 px) at cy .485.
Lyrics user-approved 2026-12-09. Word onsets: faster-whisper hi/ur word starts reconciled with
snap_onsets.py rises (see verified_lyrics.txt). Line 1 split at AAKAR (3.54) into two shots.
"""
import json, os

P = os.path.dirname(os.path.abspath(__file__))
LINES = [  # (line start, Urdu, [(Roman word, onset)])
    (0.000, "محبت کی راہوں میں", [("MOHABBAT", 0.000), ("KI", 1.570), ("RAAHON", 1.860), ("MEIN", 3.260)]),
    (3.540, "آکر تو دیکھو", [("AAKAR", 3.540), ("TO", 5.080), ("DEKHO", 5.500)]),
    (6.970, "تیرے لیے میں جیوں", [("TERE", 6.970), ("LIYE", 8.000), ("MAIN", 8.920), ("JIYUN", 9.690)]),
    (10.760, "تجھ پہ ہی میں جان دوں", [("TUJH", 10.760), ("PE", 11.180), ("HI", 11.460), ("MAIN", 11.660),
                                       ("JAAN", 12.550), ("DOON", 13.320)]),
    (14.170, "دل کی کہوں، دل کی سنوں", [("DIL", 14.170), ("KI", 14.620), ("KAHUN", 14.830), ("DIL", 15.850),
                                         ("KI", 16.320), ("SUNUN", 16.510)]),
    (17.220, "عشق ہے، دل لگی نہیں ہے", [("ISHQ", 17.220), ("HAI", 17.700), ("DILLAGI", 18.270), ("NAHI", 19.580)]),
]
UR_CY, EN_CY, UR_SIZE, EN_SIZE = 0.46, 0.485, 92, 210   # same as input/TuBhiTadpe/make_layout.py


def el(kind, text, cy, size, on, end, force):
    return dict(kind=kind, text=text, cx=0.5, cy=cy, size=size, on=on, end=end, force=force)


groups = []
for i, (start, ur, words) in enumerate(LINES):
    g_start = 0 if i == 0 else start
    g_end = LINES[i + 1][0] if i + 1 < len(LINES) else None
    els = [el("urp", ur, UR_CY, UR_SIZE, g_start, None, "white")]
    for j, (w, on) in enumerate(words):
        end = words[j + 1][1] if j + 1 < len(words) else None
        els.append(el("en", w, EN_CY, EN_SIZE, on, end, "red"))
    groups.append([g_start, g_end, els])

json.dump(groups, open(os.path.join(P, "lyrics_layout.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(len(groups), "groups")
