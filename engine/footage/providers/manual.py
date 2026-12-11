"""Local user downloads and metadata only. Never requests Pexels over the network."""
import csv
import re
from pathlib import Path
from urllib.parse import urlsplit

from ..config import file_hash
from ..visual import probe
from .base import common_candidate
from ..shared_project import project_configuration,manual_filename


class ManualFootageProvider:
    name='manual'
    def __init__(self,directory,policy=None):
        self.policy=policy or project_configuration()
        self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=True)
        self.manifest=self.directory/self.policy['manual_fallback']['manifest']

    def ensure_manifest(self,shots):
        existing={row['shot_id']:row for row in self.rows()}
        fields=['shot_id','filename','source_url','creator']
        if self.manifest.exists():return
        with self.manifest.open('w',encoding='utf-8-sig',newline='') as handle:
            writer=csv.DictWriter(handle,fieldnames=fields);writer.writeheader()
            for i,shot in enumerate(shots):writer.writerow(dict(shot_id=shot['id'],filename=manual_filename(i+1,self.policy),source_url='',creator=''))

    def rows(self):
        if not self.manifest.exists():return []
        with self.manifest.open(encoding='utf-8-sig',newline='') as handle:return list(csv.DictReader(handle))

    def find(self,shot,index):
        filename=manual_filename(index+1,self.policy);path=self.directory/filename
        if not path.exists():return None
        row=next((r for r in self.rows() if r.get('shot_id')==shot['id']),{})
        url=row.get('source_url','').strip();creator=row.get('creator','').strip()
        parsed=urlsplit(url)
        valid=parsed.scheme=='https' and parsed.hostname in ('www.pexels.com','pexels.com') and bool(re.fullmatch(r'/video/[^/]+/?',parsed.path))
        identity=file_hash(path,'md5')
        candidate=common_candidate(self.name,identity,path=str(path.resolve()),md5=identity,sha256=file_hash(path),
            title=shot['scene'],description=shot['scene'],tags='',source_url=url,author=creator,creator=dict(name=creator),
            source_provider='pexels',licence='Pexels License',license_info=dict(name='Pexels License',url='https://www.pexels.com/license/'),
            attribution_requirements=dict(text='Creator information supplied in sources.csv',creator=creator),
            provenance_complete=valid,rejection_reason=None if valid else 'original_pexels_video_url_required_in_sources.csv')
        try:
            info=probe(path);candidate.update(info,orientation='vertical' if info['height']>info['width'] else 'horizontal')
        except Exception:candidate['rejection_reason']='manual_video_cannot_be_decoded'
        return candidate
