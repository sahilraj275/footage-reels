"""Background watcher: after the bound render exits, run lossless tags and technical QA."""
from pathlib import Path
import json,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).resolve().parent
out=ROOT/'output'/P.name;log=P/'footage/reports/render.log'
start=time.monotonic();previous=''
while time.monotonic()-start<3600:
 text=log.read_text(encoding='utf-8',errors='replace') if log.exists() else ''
 tail=text.splitlines()[-1] if text else 'Renderer starting'
 if tail!=previous:print(tail,flush=True);previous=tail
 if 'frames 695' in tail:break
 if 'Traceback (most recent call last)' in text:raise RuntimeError('Renderer failed; inspect render.log')
 time.sleep(15)
else:raise RuntimeError('Render exceeded watcher window; retain files and inspect process')
for args in ([sys.executable,str(ROOT/'engine/fix_saiyaara_colour_tags.py')],[sys.executable,str(ROOT/'engine/qa_saiyaara_memories.py'),str(out/(P.name+'_render.mp4'))]):
 subprocess.run(args,cwd=ROOT,check=True)
print('Master technical QA complete; actual encoded visual review still required.',flush=True)
