"""Record every line the game speaks as a small Ogg Opus clip in voice/<id>.ogg.
Runs on GitHub Actions. Voice: adult male, warm, neutral English; pace tuned to about 120 words a minute."""
import asyncio, json, os, subprocess, sys, pathlib, shutil, re, time
T0 = time.time(); LIMIT = float(os.environ.get('LIMIT', '600'))
def left(): return LIMIT - (time.time() - T0)
ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'voice'; TMP = ROOT / 'tmp'
LINES = json.load(open(ROOT / 'tools' / 'voice-lines.json'))
VOICE = os.environ.get('VOICE', 'en-US-AndrewMultilingualNeural')
PITCH = os.environ.get('PITCH', '-4Hz')
TARGET = float(os.environ.get('WPM', '120'))
for d in ('p', 'f', 'c', 'w'): (OUT / d).mkdir(parents=True, exist_ok=True); (TMP / d).mkdir(parents=True, exist_ok=True)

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
                if k == 0 and left() > 0 and len(bad) < 3: print('edge error', repr(e)[:200], flush=True)
                if left() < 30: return False
                await asyncio.sleep(2 + 3 * k)
        return False
    # calibrate the pace on a few full sentences
    IJ = OUT / 'info.json'
    if IJ.exists():
        prev = json.load(open(IJ)); rate = prev['rate']; wpm0 = prev['natural_wpm']
    wpm0 = 0; rate = ''
    test = [] if IJ.exists() else [l for l in LINES if l['id'].startswith('f/')][:400:40]
    words = 0; secs = 0
    for i, l in enumerate(test):
        p = TMP / f'cal{i}.mp3'
        assert await one(l['text'], p, '+0%'), 'edge-tts unavailable'
        words += len(l['text'].split()); secs += dur(p)
    if test:
        wpm0 = words / secs * 60
        pct = max(-50, min(10, round((TARGET / wpm0 - 1) * 100)))
        rate = f'{pct:+d}%'
    rate = os.environ.get('RATE') or rate
    print('natural pace', round(wpm0), 'wpm; using rate', rate, flush=True)
    json.dump({'engine': 'edge-tts', 'voice': VOICE, 'rate': rate, 'pitch': PITCH, 'natural_wpm': round(wpm0)}, open(OUT / 'info.json', 'w'))
    sem = asyncio.Semaphore(8); bad = []; n = [0]
    async def job(l):
        async with sem:
            if (OUT / (l['id'] + '.ogg')).exists() or left() < 30: return
            mp3 = TMP / (l['id'] + '.mp3')
            r = os.environ.get('FACT_RATE') if l['id'].startswith('f/') else os.environ.get('CHEER_RATE') if l['id'].startswith('c/') else None
            if not await one(l['text'], mp3, r or rate): bad.append(l['id']); return
            await asyncio.to_thread(encode, mp3, OUT / (l['id'] + '.ogg')); mp3.unlink()
            n[0] += 1
            if n[0] % 200 == 0: print('clips', n[0], round(left()), flush=True)
    await asyncio.gather(*(job(l) for l in LINES))
    print('failed', len(bad), bad[:10], flush=True)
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
    info = asyncio.run(edge())
    missing = [l['id'] for l in LINES if not (OUT / (l['id'] + '.ogg')).exists()]
    print('REMAINING', len(missing), flush=True)
    fs = [l for l in LINES if l['id'].startswith('f/') and (OUT / (l['id'] + '.ogg')).exists()][::30]
    if fs:
        w = sum(len(l['text'].split()) for l in fs); s = sum(dur(OUT / (l['id'] + '.ogg')) for l in fs)
        info['measured_wpm'] = round(w / s * 60)
    info['clips'] = len(LINES) - len(missing); info['remaining'] = len(missing)
    info['bytes'] = sum(f.stat().st_size for f in OUT.rglob('*.ogg'))
    json.dump(info, open(OUT / 'info.json', 'w')); print(info)
    shutil.rmtree(TMP)
