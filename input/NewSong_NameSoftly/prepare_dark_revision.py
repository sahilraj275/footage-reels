"""User-requested Roman-colour correction; preserve all approved footage/state."""
from pathlib import Path
import sys,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OUT=ROOT/'output/NewSong_NameSoftly'
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import read_json,write_json,file_hash

def main():
    archive=P/'revisions/dark_roman_20261208/before';archive.mkdir(parents=True,exist_ok=True)
    for name in ['lyrics_layout.json','approved_assets.json','recipe_memory.json','footage/render.json','footage/progress.json','footage/render_inputs.json','footage/sequence_review.json']:
        dest=archive/name;dest.parent.mkdir(exist_ok=True,parents=True)
        if not dest.exists():shutil.copy2(P/name,dest)
    for file in [ROOT/'engine/render_namesoftly.py',*(OUT.glob('still_*.jpg')),*(OUT.glob('lyric_phone_sheet_*.jpg')),OUT/'metadata_correction.json']:
        if file.exists() and not (archive/file.name).exists():shutil.copy2(file,archive/file.name)
    old=read_json(archive/'lyrics_layout.json');groups=read_json(P/'lyrics_layout.json')
    count=0
    for _,_,elements in groups:
        for element in elements:
            if element['kind']=='en':element['force']='dark';count+=1
    # Only the existing Roman colour override may differ in this revision.
    stripped=[(s,e,[{k:v for k,v in x.items() if k!='force'} if x['kind']=='en' else x for x in els]) for s,e,els in groups]
    old_stripped=[(s,e,[{k:v for k,v in x.items() if k!='force'} if x['kind']=='en' else x for x in els]) for s,e,els in old]
    assert stripped==old_stripped
    write_json(P/'lyrics_layout.json',groups)
    approved=read_json(P/'approved_assets.json');approved['files']['lyrics_layout.json']=file_hash(P/'lyrics_layout.json')
    approved['roman_colour_revision']=dict(date='2026-12-08',user_feedback='the issue is why you are taking the roman in white color earlier we have took in dark color so it will be visilbe on the screen',instruction='Force existing dark Roman setting for every English/Roman element. Actual visual contrast review is required; do not trust the automatic cloud-patch threshold.',roman_rgb=[28,26,26],opacity=.72,elements=count)
    write_json(P/'approved_assets.json',approved)
    write_json(P/'revisions/dark_roman_20261208/revision.json',dict(status='PREVIEW_QA_PENDING',scope='Roman dark-colour override only',original_final=str(OUT/'TuMeraNaamLe_FINAL.mp4'),original_final_sha256=file_hash(OUT/'TuMeraNaamLe_FINAL.mp4'),new_layout_sha256=file_hash(P/'lyrics_layout.json'),approved_sources_retained=True,full_audio_retained=True,new_source_search=False,delivery_or_sync_requested=False,root_cause='Automatic luminance test sampled darker clouds; some Roman ghosts used the warm light-grey setting and became faint over the coast. User requests earlier dark appearance.'))
    print(count,'Roman elements locked to existing dark grey; positions, onsets, sources and audio retained.')

if __name__=='__main__':main()
