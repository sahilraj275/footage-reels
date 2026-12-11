"""Additional approved index; existing library/catalog.csv and videos stay intact."""
import os
import re
import shutil
from pathlib import Path

from .config import ROOT,file_hash,read_json,write_json
from .locking import file_lock
from .providers.base import public_record


def category(shot):
    text=(shot['scene']+' '+shot['perspective']).lower()
    for name,pattern in [('moon_sky',r'moon|sky|cloud|star'),('sunsets',r'sunset|sunrise'),
        ('rain_windows',r'rain|window|puddle'),('night_drives',r'drive|windshield|car'),
        ('quiet_streets',r'street|road|lane'),('rooftops',r'roof|balcony'),('trains_travel',r'train|bus|travel'),
        ('warm_lights',r'lamp|light|candle'),('ocean_nature',r'ocean|sea|beach|tree|mountain')]:
        if re.search(pattern,text):return name
    return 'everyday_moments'


class ApprovedFootageLibrary:
    def __init__(self,directory=None):self.directory=Path(directory or ROOT/'library/approved');self.index=self.directory/'index.json'

    def entries(self):return read_json(self.index).get('entries',{}) if self.index.exists() else {}

    def add(self,evaluation,shot,project):
        if evaluation.get('status')!='eligible_for_selection':raise ValueError('Only evaluated approved footage enters the approved index')
        candidate=evaluation['candidate'];source=Path(candidate['path']);digest=file_hash(source)
        if digest!=evaluation['evidence']['clip_sha256']:raise ValueError('Approved source changed')
        with file_lock(self.directory/'index.lock'):
            entries=self.entries();existing=next((entry for entry in entries.values() if entry['sha256']==digest),None)
            if existing:
                entry=existing
            else:
                filename=re.sub(r'[^a-zA-Z0-9_-]+','_',candidate['source_id'])+'_'+digest[:10]+'.mp4'
                destination=self.directory/category(shot)/filename;destination.parent.mkdir(parents=True,exist_ok=True)
                if not destination.exists():
                    try:
                        if candidate['provider']=='manual':shutil.copy2(source,destination)
                        else:os.link(source,destination)
                    except OSError:shutil.copy2(source,destination)
                if file_hash(destination)!=digest:raise ValueError('Approved library copy verification failed')
                entry=dict(candidate=public_record({k:v for k,v in candidate.items() if k not in ('download_url','preview_url')}),
                    path=str(destination.resolve()),sha256=digest,md5=file_hash(destination,'md5'),category=category(shot),
                    mood=shot['emotional_intent'],tags=candidate.get('tags',''),quality_score=evaluation['score'],
                    visual_verification_status='verified_for_recorded_shot',approved_in=[],usage_history=[])
                entries[digest]=entry
            record=dict(project=project,shot_id=shot['id'],shot_fingerprint=shot['fingerprint'],score=evaluation['score'])
            if record not in entry['approved_in']:entry['approved_in'].append(record)
            write_json(self.index,dict(schema_version=1,entries=entries))
        return entry

    def record_use(self,project,publication_id,selected_hashes=None):
        with file_lock(self.directory/'index.lock'):
            entries=self.entries()
            for entry in entries.values():
                if (selected_hashes is None or entry['sha256'] in selected_hashes) and any(use['project']==project for use in entry['approved_in']):
                    use=dict(project=project,publication_id=publication_id)
                    if use not in entry['usage_history']:entry['usage_history'].append(use)
            write_json(self.index,dict(schema_version=1,entries=entries))

    def candidates(self):
        results=[]
        for entry in self.entries().values():
            if not Path(entry['path']).exists():continue
            item=dict(entry['candidate'],path=entry['path'],md5=entry['md5'],sha256=entry['sha256'],
                source_provider=entry['candidate'].get('source_provider') or entry['candidate']['provider'],provider='library',
                approved_library=True,quality_score=None,prior_quality_score=entry['quality_score'],
                visual_verification_status='unverified_for_current_shot',acceptance_reason=None,
                published_use_count=len(entry['usage_history']),
                prior_reels=[u['project'] for u in entry['usage_history']])
            results.append(item)
        return results
