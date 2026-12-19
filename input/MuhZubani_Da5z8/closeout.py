from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
from footage.shared_project import validate_repository
OUT=ROOT/'output'/P.name
assert not validate_repository()['errors']
completion=read_json(P/'delivery_complete.json');delivery=read_json(OUT/'delivery_manifest.json');r=read_json(OUT/'qa_upload/report.json')
assert completion['status']=='DELIVERED_LIBRARY_RECORDED_SCOPED_CLEANUP_COMPLETE'
assert delivery['status']=='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED'
assert len(delivery['files'])==5 and r['technical_status']==r['manual_status']=='PASSED' and r['hook_exit_code']==0
checks=[]
for row in delivery['files']:
 for root in [delivery['desktop'],delivery['drive']]:
  p=Path(root)/row['file'];assert p.stat().st_size==row['bytes'] and file_hash(p)==row['sha256'];checks.append(str(p))
for row in read_json(P/'local_package.json')['files']:
 assert file_hash(row['path'])==row['sha256'],'Localreviewedcover/packagechanged'
for root in [delivery['desktop'],delivery['drive']]:
 assert len(list(Path(root).rglob('*.mp4')))==1
for row in read_json(P/'cleanup_receipt.json')['files']:
 assert not Path(row['path']).exists()
 if row['archive']:assert file_hash(row['archive'])==row['sha256']
collection=read_json(ROOT/'library/pinterest/catalog.json')
for row in read_json(P/'source_library_preservation.json')['files']:
 assert file_hash(row['library_path'])==row['sha256'] and file_hash(row['library_path'],'md5')==row['md5']
 e=collection['entries'][row['sha256']]
 assert any(u['project']==P.name for u in e['usage_history'])
write_json(P/'completion_verification.json',dict(status='COMPLETE',date='2026-12-13',video=r['video'],video_sha256=r['sha256'],bytes=r['bytes'],frames=r['frame_count'],technical_checks=len(r['checks']),audio=r['audio'],manual_review='42encodedphone+24motion+7hook+2covers actualvision; visible closing-source mark explicitly accepted by user sync it',visible_creator_mark_exception=read_json(P/'visible_creator_mark_authorization.json'),hook_output=r['hook_output'],delivery=delivery,verified_delivery_paths=checks,library=read_json(P/'library_preservation_final.json'),pinterest_collection_count=len(collection['entries']),cleanup=read_json(P/'cleanup_receipt.json'),cloud_upload_confirmed=False,shared_validation='passed:0errors',next='No pendingrender/sync/library/cleanup. Future requestedresync copies completedpackage unchanged.'))
recipe=read_json(P/'recipe_memory.json');recipe.update(current_stage='COMPLETE_DELIVERED_FOLDER_VERIFIED',video=r['video'],video_sha256=r['sha256'],next='No pendingwork. Future requestedresync uses existingdeliverysync only; no rerender/reselection/repeatedcleanup.');write_json(P/'recipe_memory.json',recipe)
state=read_json(P/'footage/progress.json');state['render'].update(status='DELIVERED',output=r['video'],sha256=r['sha256'],delivery_manifest=str(OUT/'delivery_manifest.json'));write_json(P/'footage/progress.json',state)
print(f"COMPLETE: {r['bytes']} bytes; {r['frame_count']} frames; 10 deliverySHA256checks; Pinterest{len(collection['entries'])}; originalsources and priorlibrary preserved",flush=True)
