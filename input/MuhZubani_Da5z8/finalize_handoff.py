"""Persist a completion handoff only after verified final delivery and cleanup."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json

c=read_json(P/'completion_verification.json');assert c['status']=='COMPLETE'
d=c['delivery'];a=c['audio'];sha=c['video_sha256']
entry=(f'- **MUH ZUBANI FINAL DELIVERED / COMPLETE, 2026-12-13:** '
 f'`input/{P.name}` is complete. User approved the shown four Pinterest shots and disclosed native 720x1280 upscaling, then requested final build and sync. '
 f'Order: rainy flowering street, warm lamp through flowers above an archway, empty waterside bench, empty curved night road. '
 f'Exact sources, source-in 0, speed 1 and cuts 8.95/14.70/18.90 seconds retained. '
 f'Sole 742-frame 1080x1920/30fps/direct 9Mbps two-pass UPLOAD: {c["bytes"]:,} bytes, SHA256 `{sha}`. '
 f'All {c["technical_checks"]} technical checks, full-audio verification and actual encoded phone/motion/hook/two-cover review passed. '
 f'Audio: {a["source_samples_48k"]} source samples retained; delay {a["delay_samples"]} samples, correlation {a["correlation"]:.9f}. '
 'Established Archivo Black 78/Allison 72, house grade, push, pop, closing loop and fixed watermark retained. '
 'Opening uses disclosed existing per-shot gamma .75 before the house grade; other shots use gamma 1. '
 'Initial gamma 1 contrast failure is preserved under `revisions/opening_gamma1`; no shared threshold changed. '
 'Actual source reviews cover 20 context frames, 20 crops and 72 ordered motion samples; 36 composed phone frames plus 14 revised opening frames inspected. '
 'The closing source retains its small original creator mark: after full-size inspection disclosed it and blocked delivery, user replied sync it, explicitly accepting this exact rendered video. Raw failed watermark checks remain preserved; the source stays watermarked/rejected for normal future selection. Local source authorization1.2.0, adapter/configuration and baseline1.2.0 pin this exception; no cropping or shared rule change. All 15 handwritten-word reveal checks and pass reset passed. Local four-library allocation, exact-source 720 authorization, configuration snapshot, composition and validation baseline are pinned; shared defaults remain unchanged. '
 f'Exact five-file package (one UPLOAD, two covers and two Captions files) is SHA256 verified on Desktop and in the mounted Drive folder at `{Path(d["desktop"]).name}`. '
 'Independent cloud upload completion is unconfirmed. '
 f'All {c["library"]["old_catalog_paths_sizes_mtimes_md5_preserved"]} prior library paths/sizes/mtimes/catalog MD5s preserved; four source archives dual-hash verified and delivery uses recorded. '
 f'Pinterest collection: {c["pinterest_collection_count"]}. Scoped redundant audio/pass files recycled after verification; no permanent deletion or bin emptying. '
 'Poet, reciter, recording version, footage creators, country and licence remain unverified. '
 'Previous three-shot preparation is preserved under `revisions/three_shot_preparation`; four-shot migration is verified. '
 'Current completion/recipe/RESUME/QA/delivery receipts are authoritative. NEXT: no pending render, sync, library or cleanup work. Future requested re-sync copies the completed package unchanged. Earlier pending/running entries are superseded.\n\n')
status=ROOT/'docs/IMPLEMENTATION_STATUS.md';text=status.read_text(encoding='utf-8')
marker='## Current work and next action\n\n';assert marker in text
if '**MUH ZUBANI FINAL DELIVERED / COMPLETE' not in text:status.write_text(text.replace(marker,marker+entry,1),encoding='utf-8')
history=ROOT/'docs/PROJECT_HISTORY.md';text=history.read_text(encoding='utf-8')
if '**MUH ZUBANI FINAL DELIVERED / COMPLETE' not in text:
 pos=text.index('\n')+1;history.write_text(text[:pos]+'\n'+entry+text[pos:],encoding='utf-8')
resume=(f'# Muh Zabani — complete\n\nFinal video: `{c["video"]}`. SHA256 `{sha}`.\n\n'
 f'Five-file package verified on Desktop at `{d["desktop"]}` and Drive at `{d["drive"]}`. '
 'Independent cloud completion is unconfirmed.\n\n'
 'Exact four selected shots and full original audio retained. Technical/audio/opening checks passed; user sync it explicitly accepted the disclosed small original creator mark in the closing shot. Original failed watermark checks remain saved; exact-video exception pinned in visible_creator_mark_authorization.json and baseline1.2.0. '
 'Library preservation and scoped reversible cleanup are complete. See `completion_verification.json`, `encoded_review.json`, '
 '`recipe_memory.json` and the output delivery manifest.\n\n'
 'No pending work. Future re-sync must copy the existing package unchanged via `engine/deliver_muh_zubani.py sync`; '
 'do not re-render, reselect sources or repeat cleanup.\n')
(P/'RESUME.md').write_text(resume,encoding='utf-8')
recipe=read_json(P/'recipe_memory.json');recipe.update(current_stage='COMPLETE_DELIVERED_FOLDER_VERIFIED',
 delivery=d,composition='composition.json',source_authorization='source_authorization.json',
 protected_style='ArchivoBlack78/Allison72/housegrade/push.07/pop.12/loop.36,.20/fixedwatermark/fulloriginalaudio',
 shots=read_json(P/'shot_selection.json')['shots'],next='No pending work; requested re-sync copies completed package unchanged.')
write_json(P/'recipe_memory.json',recipe)
print('Shared implementation status, project history, final recipe and resume handoff updated.',flush=True)
