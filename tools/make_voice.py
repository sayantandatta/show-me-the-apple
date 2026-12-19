"""Record every line the game speaks as a small Ogg Opus clip in voice/<id>.ogg.
Runs on GitHub Actions. Voice: adult male, warm, neutral English; pace tuned to about 120 words a minute."""
import asyncio, json, os, subprocess, sys, pathlib, shutil, re
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'voice'; TMP = ROOT / 'tmp'
LINES = json.load(open(ROOT / 'tools' / 'voice-lines.json'))
VOICE = os.environ.get('VOICE', 'en-US-AndrewMultilingualNeural')
PITCH = os.environ.get('PITCH', '-4Hz')
TARGET = float(os.environ.get('WPM', '120'))
for d in ('p', 'f', 'c'): (OUT / d).mkdir(parents=True, exist_ok=True); (TMP / d).mkdir(parents=True, exist_ok=True)

def dur(path, trim=True):
    af = ['-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'] if trim else []
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(path), *af, '-f', 'null', '-'], capture_output=True, text=True)
    m = re.findall(r'time=(\d+):(\d+):([\d.]+)', r.stderr)
    h, mi, s = m[-1]; return int(h) * 3600 + int(mi) * 60 + float(s)

def encode(src, dst):
    # trim leading silence, keep a short tail, mono Opus
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(src), '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.12',
                    '-ac', '1', '-c:a', 'libopus', '-b:a', '24k', str(dst)], check=True)

async def edge():
    import edge_tts
    async def one(text, path, rate):
        for k in range(5):
            try:
                await edge_tts.Communicate(text, VOICE, rate=rate, pitch=PITCH).save(str(path))
                if path.stat().st_size > 800: return True
            except Exception as e:
                await asyncio.sleep(2 + 3 * k)
        return False
    # calibrate the pace on a few full sentences
    test = [l for l in LINES if l['id'].startswith('f/')][:400:40]
    words = 0; secs = 0
    for i, l in enumerate(test):
        p = TMP / f'cal{i}.mp3'
        assert await one(l['text'], p, '+0%'), 'edge-tts unavailable'
        words += len(l['text'].split()); secs += dur(p)
    wpm0 = words / secs * 60
    pct = max(-45, min(10, round((TARGET / wpm0 - 1) * 100)))
    rate = f'{pct:+d}%'
    print('natural pace', round(wpm0), 'wpm; using rate', rate)
    sem = asyncio.Semaphore(6); bad = []
    async def job(l):
        async with sem:
            mp3 = TMP / (l['id'] + '.mp3')
            if not await one(l['text'], mp3, rate): bad.append(l['id']); return
            encode(mp3, OUT / (l['id'] + '.ogg')); mp3.unlink()
    await asyncio.gather(*(job(l) for l in LINES))
    if bad: raise RuntimeError(f'{len(bad)} clips failed')
    return {'engine': 'edge-tts', 'voice': VOICE, 'rate': rate, 'pitch': PITCH, 'natural_wpm': round(wpm0)}

def piper():
    model = os.environ.get('PIPER_MODEL', 'en_US-ryan-high')
    subprocess.run([sys.executable, '-m', 'piper.download_voices', model], check=True)
    for l in LINES:
        wav = TMP / (l['id'] + '.wav')
        subprocess.run([sys.executable, '-m', 'piper', '-m', model, '--length-scale', '1.3', '-f', str(wav)], input=l['text'].encode(), check=True)
        encode(wav, OUT / (l['id'] + '.ogg')); wav.unlink()
    return {'engine': 'piper', 'voice': model, 'rate': 'length-scale 1.3'}

if __name__ == '__main__':
    try: info = asyncio.run(edge())
    except Exception as e:
        print('edge-tts failed:', e, '- recording everything with Piper instead')
        shutil.rmtree(OUT); [ (OUT / d).mkdir(parents=True) for d in ('p', 'f', 'c') ]
        info = piper()
    missing = [l['id'] for l in LINES if not (OUT / (l['id'] + '.ogg')).exists()]
    if missing: print('MISSING', len(missing), missing[:20]); sys.exit(1)
    fs = [l for l in LINES if l['id'].startswith('f/')][::30]
    w = sum(len(l['text'].split()) for l in fs); s = sum(dur(OUT / (l['id'] + '.ogg')) for l in fs)
    info['measured_wpm'] = round(w / s * 60); info['clips'] = len(LINES)
    info['bytes'] = sum(f.stat().st_size for f in OUT.rglob('*.ogg'))
    json.dump(info, open(OUT / 'info.json', 'w')); print(info)
    shutil.rmtree(TMP)
