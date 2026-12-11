from datetime import datetime,timezone,timedelta

from ..metadata import ai_generated_flag,truth
from .base import api_key,common_candidate,safe_id,ProviderError
from .media import download


class CoverrProvider:
    name='coverr'
    def __init__(self,client,config): self.client,self.config=client,config

    def normalize(self,hit):
        urls=hit.get('urls') or {};creator=hit.get('creator') or hit.get('author') or hit.get('user') or {}
        if isinstance(creator,str):creator=dict(name=creator)
        if hit.get('contributor_id') and 'id' not in creator:creator=dict(creator,id=hit['contributor_id'])
        tags=hit.get('tags') or []
        tags=', '.join(map(str,tags)) if isinstance(tags,list) else str(tags)
        identity=safe_id(hit['id']);public_url=hit.get('page_url') or hit.get('pageURL')
        if not public_url and hit.get('slug'):public_url='https://coverr.co/videos/'+hit['slug']
        utc=datetime.fromtimestamp(self.client.now(),timezone.utc)
        expires=datetime.combine(utc.date()+timedelta(days=1),datetime.min.time(),timezone.utc).timestamp()
        return common_candidate(self.name,identity,title=hit.get('title',''),description=hit.get('description',''),tags=tags,
            preview_url=urls.get('mp4_preview',''),download_url=urls.get('mp4_download',''),
            source_url=public_url or 'https://api.coverr.co/videos/'+identity,
            source_api_url='https://api.coverr.co/videos/'+identity,
            duration=float(hit.get('duration') or 0),width=int(hit.get('max_width') or hit.get('width') or 0),
            height=int(hit.get('max_height') or hit.get('height') or 0),author=creator.get('name') or creator.get('username',''),
            creator=creator,licence='Coverr License',license_info=dict(name='Coverr License',url='https://coverr.co/license',
                free_stock_only=True,raw_redistribution=False),
            attribution_requirements=dict(required_on_results=True,linked_logo=True,url='https://coverr.co',
                logo='https://storage.googleapis.com/coverr-public/logos/logo-white.svg',text='Footage from Coverr'),
            ai_flag=ai_generated_flag(hit),premium_flag=truth(hit.get('is_premium',hit.get('premium'))),
            watermarked=truth(hit.get('watermarked')),media_urls_expires_at=expires,
            download_tracking='mp4_download URL registers download; no extra stats ping required')

    def search(self,query,attempt=0):
        filters='is_premium:false,-is_ai_generated:true'
        # First attempts prefer portrait; the last also permits native 4K landscape.
        if self.config['prefer_vertical'] and attempt<self.config['search_attempts']['coverr']-1:
            filters+=',is_vertical:true'
        data=self.client.get_json(self.name,'https://api.coverr.co/videos',
            dict(query=query,page=0,page_size=self.config['results_per_search'],filter=filters,urls='true'),
            headers={'x-api-key':api_key('COVERR_API_KEY')},midnight=True)
        if not isinstance(data,dict) or not isinstance(data.get('hits'),list):raise ProviderError(self.name,'invalid_response_schema')
        results=[]
        for index,hit in enumerate(data['hits']):
            if not isinstance(hit,dict):
                results.append(common_candidate(self.name,f'malformed_{index}',rejection_reason='malformed_provider_metadata'));continue
            try: results.append(self.normalize(hit))
            except (ValueError,KeyError,TypeError):
                results.append(common_candidate(self.name,f'malformed_{index}',rejection_reason='malformed_provider_metadata'))
        return results

    def download(self,candidate,target):
        from pathlib import Path
        if Path(target).exists():return download(self.name,candidate,target,self.config)
        if self.client.now()>=candidate.get('media_urls_expires_at',0):
            data=self.client.get_json(self.name,'https://api.coverr.co/videos/'+safe_id(candidate['footage_id']),
                headers={'x-api-key':api_key('COVERR_API_KEY')},midnight=True)
            candidate=self.normalize(data)
        if candidate.get('ai_flag') is True or candidate.get('premium_flag') is True:
            raise ProviderError(self.name,'refreshed_media_is_ai_or_premium')
        return download(self.name,candidate,target,self.config)
