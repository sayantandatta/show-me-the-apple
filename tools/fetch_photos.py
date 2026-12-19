"""Fetch candidate photos for the word list from Wikipedia and Wikimedia Commons (free licences only).
Runs on GitHub Actions. Writes out/<slug>_<n>.jpg (longest side 500) and out/meta.json."""
import json, os, io, re, time, pathlib, collections, concurrent.futures as cf
T0 = time.time(); LIMIT = float(os.environ.get('LIMIT', '600')); CODES = collections.Counter()
def left(): return LIMIT - (time.time() - T0)
import requests
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'out'; OUT.mkdir(exist_ok=True)
LIST = json.load(open(ROOT / 'tools' / 'photo-list.json'))
S = requests.Session()
S.headers['User-Agent'] = 'ShowMeTheAppleBot/1.0 (https://github.com/sayantandatta/show-me-the-apple; toddler word game)'

def get(url, **params):
    for k in range(3):
        if left() < 0: return None
        try:
            r = S.get(url, params=params or None, timeout=25)
            CODES[r.status_code] += 1
            if r.status_code == 200: return r
            if r.status_code == 404: return None
            if CODES[r.status_code] <= 3: print('status', r.status_code, url[:90], r.headers.get('Retry-After'), r.text[:120].replace('\n', ' '), flush=True)
            time.sleep(min(20, float(r.headers.get('Retry-After') or 3 + 4 * k)))
        except Exception as e:
            CODES['exc'] += 1; time.sleep(3)
    return None

meta = {x['s']: [] for x in LIST}
cand = {x['s']: [] for x in LIST}   # (file title, thumb url)
CJ = OUT / 'cand.json'
old = json.load(open(CJ)) if CJ.exists() else {}
MJ = OUT / 'meta.json'
if MJ.exists(): meta.update(json.load(open(MJ)))
LEAD = bool(old.get('_lead'))

# 1. lead image of the Wikipedia article
for s_, c_ in old.items():
    if s_ in cand: cand[s_] = [tuple(v) for v in c_]
for i in ([] if LEAD else range(0, len(LIST), 40)):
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

print('lead images', sum(1 for v in cand.values() if v), CODES, flush=True)
DONE = set(old.get('_searched', []))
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
for k, x in enumerate(LIST):
    if x['s'] in DONE or left() < 240: continue
    if k % 50 == 0: print('search', k, round(left()), CODES, flush=True)
    s, out = commons(x); DONE.add(s)
    have = {c[0].replace(' ', '_') for c in cand[s]}
    for o in out:
        if o[0] not in have and len(cand[s]) < 3: cand[s].append(o)
    time.sleep(0.15)

def dl(job):
    s, n, title, url = job
    if left() < 20: return s, n, title, False
    time.sleep(0.25)
    r = get(url)
    if not r: return s, n, title, False
    try:
        im = Image.open(io.BytesIO(r.content)).convert('RGB'); im.thumbnail((500, 500))
        im.save(OUT / f'{s}_{n}.jpg', quality=85); return s, n, title, True
    except Exception: return s, n, title, False
json.dump({**cand, '_lead': True, '_searched': sorted(DONE)}, open(CJ, 'w'))
print('searched', len(DONE), CODES, flush=True)
jobs = [(s, n, t, u) for s, c in cand.items() for n, (t, u) in enumerate(c) if not (OUT / f'{s}_{n}.jpg').exists()]
print('to download', len(jobs), flush=True)
with cf.ThreadPoolExecutor(2) as ex:
    for s, n, title, ok in ex.map(dl, jobs):
        if ok and not any(m['n'] == n for m in meta[s]): meta[s].append({'n': n, 'file': title})
json.dump(meta, open(OUT / 'meta.json', 'w'), indent=0)
print('codes', CODES)
print('REMAINING', sum(1 for j in jobs if not (OUT / f'{j[0]}_{j[1]}.jpg').exists()), 'unsearched', len(LIST) - len(DONE))
print('words', len(LIST), 'with a photo', sum(1 for v in meta.values() if v), 'files', sum(len(v) for v in meta.values()))
print('none:', [s for s, v in meta.items() if not v])
