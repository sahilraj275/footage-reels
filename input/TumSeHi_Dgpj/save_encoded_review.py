import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent;OUT=ROOT/'output'/P.name
q=OUT/'qa_upload/report.json';r=json.loads(q.read_text(encoding='utf-8'))
assert r['technical_status']=='PASSED' and r['hook_exit_code']==1
r['manual_status']='PASSED'
r['manual_review']=dict(date='2026-12-10',reviewer='Codex actual encoded4phone sheets and ordered24frame motion sheet',observations='Red Roman and fine white shaped Urdu match checked style. S02text clear of overhead ornaments at lower-left pavement; water words above small sun and skyline. Source motion/cut samples coherent, watermark fixed, loop returns opening phrase with no black frame. Full audio/technical checks passed. Dark opening visually legible but low global contrast remains a separate FAILED numeric hook gate.',inspected=['encoded_phone_sheet_1.jpg','encoded_phone_sheet_2.jpg','encoded_phone_sheet_3.jpg','encoded_phone_sheet_4.jpg','encoded_motion_sheet.jpg'],delivery_approved=False,unresolved='Only frame0contrast19<30; do not bypass delivery gate or infer a waiver.')
q.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
subprocess.run([sys.executable,str(ROOT/'engine/footage_fetch.py'),'resume',P.name],cwd=ROOT,check=True)
recipe=json.loads((P/'recipe_memory.json').read_text(encoding='utf-8'));recipe.update(date='2026-12-10',status='ENCODED_QA_PASSED_HOOK_CONTRAST_BLOCKED',process='No render running; sole UPLOAD complete. Prior PIDs are historical.',video_sha256=r['sha256'],video_bytes=r['bytes'],next='Resolve only opening contrast19<30: eight alternative street in-points all below30 without grade change; concrete brighter-first existing-light-street preview preparing. Preserve current video/source/state. User choice needed before changing approved sequence or retaining a hook warning.',pending=['opening hook contrast decision','delivery','library archive/use record']);(P/'recipe_memory.json').write_text(json.dumps(recipe,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Actual encoded manual review saved. Existing hook failure retained; no delivery.',flush=True)
