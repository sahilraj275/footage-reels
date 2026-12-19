from pathlib import Path
import sys,ctypes
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
OUT=ROOT/'output'/P.name;r=read_json(OUT/'qa_upload/report.json')
assert r['technical_status']=='PASSED' and all(r['checks'].values()) and r['hook_exit_code']==0
assert r['sha256']==file_hash(r['video'])
timing=read_json(P/'word_timing_validation.json');assert timing['status']=='PASSED' and timing['renderer_sha256']==file_hash(ROOT/'engine/render_yaadein_pagal.py')
qa=OUT/'qa_upload'
images=[*sorted(qa.glob('encoded_phone_sheet_*.jpg')),qa/'encoded_motion_sheet.jpg',qa/'PinterestFour_DgAwVy_UPLOAD_hook.jpg',OUT/'Yaadein_cover1_rain.jpg',OUT/'Yaadein_cover2_moonlight.jpg']
assert len(list(qa.glob('frame_*.jpg')))==48
review=dict(status='PASSED',reviewer='Codex actualvisioninspection',date='2026-12-13',video_sha256=r['sha256'],encoded_phone_samples=48,motion_samples=24,opening_samples=7,covers=2,
 observations=['FramezeroYA ADEIN readable atphone size overwarmrain; naturalrainmovement present andencodedhookpasses unchangedthresholds.',
 'Actualencodedwordreveals before/afterASR-derivedonsets inspected alongsidepassed11masktests; no future handwrittenwordleak observed. Directlisteningunavailable, no audibleversionclaim.',
 'Fourapprovedsources/order/speed1 retained; genuinebenchupwarddrift, subtledusk motion, flickeringfire/waterreflection matchsourceevidence. No unintendedblackcut/freeze seen in inspected samples.',
 'Naturalbrief lightningflash fromoriginalrain retained near3.3s, brieflyreducingwhite-scriptcontrast; recoveryseenimmediately. No syntheticlight/addedshake.',
 'Closingtext liesbelowbrightmoonreflection; openingwordreturnsduringlast.20s, fixedwatermarkretained.',
 'Twoactualencodedcovers inspected andreadable; no wrongsource/addedtitlecard. Native720softness remains undercurrentexactsourceapproval.'],
 files={str(p.relative_to(ROOT)):file_hash(p) for p in images},limits='Actualsampledencodedvision, not uninterruptedplayback; sourceprovenance/country/licence/reciter remainunknown.')
write_json(P/'encoded_review.json',review);r['manual_status']='PASSED';r['manual_review_file']=str(P/'encoded_review.json');write_json(OUT/'qa_upload/report.json',r)
state=read_json(P/'footage/progress.json');state['render'].update(status='QA_PASSED',output=r['video'],sha256=r['sha256']);write_json(P/'footage/progress.json',state)
print('Encodedphone/motion/hook/2covers actualreview PASS',flush=True)
