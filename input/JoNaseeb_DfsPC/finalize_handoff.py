"""Write shared completion state only after verified final delivery."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json
c=read_json(P/'completion_verification.json');assert c['status']=='COMPLETE'
d=c['delivery'];a=c['audio'];sha=c['video_sha256'];assert c['frames']==603
entry=(f'- **JO NASEEB FINAL DELIVERED / COMPLETE, 2026-12-13:** `input/{P.name}` is complete. '
 'User approved the displayed three native720x1280 Pinterest shots and upscaling: "Yes, build with these three shots". '
 'Order is small bonfire above distant city lights, night rain beneath a balcony roof, then dark sky framed by palms/green trees. '
 'Exact source bytes, in-points0/1/0, speed1 and cuts4.90/14.04 seconds retained. '
 f'Sole603-frame1080x1920/30fps/direct9Mbps2passUPLOAD: {c["bytes"]:,} bytes, SHA256 `{sha}`. '
 f'All{c["technical_checks"]} technical checks, encoded opening and actual55phone/18motion/7hook/two-cover reviews passed. '
 f'Full audio retained: {a["source_samples_48k"]} source samples, delay{a["delay_samples"]}, correlation{a["correlation"]:.9f}. '
 'Existing ArchivoBlack78/Allison72, house grade, gamma1 on all shots, push/pop/closingloop/fixedwatermark and upload settings retained. '
 'Actual15context+15crop+54orderedmotion and45composedphone frames inspected; selected interval native top/bottom details checked at start/middle/end before final build. '
 'No embedded creator marks observed in inspected source/encoded evidence; no watermark or hook waiver. '
 'Initial rain flash near source.3s excluded by in1; later original blue lighting flash around reel7.2-8.4s retained, with text readability checked. '
 'All11handwritten word reveal/onset/passreset checks passed. '
 'The fire opening won actual candidate comparison and passed composed preflight without exposure changes; final encoded hook passed unchanged thresholds. '
 'Snapshot, source720authorization, renderer binding and baseline1.0.2 are pinned; shared library cap3/provider order/quality settings unchanged. '
 f'Five-file package (oneUPLOAD, two covers and Captions/two files) Desktop/Drive-folderSHA256 verified at `{Path(d["desktop"]).name}`; independent cloud upload completion unconfirmed. '
 f'All{c["library"]["old_catalog_paths_sizes_mtimes_md5_preserved"]} prior catalog paths/sizes/mtimes/MD5s preserved; three archives dual-hash verified and delivery uses recorded; Pinterest{c["pinterest_collection_count"]}. '
 'Only verified redundant audio/pass files recycled; no permanent deletion or bin emptying. '
 'Dual Hindi/Urdu ASR supports wording and approximate word timing; poet, reciter, recording version, footage creators, country/licence and recording device remain unverified. '
 'Matching anonymous blog wording did not establish authorship. No direct-listening claim. '
 'Completion/QA/delivery/recipe/RESUME receipts are current. NEXT no pending render/sync/library/cleanup; future re-sync copies the completed package unchanged.\n\n')
f=ROOT/'docs/IMPLEMENTATION_STATUS.md';s=f.read_text(encoding='utf-8');marker='## Current work and next action\n\n';assert marker in s
if '**JO NASEEB FINAL DELIVERED / COMPLETE' not in s:f.write_text(s.replace(marker,marker+entry,1),encoding='utf-8')
f=ROOT/'docs/PROJECT_HISTORY.md';s=f.read_text(encoding='utf-8')
if '**JO NASEEB FINAL DELIVERED / COMPLETE' not in s:
 i=s.index('\n')+1;f.write_text(s[:i]+'\n'+entry+s[i:],encoding='utf-8')
(P/'RESUME.md').write_text(f'# Jo Naseeb — complete\n\nFinal: `{c["video"]}`, SHA256 `{sha}`.\n\n'
 f'OneUPLOAD/two covers/Captions package verified at Desktop `{d["desktop"]}` and mounted Drive `{d["drive"]}`. Independent cloud completion unconfirmed.\n\n'
 'Exact three approved sources, in0/1/0, speed1, cuts4.90/14.04 and full originalaudio retained. Gamma1/current style unchanged. '
 'Technical/audio/opening and actual encoded phone/motion/covers reviews pass; no embedded-mark or hook exception. Source provenance and recording credits remain unknown. '
 'Library preservation and scoped reversible cleanup completed. See completion_verification.json, encoded_review.json, source_authorization.json, validation_baseline.json and recipe_memory.json.\n\n'
 'No pending work. Future requested sync uses `engine/deliver_jo_naseeb.py sync` to copy the existing package unchanged. Do not re-render, reselect sources or repeat cleanup.\n',encoding='utf-8')
r=read_json(P/'recipe_memory.json');r.update(current_stage='COMPLETE_DELIVERED_FOLDER_VERIFIED',video=c['video'],video_sha256=sha,delivery=d,
 shots=read_json(P/'shot_selection.json')['shots'],next='No pending work. Future sync copies completed package unchanged; no rerender/reselection/repeated cleanup.')
write_json(P/'recipe_memory.json',r)
print('Shared final handoff, project history and recipe updated.',flush=True)
