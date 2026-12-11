"""Generate exact-interval evidence for only the six user-selected bytes."""
from pathlib import Path
import sys,csv,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import load_profile,read_json,file_hash
from footage.workflow import FootageWorkflow

def main():
    flow=FootageWorkflow(P,P/'shot_plan.json',load_profile());sources=read_json(P/'selected_sources.json')['sources']
    for i in [3,5]:
        s=sources[i];cid='pexels:6316944' if i==3 else 'pixabay:371211'
        c=next(c for c in flow.legacy+flow.library.candidates() if c['candidate_id']==cid);c=dict(c,path=s['download'])
        flow.add_library_candidate(s['shot_id'],c,dict(in_point=.15,speed=1.,crop=[0.,0.,1.,1.]));print(s['shot_id'],'library evidence ready',flush=True)
    for i,s in enumerate(sources):
        if s['source_preference']=='library':continue
        dest=flow.manual.directory/f'shot_{i+1:02}.mp4'
        if not dest.exists():shutil.copy2(s['download'],dest)
        assert file_hash(dest)==s['sha256']
    with flow.manual.manifest.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['shot_id','filename','source_url','creator']);writer.writeheader()
        for i,s in enumerate(sources):writer.writerow(dict(shot_id=s['shot_id'],filename=f'shot_{i+1:02}.mp4',source_url=s['source_url'],creator=''))
    state=flow.load()
    for i,(s,shot) in enumerate(zip(sources,flow.plan['shots'])):
        if s['source_preference']=='library':continue
        progress=state['shots'][shot['id']];progress['provider_index']=len(flow.provider_order)
        progress['prior_search_evidence']=['pixabay_search.json','coverr_search.json','phone_pixabay_search.json','phone_coverr_search.json']
        row=flow.sync_manual(progress,shot,i);row['source_options']=dict(in_point=.15,speed=1.,crop=[0.,0.,1.,1.]);flow.materialize(state,shot,row,i);flow.save(state);print(shot['id'],'manual evidence ready',flush=True)

if __name__=='__main__':main()
