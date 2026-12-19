from pathlib import Path
import subprocess,sys
p=Path(__file__).resolve().parent
for name in ["phone_sheets.py","verify_word_timing.py","check_opening.py"]:
 subprocess.run([sys.executable,str(p/name)],check=True)
