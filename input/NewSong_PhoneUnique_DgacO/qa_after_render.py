"""Wait in background, then run full encoded QA. Visual approval stays manual."""
from pathlib import Path
import json,subprocess,sys,time,psutil
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
state=json.loads((P/'footage/progress.json').read_text(encoding='utf-8'))
pid=state['render']['pid'];video=Path(state['render']['output'])
while psutil.pid_exists(pid):
    try:
        proc=psutil.Process(pid)
        if proc.status()==psutil.STATUS_ZOMBIE or not any('render_ishqbhitu.py' in s for s in proc.cmdline()):break
    except (psutil.NoSuchProcess,psutil.AccessDenied):break
    time.sleep(5)
subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(video)],check=True)
subprocess.run([sys.executable,str(ROOT/'engine/fix_ishqbhitu_colour_tags.py')],cwd=ROOT,check=True)
subprocess.run([sys.executable,str(ROOT/'engine/qa_ishqbhitu.py'),str(video)],cwd=ROOT,check=True)
print('Encoded QA finished; actual encoded visual/motion inspection remains required before delivery.',flush=True)
