import shutil
import urllib.parse
import urllib.request
from pathlib import Path

from ..config import file_hash
from ..visual import probe
from .base import ProviderError


def allowed_media(provider, url):
    parsed=urllib.parse.urlsplit(url); host=(parsed.hostname or '').lower()
    domain={'pixabay':'pixabay.com','coverr':'coverr.co'}.get(provider)
    return bool(domain and parsed.scheme=='https' and not parsed.username and
                (host==domain or host.endswith('.'+domain)))


def download(provider, candidate, target, config, opener=None):
    target=Path(target);target.parent.mkdir(parents=True,exist_ok=True)
    if not target.exists():
        url=candidate.get('download_url','')
        if not allowed_media(provider,url): raise ProviderError(provider,'untrusted_or_missing_download_url')
        temporary=target.with_suffix('.mp4.part')
        try:
            request=urllib.request.Request(url,headers={'User-Agent':'footage-reels/1.0'})
            with (opener or urllib.request.urlopen)(request,timeout=config['download_timeout_seconds']) as response, temporary.open('wb') as output:
                if not allowed_media(provider,response.geturl()): raise ProviderError(provider,'untrusted_media_redirect')
                size=0
                while True:
                    block=response.read(1024*1024)
                    if not block: break
                    size+=len(block)
                    if size>config['max_download_bytes']: raise ProviderError(provider,'download_size_limit')
                    output.write(block)
            probe(temporary)
            temporary.replace(target)
        except ProviderError: raise
        except Exception: raise ProviderError(provider,'download_or_decode_failed') from None
    try: info=probe(target)
    except Exception: raise ProviderError(provider,'download_or_decode_failed') from None
    return dict(candidate, path=str(target.resolve()), width=info['width'],height=info['height'],duration=info['duration'],
                orientation='vertical' if info['height']>info['width'] else 'horizontal',
                md5=file_hash(target,'md5'),sha256=file_hash(target))
