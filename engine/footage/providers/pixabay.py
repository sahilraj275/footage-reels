from ..metadata import normalize_pixabay
from .base import api_key, common_candidate, ProviderError
from .media import download


class PixabayProvider:
    name='pixabay'
    def __init__(self, client, config): self.client,self.config=client,config

    def search(self, query, attempt=0):
        data=self.client.get_json(self.name,'https://pixabay.com/api/videos/',dict(key=api_key('PIXABAY_KEY','PIXABAY_API_KEY'),
            q=query,per_page=self.config['results_per_search'],safesearch='true',order='popular',video_type='film'))
        if not isinstance(data,dict) or not isinstance(data.get('hits'),list): raise ProviderError(self.name,'invalid_response_schema')
        results=[]
        for index,hit in enumerate(data['hits']):
            if not isinstance(hit,dict):
                results.append(common_candidate(self.name,f'malformed_{index}',rejection_reason='malformed_provider_metadata'));continue
            try:
                normalized=normalize_pixabay(hit)
                preview=next((hit.get('videos',{}).get(k,{}).get('url') for k in ('tiny','small','medium') if hit.get('videos',{}).get(k,{}).get('url')),'')
                item=common_candidate(self.name,hit['id'],**{k:v for k,v in normalized.items() if k not in ('provider','candidate_id','source_id')},
                    title=hit.get('title') or f"Pixabay video {hit['id']}",preview_url=preview,
                    creator=dict(name=hit.get('user',''),id=hit.get('user_id')),
                    license_info=dict(name='Pixabay Content License',url='https://pixabay.com/service/license-summary/'),
                    attribution_requirements=dict(required_on_results=True,text='Footage from Pixabay',url='https://pixabay.com'))
                results.append(item)
            except (KeyError,TypeError,ValueError):
                results.append(common_candidate(self.name,f'malformed_{index}',rejection_reason='malformed_provider_metadata'))
        return results

    def download(self, candidate, target): return download(self.name,candidate,target,self.config)
