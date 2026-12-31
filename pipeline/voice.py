"""Narration for explainer videos: an original voiceover made with Kokoro (open-source TTS, Apache-2.0, runs on CPU).

Setup (once per container):  pip install kokoro-onnx soundfile
The model files (about 350 MB) download themselves from the kokoro-onnx GitHub release into ~/.cache/kokoro.

1. Write <workdir>/voice.json:
     {"voice": "am_michael", "speed": 1.1, "gap": 0.22, "start": 0.1, "chain": "pro",
      "lines": [{"text": "This apartment building is shaped like a hill."},
                {"text": "And there's a clever reason why.", "t": 2.6}, ...]}
   "t" pins a line's start time (seconds). Lines without "t" follow the previous one after "gap" seconds.
   Per line you may also set "speed", "voice" and "gain" (dB, e.g. 1.5 for the hook line).
   "voice" may blend voices: "am_michael*0.6+am_fenrir*0.4" mixes their styles (a richer, deeper narrator).
   "chain": "pro" (the default) is a produced explainer sound: de-mud, presence and air EQ, de-esser, compressor,
   a hint of room. "chain": "light" is the original high-pass + soft clip (V1-V4 used it).
2. python3 pipeline/voice.py make <workdir>
   writes <workdir>/voice/line_NN.wav, <workdir>/voice.wav (44.1 kHz mono, the full timeline) and
   <workdir>/voice_timing.json ([{"i", "text", "t0", "t1"}, ...]). Time the animation beats to t0/t1:
   the voice comes first and the picture follows it.
3. After music.py has written music.wav and sfx_only.wav:
   python3 pipeline/voice.py mix <workdir>
   writes <workdir>/final_voice.wav (voice + music + sfx, music ducked about 10 dB under the voice) and
   <workdir>/final_voice_sfx.wav (voice + sfx, no music). Pass these to mkvideo_png.py in place of music.wav.

Voices to try: am_michael (warm US male, the default), am_puck, af_heart (US female, Kokoro's most natural voice),
am_fenrir (deeper US male), bm_george (UK male). Pace: viral explainers talk fast (about 170-190 words a minute):
keep speed 1.08-1.15, the gap 0.15-0.25 s and every sentence under about 14 words.
No on-screen text: the narration carries the explanation, and the post caption carries the hook.
"""
import json
import os
import sys
import urllib.request
import wave

import numpy as np

SR = 44100
CACHE = os.path.expanduser('~/.cache/kokoro')
REL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
FILES = ('kokoro-v1.0.onnx', 'voices-v1.0.bin')


def model():
    os.makedirs(CACHE, exist_ok=True)
    for f in FILES:
        p = os.path.join(CACHE, f)
        if not os.path.exists(p) or os.path.getsize(p) < 1_000_000:
            print('downloading', f, file=sys.stderr)
            urllib.request.urlretrieve(REL + f, p + '.part'); os.replace(p + '.part', p)
    from kokoro_onnx import Kokoro
    return Kokoro(os.path.join(CACHE, FILES[0]), os.path.join(CACHE, FILES[1]))


def resample(x, sr_in, sr_out=SR):
    """Band-limited FFT resampling (no scipy needed)."""
    if sr_in == sr_out:
        return x.astype(np.float64)
    n_out = int(round(len(x) * sr_out / sr_in))
    X = np.fft.rfft(x.astype(np.float64))
    Y = np.zeros(n_out // 2 + 1, complex)
    m = min(len(X), len(Y)); Y[:m] = X[:m]
    return np.fft.irfft(Y, n_out) * (n_out / len(x))


def polish(x):
    """A light voice chain: high-pass 80 Hz, gentle compression, level to about -16 dBFS RMS."""
    a = np.exp(-2 * np.pi * 80 / SR); y = np.zeros_like(x); prev_x = prev_y = 0.0
    for i, v in enumerate(x):                       # one-pole high-pass
        prev_y = a * (prev_y + v - prev_x); prev_x = v; y[i] = prev_y
    rms = np.sqrt(np.mean(y ** 2) + 1e-12)
    y = y * (0.16 / rms)
    return np.tanh(y * 1.6) / 1.6


def _eq(x, bands):
    """Zero-phase FFT EQ. bands: [(kind, f, gain_db, width_octaves)], kind 'bell' | 'hs' (high shelf) | 'ls'."""
    n = len(x); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR) + 1e-6; g = np.zeros_like(f)
    for kind, fc, db, w in bands:
        o = np.log2(f / fc)
        if kind == 'bell':
            g += db * np.exp(-0.5 * (o / (w / 2.355)) ** 2)
        elif kind == 'hs':
            g += db / (1 + np.exp(-o / max(w, 0.05) * 4))
        else:
            g += db / (1 + np.exp(o / max(w, 0.05) * 4))
    return np.fft.irfft(X * 10 ** (g / 20), n)


def _env(x, secs):
    k = max(int(secs * SR), 1)
    return np.sqrt(np.convolve(x ** 2, np.ones(k) / k, 'same') + 1e-12)


def polish_pro(x):
    """A produced narration chain, all numpy: high-pass, de-mud, presence and air, de-esser, 3:1 compressor,
    a faint early-reflection room, level to about -16 dBFS RMS and a soft limiter."""
    y = _eq(x, [('ls', 95, -15, 0.5), ('bell', 280, -2.5, 1.2), ('bell', 3200, 3.0, 1.6), ('hs', 9500, 2.0, 0.8)])
    ess = _eq(y, [('ls', 5000, -30, 0.3), ('hs', 10500, -12, 0.5)])               # the 5-10 kHz band
    e_s, e_all = _env(ess, 0.004), _env(y, 0.02)
    over = np.clip(e_s / (0.55 * e_all + 1e-9), 1, None)                         # sibilance well above the voice
    y = y - ess * (1 - 1 / over ** 0.7)
    lvl = 20 * np.log10(_env(y, 0.015) / (np.sqrt(np.mean(y ** 2)) + 1e-12) + 1e-12)
    red = np.where(lvl > -2, (lvl + 2) * (1 - 1 / 3.0), 0)                       # 3:1 above 2 dB under the mean
    y = y * 10 ** (-red / 20)
    room = np.zeros_like(y)
    for d, g in ((0.011, 0.10), (0.019, 0.07), (0.029, 0.05), (0.043, 0.03)):
        k = int(d * SR); room[k:] += y[:-k] * g
    y = y + _eq(room, [('ls', 300, -12, 0.5), ('hs', 6000, -9, 0.5)])
    y = y * (0.16 / (np.sqrt(np.mean(y ** 2)) + 1e-12))
    return np.tanh(y * 1.4) / 1.4


def voice_style(k, spec):
    """'am_michael' or a blend such as 'am_michael*0.6+am_fenrir*0.4'."""
    if '+' not in spec and '*' not in spec:
        return spec
    parts = [(p.split('*')[0].strip(), float(p.split('*')[1]) if '*' in p else 1.0) for p in spec.split('+')]
    tot = sum(w for _, w in parts)
    return sum(k.get_voice_style(n) * (w / tot) for n, w in parts).astype(np.float32)


def read_wav(p):
    with wave.open(p) as w:
        n, ch, sr = w.getnframes(), w.getnchannels(), w.getframerate()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float64) / 32767
    x = x.reshape(-1, ch)
    return x, sr


def write_wav(p, x):
    x = np.atleast_2d(x.T).T if x.ndim == 1 else x
    if x.shape[1] == 1:
        x = np.repeat(x, 2, 1)
    with wave.open(p, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def make(workdir):
    cfg = json.load(open(os.path.join(workdir, 'voice.json')))
    k = model(); vdir = os.path.join(workdir, 'voice'); os.makedirs(vdir, exist_ok=True)
    t = cfg.get('start', 0.1); gap = cfg.get('gap', 0.22); clips, timing = [], []
    chain = polish_pro if cfg.get('chain', 'pro') == 'pro' else polish
    for i, ln in enumerate(cfg['lines']):
        s, sr = k.create(ln['text'], voice=voice_style(k, ln.get('voice', cfg.get('voice', 'am_michael'))),
                         speed=ln.get('speed', cfg.get('speed', 1.1)), lang=cfg.get('lang', 'en-us'))
        y = chain(resample(np.asarray(s), sr)) * 10 ** (ln.get('gain', 0) / 20)
        write_wav(os.path.join(vdir, 'line_%02d.wav' % i), y)
        t0 = ln.get('t', t)
        if timing and t0 < timing[-1]['t1'] + 0.05:
            print('WARNING: line %d starts %.2f s, before line %d ends (%.2f s)' % (i, t0, i - 1, timing[-1]['t1']), file=sys.stderr)
        t1 = t0 + len(y) / SR
        timing.append(dict(i=i, text=ln['text'], t0=round(t0, 3), t1=round(t1, 3)))
        clips.append((t0, y)); t = t1 + gap
    total = max(c[0] + len(c[1]) / SR for c in clips) + 0.5
    out = np.zeros(int(total * SR))
    for t0, y in clips:
        i0 = int(t0 * SR); out[i0:i0 + len(y)] += y
    write_wav(os.path.join(workdir, 'voice.wav'), out)
    json.dump(timing, open(os.path.join(workdir, 'voice_timing.json'), 'w'), indent=1)
    for tm in timing:
        print('%6.2f-%6.2f  %s' % (tm['t0'], tm['t1'], tm['text']))
    print('voice ends at %.2f s' % timing[-1]['t1'])


def mix(workdir, duck_db=11.0, voice_gain=1.0):
    v, _ = read_wav(os.path.join(workdir, 'voice.wav')); v = v[:, 0] * voice_gain
    env = np.abs(v); k = int(0.03 * SR)                 # voice envelope -> ducking gain (60 ms attack, 300 ms release)
    env = np.convolve(env, np.ones(k) / k, 'same'); on = (env > 0.01).astype(float)
    g = np.zeros_like(on); a_up, a_dn = 1 / (0.06 * SR), 1 / (0.30 * SR); cur = 0.0
    for i, o in enumerate(on):
        cur = min(1.0, cur + a_up) if o else max(0.0, cur - a_dn); g[i] = cur
    duck = 1.0 - g * (1 - 10 ** (-duck_db / 20))
    for src, dst in (('music.wav', 'final_voice.wav'), ('sfx_only.wav', 'final_voice_sfx.wav')):
        m, sr = read_wav(os.path.join(workdir, src))
        assert sr == SR, 'music.py output must be 44.1 kHz'
        n = len(m); vv = np.zeros(n); dd = np.ones(n)
        vv[:min(n, len(v))] = v[:n]; dd[:min(n, len(duck))] = duck[:n]
        out = m * dd[:, None] * (0.8 if src == 'music.wav' else 1.0) + vv[:, None] * 0.95
        out = np.tanh(out * 1.05) / np.tanh(1.05)
        out = out / (np.max(np.abs(out)) + 1e-9) * 0.9
        write_wav(os.path.join(workdir, dst), out)
        print('wrote', os.path.join(workdir, dst))


if __name__ == '__main__':
    cmd, wd = sys.argv[1], sys.argv[2]
    make(wd) if cmd == 'make' else mix(wd)
