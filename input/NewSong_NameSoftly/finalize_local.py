"""Persist the checked local final after actual encoded visual review."""
from pathlib import Path
import sys,shutil,json
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OUT=ROOT/'output/NewSong_NameSoftly'
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash

def main():
    report=read_json(OUT/'qa_master/report.json')
    assert report['technical_status']=='PASSED'
    assert report['manual_status']=='PASSED', 'Inspect encoded phone and temporal sheets before finalization'
    assert report['hook_exit_code']==0,'Hook must pass or be resolved before finalization'
    src=Path(report['video']);target=OUT/'TuMeraNaamLe_FINAL.mp4'
    assert file_hash(src)==report['sha256']
    if not target.exists():shutil.copy2(src,target)
    assert file_hash(target)==file_hash(src)
    state=read_json(P/'footage/progress.json')
    state['render']['status']='FINISHED_QA_REQUIRED'
    state['render']['qa']=dict(status='PASSED',technical_report=str(OUT/'qa_master/report.json'),report_sha256=file_hash(OUT/'qa_master/report.json'),actual_encoded_visual_review=True,hook='numbers OK',final_local_file=str(target),final_sha256=file_hash(target))
    write_json(P/'footage/progress.json',state)
    recipe=dict(date='2026-12-08',title='Tu Mera Naam Le / Phir Se Pyaar',project='NewSong_NameSoftly',authorization='User: make the final video',status='FINAL_LOCAL_QA_PASSED',final=str(target),sha256=file_hash(target),bytes=target.stat().st_size,audio=dict(file=str(P/'song.mp3'),sha256=file_hash(P/'song.mp3'),duration=15.024717,unchanged_start_to_end=True,qa=report['audio']),video=dict(width=1080,height=1920,fps=30,frames=451,cuts=[6.12,11.98],grade='moody_cinema',push=.07,seed=7,watermark='© @scenebysahil',text='Bebas ghost Roman+Edge-shaped Urdu Nastaliq; word pairs then phrase mode, opening full Urdu hook and standard loop return'),selected_sources=read_json(P/'selected_sources.json'),approval_assets=str(P/'approved_assets.json'),configuration=str(P/'footage/configuration/manifest.json'),render_inputs=str(P/'footage/render_inputs.json'),renderer=str(ROOT/'engine/render_namesoftly.py'),renderer_sha256=file_hash(ROOT/'engine/render_namesoftly.py'),qa=report,source_retired='720pPexels4603941 excluded after highest-format clarification; no further retry needed',delivery=dict(scope='Local final video only',desktop_package=False,drive_sync=False,cleanup=False),pending='User viewing/feedback. No render or technical QA work remains. Delivery pack/Drive only on request. Recording singer/version still unverified.')
    write_json(P/'recipe_memory.json',recipe)
    for name in ['IMPLEMENTATION_STATUS.md','PROJECT_HISTORY.md']:
        path=ROOT/'docs'/name
        note='\n- 2026-12-08 - TU MERA NAAM LE / PHIR SE PYAAR FINAL CREATED LOCALLY: user "make the final video". Exact selected portrait sources216199/35625491/227567 retained,2library+1fresh, sourcein0.15/speed1; cuts6.12/11.98. Full15.024717s audio,451frames1080x1920/30. Existing moody_cinema, standard7percent push, Bebas+shaped Urdu, frame0full Urdu hook and fixed watermark. Actual exact-interval context/crop/motion source reviews94/92/92and17phone lyric stills passed; actual encoded phone/motion/cut/loop review plus full decode/audio/BT709/hook QA PASSED. Final '+str(target)+' SHA256 '+recipe['sha256']+'. Audio samples '+str(report['audio']['source_samples_48k'])+'/'+str(report['audio']['output_samples_48k'])+', delay '+str(report['audio']['delay_samples'])+', correlation '+str(report['audio']['correlation'])+'. All source/review/binding/QA/recipe files saved for either agent. No new search or resolution exception; retired720p couple untouched. No Desktop/Drive package, cloud sync, publication-use claim or cleanup requested/performed. Ready for user viewing.\n'
        path.write_text(path.read_text(encoding='utf-8')+note,encoding='utf-8')
    print(str(target));print('SHA256',recipe['sha256']);print('Size',recipe['bytes'])

if __name__=='__main__':main()
