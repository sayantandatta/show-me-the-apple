"""Apply the word review saved by admin/index.html (next/changes.json) to the app.

- Words marked "delete" are removed from www/words.json, with their photo and voice clips.
- New photos in next/img/ replace the old photos in www/img/ (the old file is overwritten).
- A word that gets a new photo and was out of play (RETIRED in www/index.html) goes back into play.
- Every word not marked "delete" is kept.
- New words ("add": {slug: {w, c, s, a, file}}) are added with their photo; tools/voice_new.py then records their voice.
- Credits ({t: text, u: link}) are stored on the word as "cr" and shown in fine print below its photo.
  A replaced photo without a new credit loses the old photo's credit.
The change list is archived to next/applied/<date>.json and next/img/ is emptied.
Prints a one-line summary for the commit message.
"""
import json, os, re, shutil, sys, datetime
from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CH = 'next/changes.json'
if not os.path.exists(CH):
    sys.exit('No next/changes.json: nothing to apply.')
ch = json.load(open(CH))
dec = ch.get('decisions', {})
rep = ch.get('replace', {})
credits = ch.get('credits', {})
adds = ch.get('add', {})

words = json.load(open('www/words.json'))
slug = lambda w: w['i'][:-4]
by = {slug(w): w for w in words}

deleted, replaced = [], []
for s, d in dec.items():
    if d == 'delete' and s in by:
        deleted.append(by[s]['w'])
        for p in [f'www/img/{s}.jpg', f'www/audio/p/{s}.ogg', f'www/audio/w/{s}.ogg'] + [f'www/audio/f/{s}-{i}.ogg' for i in (1, 2, 3)]:
            if os.path.exists(p):
                os.remove(p)
words = [w for w in words if not (dec.get(slug(w)) == 'delete')]

def square(src, dst):
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
    side = min(im.size)
    im = im.crop(((im.width - side) // 2, (im.height - side) // 2, (im.width + side) // 2, (im.height + side) // 2)).resize((400, 400), Image.LANCZOS)
    im.save(dst, quality=86)

added = []
for s, a in adds.items():
    if s in by or dec.get(s) == 'delete' or not os.path.exists(a.get('file', '')):
        print('skipped new word', s, file=sys.stderr); continue
    square(a['file'], f'www/img/{s}.jpg')
    w = {'w': a['w'].strip(), 'c': [c for c in a.get('c', []) if c.strip()], 's': [t.strip() for t in a.get('s', []) if t.strip()],
         'a': a.get('a') or f"This is a {a['w'].strip()}.", 'i': f'{s}.jpg'}
    words.append(w); by[s] = w; added.append(w['w'])
words.sort(key=lambda w: w['w'])

for s, r in rep.items():
    if dec.get(s) == 'delete' or s not in by:
        continue
    src = r['file']
    if not os.path.exists(src):
        print('missing', src, file=sys.stderr)
        continue
    square(src, f'www/img/{s}.jpg')
    replaced.append(by[s]['w'])
    by[s].pop('cr', None)

credited = []
for s, c in credits.items():
    if s in by and dec.get(s) != 'delete' and (c.get('t') or c.get('u')):
        by[s]['cr'] = {k: c[k].strip() for k in ('t', 'u') if c.get(k, '').strip()}
        credited.append(by[s])
json.dump(words, open('www/words.json', 'w'), ensure_ascii=False, separators=(',', ':'))  # compact

# words that got a better photo, or were deleted, leave the out-of-play list
html = open('www/index.html').read()
m = re.search(r'const RETIRED=new Set\((\[[^\]]*\])\)', html)
back = []
if m:
    ret = json.loads(m.group(1))
    keep = [w for w in ret if w not in replaced and w not in deleted]
    back = [w for w in ret if w in replaced]
    html = html.replace(m.group(0), 'const RETIRED=new Set(' + json.dumps(keep) + ')')
    open('www/index.html', 'w').write(html)

stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d-%H%M')
os.makedirs('next/applied', exist_ok=True)
ch['applied'] = stamp
ch['result'] = {'added': sorted(added), 'deleted': sorted(deleted), 'replaced': sorted(replaced), 'credited': sorted(w['w'] for w in credited), 'back_in_play': back, 'words_now': len(words)}
json.dump(ch, open(f'next/applied/{stamp}.json', 'w'), indent=1)
os.remove(CH)
shutil.rmtree('next/img', ignore_errors=True)
shutil.rmtree('next/new', ignore_errors=True)

if replaced or credited:
    with open('CREDITS.md', 'a') as f:
        if replaced:
            f.write(f'\nPhotos replaced by the owner on {stamp[:10]}: {", ".join(sorted(replaced))}.\n')
        if credited:
            f.write(f'\n### Photo credits added on {stamp[:10]}\n\n| Word | Credit | Link |\n|---|---|---|\n')
            for w in sorted(credited, key=lambda w: w['w']):
                c = w['cr']
                f.write(f"| {w['w']} | {c.get('t', '').replace('|', '/')} | {c.get('u', '')} |\n")

print(f'{len(added)} words added, {len(deleted)} words deleted, {len(replaced)} photos replaced, {len(credited)} credits, {len(words)} words now|{stamp}')
