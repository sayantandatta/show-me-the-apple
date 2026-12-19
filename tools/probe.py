import requests, json
S = requests.Session(); S.headers['User-Agent'] = 'ShowMeTheAppleBot/1.0 (https://github.com/sayantandatta/show-me-the-apple)'
T = [('wp-rest', 'https://en.wikipedia.org/api/rest_v1/page/summary/Apple'),
     ('filepath', 'https://commons.wikimedia.org/wiki/Special:FilePath/Red_Apple.jpg?width=500'),
     ('upload', 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Red_Apple.jpg/500px-Red_Apple.jpg'),
     ('upload-orig', 'https://upload.wikimedia.org/wikipedia/commons/1/15/Red_Apple.jpg'),
     ('dbpedia', 'https://dbpedia.org/data/Samosa.json'),
     ('openverse', 'https://api.openverse.org/v1/images/?q=samosa&page_size=3&license_type=all-cc'),
     ('inat', 'https://api.inaturalist.org/v1/taxa?q=Ring-tailed%20lemur&per_page=1'),
     ('unsplash-img', 'https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400'),
     ('wikidata', 'https://www.wikidata.org/w/api.php?action=wbsearchentities&search=samosa&language=en&format=json'),
     ('kiwix', 'https://api.wikimedia.org/core/v1/wikipedia/en/page/Samosa/bare')]
for n, u in T:
    try:
        r = S.get(u, timeout=30); b = r.content
        extra = ''
        if n == 'dbpedia' and r.ok: extra = [v for k, v in r.json().get('http://dbpedia.org/resource/Samosa', {}).items() if 'thumbnail' in k or 'depiction' in k]
        if n == 'openverse' and r.ok: extra = [(x.get('url'), x.get('thumbnail'), x.get('license')) for x in r.json().get('results', [])][:2]
        if n == 'inat' and r.ok: extra = [(x.get('name'), (x.get('default_photo') or {}).get('medium_url'), (x.get('default_photo') or {}).get('license_code')) for x in r.json().get('results', [])]
        print('PROBE', n, r.status_code, r.headers.get('content-type'), len(b), extra, '' if r.ok else r.text[:150].replace('\n', ' '), flush=True)
        if n == 'openverse' and r.ok:
            for x in r.json().get('results', [])[:1]:
                for k in ('thumbnail', 'url'):
                    rr = S.get(x[k], timeout=30); print('PROBE openverse', k, rr.status_code, len(rr.content), flush=True)
        if n == 'inat' and r.ok:
            for x in r.json().get('results', [])[:1]:
                rr = S.get(x['default_photo']['medium_url'], timeout=30); print('PROBE inat img', rr.status_code, len(rr.content), flush=True)
    except Exception as e: print('PROBE', n, 'EXC', repr(e)[:200], flush=True)
