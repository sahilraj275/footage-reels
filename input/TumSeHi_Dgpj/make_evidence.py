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
subprocess.run([sys.executable,str(ROOT/'engine/render_tum_se_hi.py'),'--stills','0,1.0,1.9,3.0,3.9,3.933333,4.3,5.5,6.9,7.266667,7.3,8.8,10.6,11.4,17.766667,17.8,21,28,35.466667,35.766667'],cwd=ROOT,check=True)
print('SOURCE_EVIDENCE_AND_COMPOSED_STILLS_READY',flush=True)
