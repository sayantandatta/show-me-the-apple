"""Fetch candidate photos for the word list from Wikipedia and Wikimedia Commons (free licences only).
Runs on GitHub Actions. Writes out/<slug>_<n>.jpg (longest side 500) and out/meta.json."""
import json, os, io, re, time, pathlib, concurrent.futures as cf
import requests
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'out'; OUT.mkdir(exist_ok=True)
LIST = json.load(open(ROOT / 'tools' / 'photo-list.json'))
S = requests.Session()
S.headers['User-Agent'] = 'ShowMeTheAppleBot/1.0 (https://github.com/sayantandatta/show-me-the-apple; toddler word game)'

def get(url, **params):
    for k in range(6):
        try:
            r = S.get(url, params=params or None, timeout=40)
            if r.status_code == 200: return r
            time.sleep(2 + 3 * k)
        except Exception as e:
            time.sleep(2 + 3 * k)
    return None

meta = {x['s']: [] for x in LIST}
cand = {x['s']: [] for x in LIST}   # (file title, thumb url)

# 1. lead image of the Wikipedia article
for i in range(0, len(LIST), 40):
    chunk = LIST[i:i + 40]
    r = get('https://en.wikipedia.org/w/api.php', action='query', format='json', formatversion=2, redirects=1,
            prop='pageimages', piprop='thumbnail|name', pithumbsize=500, pilicense='free', pilimit=50,
            titles='|'.join(x['t'] for x in chunk))
    if not r: continue
    q = r.json().get('query', {})
    m = {}
    for n in q.get('normalized', []): m[n['from']] = n['to']
    red = {n['from']: n['to'] for n in q.get('redirects', [])}
    pages = {p['title']: p for p in q.get('pages', [])}
    for x in chunk:
        t = m.get(x['t'], x['t']); t = red.get(t, t)
        p = pages.get(t)
        if p and p.get('thumbnail'): cand[x['s']].append((p.get('pageimage', ''), p['thumbnail']['source']))
    time.sleep(0.3)

# 2. top photo hits on Commons
def commons(x):
    term = re.sub(r'\s*\(.*?\)', '', x['t'])
    r = get('https://commons.wikimedia.org/w/api.php', action='query', format='json', formatversion=2,
            generator='search', gsrnamespace=6, gsrlimit=6, gsrsearch=term + ' filetype:bitmap',
            prop='imageinfo', iiprop='url|mime', iiurlwidth=500)
    out = []
    if r:
        pages = sorted(r.json().get('query', {}).get('pages', []), key=lambda p: p.get('index', 99))
        for p in pages:
            ii = (p.get('imageinfo') or [{}])[0]
            if ii.get('mime') in ('image/jpeg', 'image/png') and ii.get('thumburl'):
                out.append((p['title'].replace('File:', '').replace(' ', '_'), ii['thumburl']))
    return x['s'], out
for x in LIST:
    s, out = commons(x)
    have = {c[0].replace(' ', '_') for c in cand[s]}
    for o in out:
        if o[0] not in have and len(cand[s]) < 3: cand[s].append(o)
    time.sleep(0.15)

def dl(job):
    s, n, title, url = job
    r = get(url)
    if not r: return s, n, title, False
    try:
        im = Image.open(io.BytesIO(r.content)).convert('RGB'); im.thumbnail((500, 500))
        im.save(OUT / f'{s}_{n}.jpg', quality=85); return s, n, title, True
    except Exception: return s, n, title, False
jobs = [(s, n, t, u) for s, c in cand.items() for n, (t, u) in enumerate(c)]
with cf.ThreadPoolExecutor(3) as ex:
    for s, n, title, ok in ex.map(dl, jobs):
        if ok: meta[s].append({'n': n, 'file': title})
json.dump(meta, open(OUT / 'meta.json', 'w'), indent=0)
print('words', len(LIST), 'with a photo', sum(1 for v in meta.values() if v), 'files', sum(len(v) for v in meta.values()))
print('none:', [s for s, v in meta.items() if not v])
