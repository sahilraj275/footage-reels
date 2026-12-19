"""Check staged project metadata without printing credential values."""
from pathlib import Path
import re,subprocess
def git(*args):return subprocess.run(['git',*args],check=True,capture_output=True).stdout
paths=git('diff','--cached','--name-only','-z').decode().split('\0');paths=[x for x in paths if x]
values=[]
env=Path('.env')
if env.exists():
 for line in env.read_text(encoding='utf-8-sig').splitlines():
  if '=' not in line or line.lstrip().startswith('#'):continue
  name,value=line.split('=',1);value=value.strip().strip('\"').strip("'")
  if re.search(r'key|token|secret|password',name,re.I) and len(value)>=16 and not value.startswith(('YOUR_','your_')):values.append(value.encode())
total=0
for name in paths:
 assert Path(name).suffix.lower() not in {'.mp4','.mp3','.mov','.mkv','.wav','.aac','.jpg','.png','.webp'},'Media unexpectedly staged'
 assert Path(name).name!='.env','Environment file unexpectedly staged'
 data=git('show',':'+name);total+=len(data)
 assert len(data)<5_000_000,'Unexpected heavy staged file: '+name
 assert not any(value in data for value in values),'Sensitive environment value in staged file: '+name
 assert not re.search(rb'https?://[^\s"<>]+[?&](?:token|access_token|signature|X-Amz-Signature)=',data,re.I),'Signed URL unexpectedly staged: '+name
print(f'Staged scan PASS: {len(paths)}metadata/font files, {total}bytes; no heavy media, environment file or matched credentials.')
