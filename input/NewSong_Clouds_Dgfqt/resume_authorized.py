from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT/'engine'))
from footage.config import load_profile
from footage.workflow import FootageWorkflow
import authorized_review

if __name__=='__main__':
    authorized_review.install()
    flow=FootageWorkflow(P,P/'shot_plan.json',load_profile(),evaluator=authorized_review.evaluate)
    state,summary=flow.run()
    print('Source statuses:',[(k,v['status']) for k,v in state['shots'].items()])
    print('Render:',state['render'])
