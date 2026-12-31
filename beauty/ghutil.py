import requests, time, json, hashlib, os

import os as _os
TOK = _os.environ.get('GH_TOKEN', '')
H = {'Accept': 'application/vnd.github+json'}
RAW_H = {}
if TOK:
    H['Authorization'] = 'token ' + TOK
    RAW_H['Authorization'] = 'token ' + TOK

def req(method, url, retries=5, timeout=60, **kw):
    last = None
    for i in range(retries):
        try:
            r = requests.request(method, url, timeout=timeout, **kw)
            if r.status_code in (200, 201, 206, 302, 404, 422) or (200 <= r.status_code < 300):
                return r
            last = f'HTTP {r.status_code}: {r.text[:120]}'
        except Exception as e:
            last = repr(e)
        time.sleep(1.5 * (i + 1))
    raise RuntimeError(f'Failed {url}: {last}')

def get_json(url, params=None):
    r = req('GET', url, headers=H, params=params, timeout=60)
    for i in range(4):
        try: return r.json()
        except Exception:
            r = req('GET', url, headers=H, params=params, timeout=60)
    return r.json()

def get_raw(repo, branch, path):
    r = req('GET', f'https://raw.githubusercontent.com/{repo}/{branch}/{path}', headers=RAW_H, timeout=180)
    if r.status_code == 404: return None
    r.raise_for_status()
    return r.content

CACHE_DIR = '/root/.codebuddy/artifact/2f8a7d30-9c21-4f0b-1dae-069850576000/beauty/cache'
os.makedirs(CACHE_DIR, exist_ok=True)

def get_raw_cached(repo, branch, path):
    key = hashlib.sha256(f'{repo}|{branch}|{path}'.encode()).hexdigest() + '_' + os.path.basename(path)[:80].replace('/','_')
    fp = os.path.join(CACHE_DIR, key)
    if os.path.exists(fp) and os.path.getsize(fp) > 0:
        return open(fp, 'rb').read()
    b = get_raw(repo, branch, path)
    if b is not None:
        with open(fp, 'wb') as f: f.write(b)
    return b
