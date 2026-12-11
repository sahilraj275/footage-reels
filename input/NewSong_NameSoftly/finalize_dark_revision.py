"""Publish the checked colour correction as a local final, retaining v1 bytes."""
from pathlib import Path
import sys,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OUT=ROOT/'output/NewSong_NameSoftly'
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash

def main():
    report_path=OUT/'qa_dark_roman/report.json';report=read_json(report_path)
    assert report['technical_status']=='PASSED' and report['manual_status']=='PASSED'
    assert report['hook_exit_code']==0 and 'numbers OK' in report['hook_output']
    source=Path(report['video']).resolve();target=OUT/'TuMeraNaamLe_DarkRoman_FINAL.mp4'
    assert source.is_relative_to(OUT.resolve()) and file_hash(source)==report['sha256']
    if not target.exists():shutil.copy2(source,target)
    assert file_hash(source)==file_hash(target)
    state=read_json(P/'footage/progress.json');state['render'].update(status='FINISHED_QA_REQUIRED',qa=dict(status='PASSED',technical_report=str(report_path),report_sha256=file_hash(report_path),actual_encoded_visual_review=True,hook='numbers OK',final_local_file=str(target),final_sha256=file_hash(target),revision='User-requested dark Roman correction'))
    write_json(P/'footage/progress.json',state)
    old=read_json(P/'revisions/dark_roman_20261208/before/recipe_memory.json');recipe=dict(old)
    recipe.update(status='FINAL_LOCAL_DARK_ROMAN_QA_PASSED',final=str(target),sha256=file_hash(target),bytes=target.stat().st_size,qa=report,renderer_sha256=file_hash(ROOT/'engine/render_namesoftly.py'),audio=dict(old['audio'],qa=report['audio']),pending='Ready for user viewing; technical and actual encoded visual checks passed. No further render/QA work remains; no sync/cleanup requested.')
    recipe['video']=dict(old['video'],roman_colour=dict(rgb=[28,26,26],opacity=.72,force='dark',all20RomanElementsPinned=True),urdu_contrast='White shaped Urdu over dark Roman',closing_placement='Closing block shifted0.205frame height onto brighter wet sand for requested dark Roman contrast; loop hook positions retained.')
    recipe['revision']=dict(user_feedback='the issue is why you are taking the roman in white color earlier we have took in dark color so it will be visilbe on the screen',cause='Automatic background luminance sampled darker clouds and picked light grey. Earlier dark look should have been pinned and evaluated in encoded phone preview.',before_final=old['final'],before_final_sha256=old['sha256'],before_visual_status='USER_REJECTED_LIGHT_ROMAN_CONTRAST',archive=str(P/'revisions/dark_roman_20261208/before'),layout_sha256=file_hash(P/'lyrics_layout.json'),same_source_ids_bytes_trims_speeds=True,same_full_audio=True,same_look_type_size_timing=True)
    write_json(P/'recipe_memory.json',recipe)
    revision=read_json(P/'revisions/dark_roman_20261208/revision.json');revision.update(status='FINAL_LOCAL_QA_PASSED',final=str(target),sha256=recipe['sha256'],qa_report=str(report_path));write_json(P/'revisions/dark_roman_20261208/revision.json',revision)
    old_report_path=OUT/'qa_master/report.json';retained_report=P/'revisions/dark_roman_20261208/before/qa_master_report.json'
    if not retained_report.exists():shutil.copy2(old_report_path,retained_report)
    original_report=read_json(old_report_path);original_report['subsequent_user_feedback']='USER_REJECTED_ROMAN_CONTRAST; technical pass is not visual acceptance. Superseded by TuMeraNaamLe_DarkRoman_FINAL.mp4.';write_json(old_report_path,original_report)
    for name in ['portrait_shortlist.json','hook_comparison.json']:
        d=read_json(P/name)
        if name.startswith('portrait'):d['source_and_render_state']='Corrected dark Roman final QA PASSED: '+str(target)
        else:d['remaining_work']='Corrected dark Roman local final ready for user viewing. No render or QA work remains.'
        write_json(P/name,d)
    text=(P/'pitch.txt').read_text(encoding='utf-8').replace('output/NewSong_NameSoftly/TuMeraNaamLe_FINAL.mp4','output/NewSong_NameSoftly/TuMeraNaamLe_DarkRoman_FINAL.mp4')
    (P/'pitch.txt').write_text(text+'\n2026-12-08 correction: dark RomanRGB28/26/26at0.72locked, white Urdu, closing block moved down0.205height to bright wet sand. V1light Roman rejected; same3sources/full audio, actual encoded contrast QA passed.\n',encoding='utf-8')
    note='\n- 2026-12-08 - TU MERA NAAM LE DARK ROMAN CORRECTION COMPLETED LOCALLY: user rejected faint light Roman and asked for earlier dark colour. All20Roman elements pinned to existing darkRGB28/26/26at0.72; white Urdu avoids black-on-black overlap. Closing block0.205frame height lower onto bright wet sand. Same3approved source IDs/bytes/trims/speed, full15.024717s audio,451frames1080x1920/30, cuts6.12/11.98, moody_cinema and typography sizes/timing. Corrected actual phone/encoded motion/cut/loop contrast review PASSED alongside full decode/audio/BT709/hook QA. Final '+str(target)+' SHA256 '+recipe['sha256']+'. Source/output721187audio samples,zero delay. V1and before-state retained; its earlier numeric pass does not imply visual acceptance. No Desktop/Drive package or sync/cleanup. Lesson: pin user-selected dark Roman and inspect across shot luminance; automatic local cloud sampling is insufficient.\n'
    for name in ['IMPLEMENTATION_STATUS.md','PROJECT_HISTORY.md']:
        f=ROOT/'docs'/name;f.write_text(f.read_text(encoding='utf-8')+note,encoding='utf-8')
    print('Corrected final:',target);print('SHA256',recipe['sha256']);print('Bytes',recipe['bytes'])

if __name__=='__main__':main()
