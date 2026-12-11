from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[2];P=Path(__file__).parent
for script in [ROOT/'engine/build_library.py',P/'verify_library.py']:
    subprocess.run([sys.executable,str(script)],cwd=ROOT,check=True)
print('CURRENT_SOURCES_ARCHIVED_AND_SHA256_VERIFIED',flush=True)
