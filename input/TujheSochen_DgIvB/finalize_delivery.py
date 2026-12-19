"""Close out only after exact delivery, library preservation and recycling receipts exist."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
out=ROOT/'output'/P.name;r=read_json(out/'qa_upload/report.json')
done=read_json(P/'delivery_complete.json');assert done['status']=='DELIVERED_LIBRARY_RECORDED_SCOPED_CLEANUP_COMPLETE'
assert done['video_sha256']==r['sha256']==file_hash(r['video'])
delivery=read_json(out/'delivery_manifest.json');assert delivery['status']=='DESKTOP_AND_DRIVE_FOLDER_SHA256_VERIFIED' and len(delivery['files'])==5
for row in delivery['files']:
 for root in ['desktop','drive']:assert file_hash(Path(delivery[root])/row['file'])==row['sha256']
preserved=read_json(P/'library_preservation_final.json');assert preserved['old_catalog_paths_sizes_mtimes_md5_preserved']==len(read_json(P/'library_inventory_before.json'))
assert len(preserved['selected_sources_md5_sha256_verified'])==3
for row in preserved['selected_sources_md5_sha256_verified']:
 assert file_hash(row['library_path'])==row['sha256'] and file_hash(row['library_path'],'md5')==row['md5']
cleanup=read_json(P/'cleanup_receipt.json');assert cleanup['method']=='SendToRecycleBin' and cleanup['bin_emptied'] is False
for row in cleanup['files']:
 assert row['status']=='RECYCLED' and not Path(row['path']).exists()
 if row.get('archive'):assert file_hash(row['archive'])==row['sha256']
collection=read_json(ROOT/'library/pinterest/catalog.json')
selected=read_json(P/'selected_sources.json')
for source in selected:assert any(u['project']==P.name for u in collection['entries'][source['sha256']]['usage_history'])
waiver=read_json(P/'hook_delivery_authorization.json');assert waiver['approved'] and waiver['video_sha256']==r['sha256'] and waiver['hook_output']==r['hook_output']
state=read_json(P/'footage/progress.json');state['render']['qa'].update(status='PASSED',opening_motion_status='FAILED_NUMERICALLY_USER_ACCEPTED_FOR_EXACT_DELIVERY',authorization_sha256=file_hash(P/'hook_delivery_authorization.json'));state['render']['delivery']=dict(status='DELIVERED_SYNC_VERIFIED',receipt=str(out/'delivery_manifest.json'),cloud_upload_confirmed=False);write_json(P/'footage/progress.json',state)
delivery.update(opening_motion_warning_user_accepted=True,authorization_sha256=file_hash(P/'hook_delivery_authorization.json'));write_json(out/'delivery_manifest.json',delivery)
r['delivery_authorization']=dict(path=str(P/'hook_delivery_authorization.json'),sha256=file_hash(P/'hook_delivery_authorization.json'),user_answer='sync',scope='Currentvideo firstsecondmotion1.1<3 only; rawhook failure retained');write_json(out/'qa_upload/report.json',r)
pkg=read_json(out/'local_package.json');pkg.update(status='DELIVERED_DESKTOP_DRIVE_FOLDER_SHA256_VERIFIED',opening_motion_acceptance='Currentuser sync after exactwarning disclosure; rawmotion1.1<3 retained.');write_json(out/'local_package.json',pkg)
recipe=read_json(P/'recipe_memory.json');recipe.update(status='DELIVERED_LIBRARY_PRESERVED_SCOPED_CLEANUP_COMPLETE',delivery=dict(status=delivery['status'],desktop=delivery['desktop'],drive=delivery['drive'],files=len(delivery['files']),cloud_upload_confirmed=False,robocopy_exit_code=delivery['robocopy_exit_code']),maintenance=dict(old_library_paths_preserved=preserved['old_catalog_paths_sizes_mtimes_md5_preserved'],catalog_entries=preserved['catalog_entries'],pinterest_clips=len(collection['entries']),selected_archives_verified=3,recycled_files=len(cleanup['files']),permanent_deletion=False,bin_emptied=False),next_action='No pending render, delivery, library update or cleanup. Preserve exactvideo/source approvals and warning acceptance. Future requestedresync: engine/deliver_tujhe_sochen.py sync only; no rerender, reselection or repeatedcleanup. Cloudcompletion remains unconfirmed.')
write_json(P/'recipe_memory.json',recipe)
summary=dict(status=recipe['status'],video_sha256=r['sha256'],files_verified=5,desktop=delivery['desktop'],drive=delivery['drive'],cloud_upload_confirmed=False,library_catalog_entries=preserved['catalog_entries'],old_paths_preserved=preserved['old_catalog_paths_sizes_mtimes_md5_preserved'],pinterest_clips=len(collection['entries']),recycled_files=len(cleanup['files']),all_three_archives_md5_sha256_verified=True)
write_json(P/'completion_verification.json',summary)
with (P/'RESUME.txt').open('a',encoding='utf-8') as f:f.write('\nCURRENT FINAL COMPLETION: '+recipe['status']+'. All5 exactDesktop/Drive-folder filesSHA256verified atFootage Reels/TujheSochen_SleeplessNights; cloudcompletionunconfirmed. User sync accepts onlycurrentvideo motionwarning1.1<3; rawcheck retained, sharedthresholdunchanged. Library all'+str(summary['old_paths_preserved'])+' priorpaths preserved,3archives MD5/SHA verified; Pinterest'+str(summary['pinterest_clips'])+'. Recycled'+str(summary['recycled_files'])+' verifiedredundantfiles, no permanentdeletion/binemptying. No pendingwork. recipe_memory/completion_verification authoritative; olderpending/runningnotes superseded.\n')
print(summary)
