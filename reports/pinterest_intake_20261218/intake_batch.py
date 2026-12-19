import json,sys
sys.path.insert(0,'engine'); sys.path.insert(0,sys.argv[1])
from meta import M
import pinterest_library as pl
rows=json.load(open(sys.argv[1]+'/new.json'))
low={'540x960','576x1024'}
for r in rows:
    t,tags,c=M[r['n']]
    c=list(c)
    if f"{r['w']}x{r['h']}" in low: c.append(f"Native {r['w']}x{r['h']}; below usual resolution, upscaling needs approval")
    pl.archive_download(r['file'],t,[x.strip() for x in tags.split(',')],c)
    print(r['n'],'ok',t)
