# MohabbatSiZamana_DgRfT — COMPLETE: DESKTOP + DRIVE FOLDER DELIVERED (2026-12-17)

Source: Downloads `snowfall-kashmir-snowfall-winter-kashmir-destina-Dg-RfTIyoll.mp3` (17.718 s; SHA256 018c5235…b36e), copied to `song.mp3`.
Lyrics (dual hi/ur ASR agree; not checked against a published lyric; title/singer UNVERIFIED): see `verified_lyrics.txt`.
Job: `signature.json` (intezaar-song, auto intro; measured reveal frame 92 = 3.067 s, reason phrase). Cuts on song clock 6.067/9.1/11.6/14.9; 531 frames.
Hooks: 5 scored candidates in signature.json; recommended #1 "Sab kehte hain, tum pagal ho gaye ho. ❤️" (92) -> reply "ye dil tera deewana si".
Shots: `shot_selection.json` (5 Pinterest afternoon-intake clips, all native 720x1280, unused before). Grids under `review/`.
Previews: output/MohabbatSiZamana_DgRfT/review_v1_transition_hd.mp4, review_v1_shots.jpg, review_v1_shots_montage.mp4.

NEXT: wait for explicit approval of v1 (hook + intro + ordered shots + upscale). Then `python engine/render_intro.py input/MohabbatSiZamana_DgRfT/signature.json --out output/MohabbatSiZamana_DgRfT/MohabbatSiZamana_UPLOAD.mp4`
(lock intro.duration to the approved 92/30 first, remove review_hd), verify, QA, deliver per AGENTS.md. Do NOT render before approval.

Known renderer bug (not fixed, needs user OK to touch the protected renderer): `engine/intro/signature.py` fits() calls ink(w, ROOT);
a hook token equal to a preset word ("Kis", "Intezaar", "mai", "hoo??") keeps its mask and is opened from the repo root -> FileNotFoundError.
Workaround used: hook #3 reworded from "Kis se milke…" to "Kaun mila tha, jisse sab badal gaya?".

## v2 (2026-12-17): user asked the lyric font to match Jab Chali Sard Hawa and the other reels
Lyrics now via engine/render_mohabbat_si_zamana.py (clone of render_jab_chali_sard_hawa.py; only paths/shots/output differ) with lyrics_layout.json
(red Bebas 210 per word + white Urdu 92 phrase) and picks/shot_0N.mp4 (byte copies of the five library clips; hashes in approved_assets.json, pending).
Stills: output/MohabbatSiZamana_DgRfT/review_v2_typography.jpg. After approval: render main edit, then signature job using main_reel, lock reveal 92, UPLOAD, verify_signature, QA, deliver.

## v3 (2026-12-17): user "make the urdu one small or thin" -> Urdu 64 px, thinning .35/.65 (Kya Yeh Mumkin 4.0.1 values) in lyrics_layout.json + render_mohabbat_si_zamana.py. Stills review_v3_*.jpg.

## Final (2026-12-17) — user: "approved, build the final reel and sync it"
output/MohabbatSiZamana_DgRfT/MohabbatSiZamana_UPLOAD.mp4 (532 fr, SHA256 dbf43533c35ce2aacf5105dcee341a35da03a661b317c9312097f21a8d415895); QA output/.../qa_upload/report.json PASS (technical + manual).
Desktop: C:/Users/shahi/OneDrive/Desktop/Footage Reels/MohabbatSiZamana_DeewanaDil (5 files, SHA256 in output/.../delivery_manifest.json).
Drive: NOT DONE — H: not mounted. Retry: robocopy "<Desktop folder>" "H:/My Drive/Footage Reels/MohabbatSiZamana_DeewanaDil" /E, then SHA256-check every manifest file.
Then cleanup (recycle, not delete): MohabbatSiZamana_UPLOAD_untagged.mp4/.render.json, MohabbatSiZamana_main.mp4 (intermediate), review stills, picks/ (byte copies of library clips), Downloads mp3 (copy kept as input song.mp3).
Hook history recorded by renderer; Pinterest usage recorded for S01-S05.

## Drive (2026-12-17): user asked to start Google Drive and sync. H: mounted; sync_drive.py robocopy + SHA256: all 5 files verified. Untagged render recycled. NEXT: none.
