from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash
qa=ROOT/'output'/P.name/'qa_upload';r=read_json(qa/'report.json')
assert r['technical_status']==r['reference_layout_qa']['status']=='PASSED'
assert file_hash(r['video'])==r['sha256']
review=dict(status='PASSED',video_sha256=r['sha256'],reviewer='Codex actual local image inspection',inspected=['encoded_phone_sheet_1.jpg','encoded_phone_sheet_2.jpg','encoded_phone_sheet_3.jpg','encoded_phone_sheet_4.jpg','encoded_motion_sheet.jpg','word_boundary_sheet_1.jpg','word_boundary_sheet_2.jpg','word_boundary_sheet_3.jpg','word_boundary_sheet_4.jpg','../WoBhiApne_cover1_fire.jpg','../WoBhiApne_cover2_rain.jpg'],observations=['Title visible from frame zero; warm square-only film burns and black bars retain approved reference layout.','Fire moves naturally with changing flames/embers; hard cut to rain at8.4s, no blank unexpected panel or ending glitch.','Small serif line keeps fixed phrase position;20before/after samples show no future-word leak and correct onset fade. Word timings follow reviewed reference visual timings; no claim of direct audio listening.','Full first phrase at7.8s and final phrase at12.5s readable for covers; text over high flame briefly has reduced contrast at5.5s, consistent with reviewed composition; selected cover avoids that moment.','Rain texture/scene stays naturally subtle, composed text clearly readable and heart/watermark inside frame.','Raw whole-frame hook failures retained for intentional black graphic intro. Approved reference-layout checks and unchanged18/30/25/3 first-footage thresholds all pass.'],limitations=['Reference exact font unknown; approved Times New Roman approximation.','Source720rain upscale/provenance scope retained; country/creator/licence unverified.'])
write_json(qa/'visual_qa.json',review)
w=read_json(qa/'word_boundary_manifest.json');assert w['video_sha256']==r['sha256'];w['manual_status']='PASSED';w['review']=str(qa/'visual_qa.json');write_json(qa/'word_boundary_manifest.json',w)
r['manual_status']='PASSED';r['manual_review']=str(qa/'visual_qa.json');write_json(qa/'report.json',r)
print('Actual encoded visual review recorded PASSED; sole upload unchanged.')
