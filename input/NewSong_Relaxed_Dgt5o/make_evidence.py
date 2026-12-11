import json,sys,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent;sys.path.insert(0,str(ROOT/'engine'))
from footage.workflow import FootageWorkflow
from footage.shared_project import cli_configurations
profile,config=cli_configurations(P);flow=FootageWorkflow(P,P/'shot_plan.json',profile,config);state=flow.load()
for i,shot in enumerate(flow.plan['shots']):
    progress=state['shots'][shot['id']]
    # Resume the exact user-supplied shortlisted files. Earlier actual provider
    # searches remain in search/provider_search.json; do not invent new attempts.
    progress['provider_index']=len(flow.provider_order)
    progress['manual_intake_reason']='User downloaded exact shortlisted files and requested final. Prior Pixabay/Coverr search audit retained in search/provider_search.json; library screening in shotlist.json.'
    progress['approved_library_checked']=True
    row=flow.sync_manual(progress,shot,i);assert row
    flow.materialize(state,shot,row,i);flow.save(state)
    print(shot['id'],row['status'],row.get('evidence_path'),flush=True)
subprocess.run([sys.executable,str(ROOT/'engine/render_kya_yeh_mumkin.py'),'--stills','0,0.5,1.9,3,3.8,3.85,5.8,7.466667,7.5,9,11.4,11.433333,13,15.033333,15.1,17,18.833333,21,22.6,22.666667,25,26.433333,28.4,29.333333,29.633333'],cwd=ROOT,check=True)
print('SOURCE_EVIDENCE_AND_COMPOSED_STILLS_READY',flush=True)
