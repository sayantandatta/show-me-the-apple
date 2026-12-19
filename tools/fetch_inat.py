"""Candidate photos for animals and plants from iNaturalist (openly licensed photos). Writes out/<slug>_<n>.jpg and out/meta.json."""
import json, io, time, pathlib, requests
from PIL import Image
ROOT = pathlib.Path(__file__).resolve().parents[1]; OUT = ROOT / 'out'; OUT.mkdir(exist_ok=True)
LIST = json.load(open(ROOT / 'tools' / 'inat-list.json'))
S = requests.Session(); S.headers['User-Agent'] = 'ShowMeTheApple/1.0 (https://github.com/sayantandatta/show-me-the-apple)'
meta = {}
def get(u, **p):
    for k in range(3):
        try:
            r = S.get(u, params=p or None, timeout=30)
            if r.status_code == 200: return r
            time.sleep(3 + 5 * k)
        except Exception: time.sleep(3)
for i, x in enumerate(LIST):
    r = get('https://api.inaturalist.org/v1/taxa', q=x['q'], per_page=5, is_active='true'); time.sleep(1.05)
    res = [t for t in (r.json().get('results', []) if r else []) if t.get('default_photo')]
    if not res: print('NONE', x['w'], flush=True); meta[x['s']] = []; continue
    q = x['q'].lower()
    res.sort(key=lambda t: 0 if (t.get('preferred_common_name') or '').lower() == q or t.get('name', '').lower() == q else 1)
    t = res[0]
    r2 = get(f"https://api.inaturalist.org/v1/taxa/{t['id']}"); time.sleep(1.05)
    photos = [t['default_photo']]
    if r2:
        for tp in (r2.json().get('results') or [{}])[0].get('taxon_photos', []):
            ph = tp.get('photo') or {}
            if ph.get('medium_url') and ph.get('id') != photos[0].get('id') and len(photos) < 3: photos.append(ph)
    meta[x['s']] = []
    for n, ph in enumerate(photos):
        rr = get(ph['medium_url'])
        if not rr: continue
        try:
            im = Image.open(io.BytesIO(rr.content)).convert('RGB'); im.thumbnail((500, 500)); im.save(OUT / f"{x['s']}_{n}.jpg", quality=85)
            meta[x['s']].append({'n': n, 'taxon': t.get('preferred_common_name') or t['name'], 'credit': ph.get('attribution'), 'license': ph.get('license_code'), 'id': ph.get('id')})
        except Exception: pass
    if i % 20 == 0: print(i, x['w'], '->', t.get('preferred_common_name'), t['name'], len(meta[x['s']]), flush=True)
json.dump(meta, open(OUT / 'meta.json', 'w'), indent=0)
print('DONE', len(LIST), 'with photo', sum(1 for v in meta.values() if v), 'none', [k for k, v in meta.items() if not v])
print('TAXA', json.dumps({k: v[0]['taxon'] for k, v in meta.items() if v}))
