"""Materialize only the previously selected sources, without a new search."""
from pathlib import Path
import sys,csv,shutil
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sys.path.insert(0,str(ROOT/'engine'))
from footage.config import load_profile,read_json,write_json,file_hash
from footage.workflow import FootageWorkflow

def main():
    flow=FootageWorkflow(P,P/'shot_plan.json',load_profile())
    for sid,cid in [('S01','pixabay:216199'),('S03','pixabay:227567')]:
        candidate=next(c for c in flow.legacy+flow.library.candidates() if c['candidate_id']==cid)
        flow.add_library_candidate(sid,candidate,dict(in_point=.15,speed=1.,crop=[0.,0.,1.,1.]))
        print(sid,'exact source evidence ready',flush=True)
    manual=flow.manual.directory;manual.mkdir(exist_ok=True,parents=True)
    target=manual/'shot_02.mp4'
    if not target.exists():shutil.copy2(P/'downloads/first_beach.mp4',target)
    assert file_hash(target)==file_hash(P/'downloads/first_beach.mp4')
    with flow.manual.manifest.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['shot_id','filename','source_url','creator']);w.writeheader()
        for i,s in enumerate(flow.plan['shots']):w.writerow(dict(shot_id=s['id'],filename=f'shot_{i+1:02}.mp4',source_url='https://www.pexels.com/video/serene-sunset-beach-with-waves-and-footprints-35625491/' if i==1 else '',creator=''))
    state=flow.load();shot=flow.plan['shots'][1];progress=state['shots']['S02']
    progress['provider_index']=len(flow.provider_order)
    progress['prior_search_evidence']=dict(note='Resume existing manual Pexels selection; prior portrait Pixabay and Coverr searches retained without repeat requests.',files=['portrait_search.json','portrait_coverr_search.json','portrait_coverr_waves.json'])
    row=flow.sync_manual(progress,shot,1)
    row['source_options']=dict(in_point=.15,speed=1.,crop=[0.,0.,1.,1.])
    flow.materialize(state,shot,row,1);flow.save(state)
    print('S02 exact source evidence ready',flush=True)

if __name__=='__main__':main()
