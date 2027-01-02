#!/usr/bin/env python3
"""The waterfall's own sound (wf_falls): a soft bed of filtered noise mixed into music.wav and sfx_only.wav before
voice.py mix. Close and bright on the hook's push through the falls, muffled inside the den, a steady soft bed in the
garden once the water runs. Nothing in pipeline/ changes.

usage: wf_audio.py <workdir>
"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault('NOKIT', '1')
import project as P

SR = 44100


def rd(path):
    with wave.open(path) as w:
        n, ch = w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), np.int16).astype(np.float64).reshape(-1, ch) / 32767.0
    return x


def wr(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())


def env(keys, N):
    t = np.arange(N) / SR
    ks = np.array(keys, float)
    return np.interp(t, ks[:, 0], ks[:, 1])


def main():
    wd = sys.argv[1]
    rng = np.random.default_rng(18)
    N = int(SR * (P.DUR + 0.5))
    noise = rng.standard_normal(N)
    bright = sosfilt(butter(2, [380, 7000], 'bandpass', fs=SR, output='sos'), noise)
    bright = bright * (1 + 0.25 * np.sin(2 * np.pi * 0.37 * np.arange(N) / SR)) / (np.std(bright) + 1e-9)
    muffled = sosfilt(butter(2, 700, 'lowpass', fs=SR, output='sos'), rng.standard_normal(N))
    muffled /= np.std(muffled) + 1e-9
    L = P.LAND_T
    # (t, gain) keys: the hook rushes past the lens, then the rewind silences it until the water first lands
    kb = [(0.0, 0.05), (0.35, 0.11), (0.70, 0.07), (1.5, 0.025), (3.2, 0.0), (L - 0.05, 0.0), (L + 0.1, 0.06), (L + 0.8, 0.035),
          (22.0, 0.035), (22.1, 0.012), (39.0, 0.012), (39.1, 0.03), (P.DUR, 0.03)]
    km = [(0.0, 0.0), (1.4, 0.0), (1.6, 0.03), (3.2, 0.03), (3.25, 0.0), (22.0, 0.0), (22.1, 0.02), (39.0, 0.02), (39.1, 0.0), (P.DUR, 0.0)]
    bed = bright * env(kb, N) + muffled * env(km, N)
    for name in ('music.wav', 'sfx_only.wav'):
        p = os.path.join(wd, name)
        x = rd(p)
        n = min(len(x), N)
        x[:n] += bed[:n, None]
        wr(p, x)
        print('wf_falls added to', p)


if __name__ == '__main__':
    main()
