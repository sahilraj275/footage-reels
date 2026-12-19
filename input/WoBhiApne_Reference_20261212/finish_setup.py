from pathlib import Path
import sys
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path[:0]=[str(ROOT/'engine'),str(P)]
from footage.config import read_json,write_json,file_hash
import layout_adapter
for shot in ['S01','S02']:layout_adapter.annotate_evidence(P/'footage/reviews'/shot)
base=read_json(P/'validation_baseline.json');base['files'][str((P/'layout_adapter.py').relative_to(ROOT))]=file_hash(P/'layout_adapter.py');write_json(P/'validation_baseline.json',base)
contract=read_json(P/'footage/render.json');contract['layout_adapter']['sha256']=file_hash(P/'layout_adapter.py');write_json(P/'footage/render.json',contract)
print('Exact-square evidence labels and adapter baseline updated.')
