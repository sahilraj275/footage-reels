"""Rebind the authorized colour revision without resetting approved footage."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OUT=ROOT/'output/NewSong_NameSoftly'
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash,load_profile
from footage.render_handoff import bind_renderer
from footage.workflow import FootageWorkflow

def main():
    plan=read_json(P/'shot_plan.json');state=read_json(P/'footage/progress.json')
    assert all(x['status']=='APPROVED' for x in state['shots'].values())
    contract=bind_renderer(P,plan,ROOT/'engine/render_namesoftly.py')
    contract['output']=str(OUT/'NewSong_NameSoftly_dark_roman_render.mp4')
    assert not Path(contract['output']).exists(),'Preserve an existing revision rather than overwrite it'
    contract['revision']=dict(name='dark_roman_20261208',authorization='User corrects light Roman versus earlier dark text',lyrics_layout_sha256=file_hash(P/'lyrics_layout.json'),approved_assets_sha256=file_hash(P/'approved_assets.json'),phone_previews_reviewed=[0,4.3,6.166667,9.4,12.9,15])
    write_json(P/'footage/render.json',contract)
    state['render']['qa']=dict(status='PENDING_USER_COLOUR_CORRECTION',previous_report=str(OUT/'qa_master/report.json'),previous_final=str(OUT/'TuMeraNaamLe_FINAL.mp4'))
    write_json(P/'footage/progress.json',state)
    sequence=read_json(P/'footage/sequence_review.json')
    sequence['notes']['lyric_framing']+=' User-directed colour revision: actual phone previews checked; dark Roman28/26/26at0.72 and white shaped Urdu stay readable across all3shots and loop. Closing block moved0.205height down onto brighter wet sand; other positions/type/onsets/sources retained.'
    write_json(P/'footage/sequence_review.json',sequence)
    revision=read_json(P/'revisions/dark_roman_20261208/revision.json');revision.update(status='PREVIEW_QA_PASSED_READY_TO_RENDER',new_layout_sha256=file_hash(P/'lyrics_layout.json'),renderer_sha256=file_hash(ROOT/'engine/render_namesoftly.py'),urdu_contrast='Existing white Urdu held over dark Roman, avoiding black-on-black overlaps.',closing_placement='Closing block0.205height lower onto bright wet sand, away from dark waves.');write_json(P/'revisions/dark_roman_20261208/revision.json',revision)
    old=read_json(P/'recipe_memory.json');old['status']='USER_REJECTED_LIGHT_ROMAN_REVISION_IN_PROGRESS';old['pending']='Dark Roman correction rendering; prior numeric/technical pass is not user visual acceptance.';write_json(P/'recipe_memory.json',old)
    flow=FootageWorkflow(P,P/'shot_plan.json',load_profile());state,summary=flow.run()
    print('Approved source states preserved:',[x['status'] for x in state['shots'].values()])
    print('Render:',state['render']['status'],'PID',state['render'].get('pid'))
    assert state['render']['status']=='RUNNING',state['render']

if __name__=='__main__':main()
