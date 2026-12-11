"""Shared SQLite cache and quota reservation across Codex/Claude processes."""
import json
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from contextlib import contextmanager

from ..config import ROOT, fingerprint
from .base import ProviderError
from ..locking import file_lock


class HTTPClient:
    def __init__(self, config, database=None, opener=None, now=None, sleep=None):
        self.config = config
        self.database = Path(database or ROOT/'.cache/footage/providers.sqlite3')
        self.database.parent.mkdir(parents=True, exist_ok=True)
        self.opener, self.now, self.sleep = opener or urllib.request.urlopen, now or time.time, sleep or time.sleep
        with self.connection() as db:
            db.executescript('''CREATE TABLE IF NOT EXISTS cache (provider TEXT, key TEXT, expires REAL, payload TEXT, PRIMARY KEY(provider,key));
                CREATE TABLE IF NOT EXISTS requests (provider TEXT, at REAL);
                CREATE INDEX IF NOT EXISTS request_window ON requests(provider,at);
                CREATE TABLE IF NOT EXISTS cooldown (provider TEXT PRIMARY KEY, until_time REAL);''')

    @contextmanager
    def connection(self):
        db=sqlite3.connect(self.database, timeout=15)
        try:
            with db:yield db
        finally:db.close()

    def reserve(self, provider):
        limit = self.config['limits'][provider]; now = self.now()
        with self.connection() as db:
            db.execute('BEGIN IMMEDIATE')
            cooldown = db.execute('SELECT until_time FROM cooldown WHERE provider=?',(provider,)).fetchone()
            if cooldown and cooldown[0] > now:
                raise ProviderError(provider,'rate_limited',429,cooldown[0])
            db.execute('DELETE FROM requests WHERE at < ?', (now-86400,))
            rows = db.execute('SELECT at FROM requests WHERE provider=? AND at>? ORDER BY at',
                              (provider,now-limit['window_seconds'])).fetchall()
            if len(rows) >= limit['requests']:
                raise ProviderError(provider,'local_quota_exhausted',429,rows[0][0]+limit['window_seconds'])
            db.execute('INSERT INTO requests VALUES (?,?)',(provider,now))

    def cooldown(self, provider, delay):
        until = self.now()+max(1.,delay)
        with self.connection() as db:
            db.execute('INSERT INTO cooldown VALUES (?,?) ON CONFLICT(provider) DO UPDATE SET until_time=MAX(until_time,excluded.until_time)',(provider,until))
        return until

    def retry_delay(self, headers, provider):
        headers=headers or {}
        value = headers.get('Retry-After') or headers.get('X-RateLimit-Reset')
        if value:
            try:
                seconds = float(value)
                return max(1., seconds-self.now() if seconds>1_000_000_000 else seconds)
            except (ValueError, TypeError):
                try: return max(1.,parsedate_to_datetime(value).timestamp()-self.now())
                except (ValueError,TypeError): pass
        return self.config['limits'][provider]['window_seconds']

    def get_json(self, provider, url, parameters=None, headers=None, ttl=None, midnight=False):
        cache_key=fingerprint(dict(url=url,parameters={k:v for k,v in (parameters or {}).items() if k not in ('key','api_key')}))
        with self.cache_lock(provider,cache_key):
            return self._get_json(provider,url,parameters,headers,ttl,midnight)

    @contextmanager
    def cache_lock(self,provider,key):
        manager=file_lock(self.database.parent/'request_locks'/(provider+'_'+key+'.lock'))
        try:manager.__enter__()
        except ValueError:raise ProviderError(provider,'cache_request_in_progress') from None
        try:yield
        finally:manager.__exit__(None,None,None)

    def _get_json(self, provider, url, parameters=None, headers=None, ttl=None, midnight=False):
        parameters, headers = dict(parameters or {}), dict(headers or {})
        cache_key=fingerprint(dict(url=url,parameters={k:v for k,v in parameters.items() if k not in ('key','api_key')}))
        with self.connection() as db:
            row=db.execute('SELECT expires,payload FROM cache WHERE provider=? AND key=?',(provider,cache_key)).fetchone()
        if row and row[0]>self.now(): return json.loads(row[1])
        target=url+('?' + urllib.parse.urlencode(parameters) if parameters else '')
        request=urllib.request.Request(target,headers={'User-Agent':'footage-reels/REAL_WORLD_CINEMATIC',**headers})
        for attempt in range(self.config['max_retries']+1):
            self.reserve(provider)
            try:
                with self.opener(request,timeout=self.config['request_timeout_seconds']) as response:
                    payload=json.load(response); response_headers=response.headers
                break
            except urllib.error.HTTPError as error:
                if error.code == 429:
                    until=self.cooldown(provider,self.retry_delay(error.headers,provider))
                    raise ProviderError(provider,'rate_limited',429,until) from None
                if error.code in (401,403):
                    raise ProviderError(provider,'authentication_or_access_denied',error.code) from None
                if error.code < 500 or attempt==self.config['max_retries']:
                    raise ProviderError(provider,'http_error',error.code) from None
            except (urllib.error.URLError,TimeoutError,OSError):
                if attempt==self.config['max_retries']:
                    raise ProviderError(provider,'network_error') from None
            except (ValueError,TypeError):
                raise ProviderError(provider,'invalid_json_response') from None
            wait=min(self.config['retry_backoff_seconds']*2**attempt,self.config['max_retry_wait_seconds'])
            self.sleep(wait)
        remaining=response_headers.get('X-RateLimit-Remaining')
        if remaining == '0': self.cooldown(provider,self.retry_delay(response_headers,provider))
        expires=self.now()+(ttl or self.config[provider+'_cache_seconds'])
        if midnight:
            utc=datetime.fromtimestamp(self.now(),timezone.utc)
            expires=min(expires,datetime.combine(utc.date()+timedelta(days=1),datetime.min.time(),timezone.utc).timestamp())
        with self.connection() as db:
            db.execute('INSERT OR REPLACE INTO cache VALUES (?,?,?,?)',(provider,cache_key,expires,json.dumps(payload)))
        return payload
