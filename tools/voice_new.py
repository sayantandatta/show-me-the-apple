"""Record voice clips that are missing: new words from the admin page and new cheers.
Same voice and pace as the rest of the app: Jenny, questions -20%, facts -28%.
Writes www/audio/p/<slug>.ogg ("Show me the …"), w/<slug>.ogg (naming line) and f/<slug>-N.ogg (facts)."""
import asyncio, json, pathlib, re, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
A = ROOT / 'www' / 'audio'
VOICE, PITCH, RATE, FACT_RATE, CHEER_RATE = 'en-US-JennyNeural', '+0Hz', '-20%', '-28%', '-10%'

def encode(src, dst):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(src), '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.12',
                    '-ac', '1', '-c:a', 'libopus', '-b:a', '24k', str(dst)], check=True)

async def main():
    import edge_tts
    words = json.load(open(ROOT / 'www' / 'words.json'))
    todo = []
    for w in words:
        s = w['i'][:-4]
        todo.append((f'p/{s}', 'Show me the ' + w['w'] + '.', RATE))
        todo.append((f'w/{s}', w['a'], RATE))
        for n, t in enumerate(w.get('s', []), 1):
            todo.append((f'f/{s}-{n}', t, FACT_RATE))
    # the cheers in the PRAISE list of www/index.html are clips c/0, c/1, …
    m = re.search(r'const PRAISE=(\[.*?\]);', open(ROOT / 'www' / 'index.html').read(), re.S)
    for n, t in enumerate(json.loads(m.group(1)) if m else []):
        todo.append((f'c/{n}', t, CHEER_RATE))
    todo = [t for t in todo if not (A / (t[0] + '.ogg')).exists()]
    print('clips to record', len(todo), flush=True)
    bad = []
    sem = asyncio.Semaphore(4)
    async def one(cid, text, rate):
        async with sem:
            mp3 = A / (cid + '.mp3')
            mp3.parent.mkdir(parents=True, exist_ok=True)
            for k in range(6):
                try:
                    await edge_tts.Communicate(text, VOICE, rate=rate, pitch=PITCH).save(str(mp3))
                    if mp3.stat().st_size > 800:
                        await asyncio.to_thread(encode, mp3, A / (cid + '.ogg')); mp3.unlink(); return
                except Exception as e:
                    print('retry', cid, repr(e)[:120], flush=True)
                await asyncio.sleep(3 + 4 * k)
            bad.append(cid)
            if mp3.exists(): mp3.unlink()
    await asyncio.gather(*(one(*t) for t in todo))
    print('failed', bad, flush=True)
    if bad: sys.exit(1)

asyncio.run(main())
