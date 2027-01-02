"""Original chill-house cue + landing SFX, synthesized from scratch (no samples, no copyrighted audio).

Usage: python3 music.py <workdir> [bpm]     reads <workdir>/frames.json (written by animkit.Timeline.export)
       -> <workdir>/music.wav and <workdir>/sfx_only.wav
Optional <workdir>/music.json overrides: {"bpm": 126, "MUSIC": {"drop_at": 0, "chords": [[..],..], "roots": [..],
"pluck_bars": [0, 1], "riser": false}}
Event kinds from the timeline: 'thud' (big pieces; strength sets gain and pitch), 'tick' (small items), 'swish'
(drawer / door opening), 'chime' (lights on), 'none', plus 'bonk' (door hits furniture), 'clack' (wooden tile
clack), 'scrape' (furniture sliding; event 'len' = seconds), 'zip' (runner glide + click), 'chime2' (bright two notes),
'clunk' (a mechanism docking), 'deep' (the heaviest landing), 'tink' (steel), 'riffle' (a shelf of books), 'bip' (a
button), 'boing' (cartoon bounce) and 'hum' (a motor; the event's 'dur' sets its length, and the music dips about
4.5 dB under it), 'pip' (baby-sized items: higher, softer tick), 'bwomp' (two falling
notes), 'roll' (a soft castor roll), 'clink' (ceramic plates and cups), 'ratchet' (three quick wooden knocks), 'pluck' (a pitched note:
event key 'note' = MIDI number), 'bell' (two-note doorbell), 'rumble' (rolling; event key 'len' = seconds ending at t)
'clank' (metal), 'click' (a latch), 'creak' (a slow wooden slide; event key 'dur'), 'att_latch' (a two-note latch, the attic video's sound logo),
'pluck_step' (a rising plucked note; event key 'note' = step on a pentatonic scale), 'kr_chalk' (a chalk scratch; 'dur'), 'fr_latch' (a magnetic latch,
tk-CLUNK), 'bs_hiss' (a gas-strut hiss; event key 'dur'), 'fr_crunch' (a cookie bite; event key 'muffle' = true for a muffled one), 'kw_crack' (plaster cracking),
the tree video's 'tr_rewind' (a tape rewind; 'dur'), 'tr_drill' (a screw pile spinning in; 'dur') and 'tr_wind' (a gust through leaves; 'dur'), and the hillside video's
'hs_rewind' (tape rewind; 'dur'), 'hs_drip' (a water drop; 'note'), 'hs_gush' (water out of a pipe) and 'hs_rain' (light rain; 'dur'), and the bridge video's 'bp_splash' (a
splash into a river), 'bp_clang' (a steel sheet pile ringing as it bites), 'bp_pour' (concrete pouring; 'dur'), 'bp_drain'
(a cofferdam draining, a deep gurgle; 'dur') and 'bp_rush' (water rushing back in; 'dur').
The igloo video's 'ig_rasp' (a snow saw stroke; 'dur').
The billboard video's 'bb_crackle' (a wood fire catching; 'dur') and 'bb_car' (a car passing, centred on t; 'dur').
Explainer kinds (voiced videos): 'cut' (a whoosh ending on a hard camera cut; 'len'), 'hit' (a sub boom for the hook
and reveals), 'riser' (ends at t; 'len'), 'pop' (something appearing; 'f0') and 'ding' (an aha moment; 'note').
MUSIC "pluck_bars": "all" plays the bright plucked arp on every bar after the drop (a livelier explainer bed).
MUSIC may also hold "hush": [[t0, t1], ...], stretches where the drums drop out, and "mute": [[t0, t1], ...],
stretches where drums and music fall silent (0.12 s fade out, 0.08 s back in) while the sound effects play on.
"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

import json

SR = 44100
rng = np.random.default_rng(7)


def t_arr(n):
    return np.arange(n) / SR


def env_adsr(n, a=0.01, d=0.1, s=0.7, r=0.2):
    hold = n / SR - a - d - r
    e = np.concatenate([np.linspace(0, 1, max(int(a * SR), 1), endpoint=False),
                        np.linspace(1, s, max(int(d * SR), 1), endpoint=False),
                        np.full(max(int(max(hold, 0) * SR), 0), s),
                        np.linspace(s, 0, max(int(r * SR), 1))])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def lp(x, fc, order=2):
    return sosfilt(butter(order, min(fc, SR * 0.45), 'low', fs=SR, output='sos'), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, 'high', fs=SR, output='sos'), x)


def bp(x, f1, f2, order=2):
    return sosfilt(butter(order, [f1, min(f2, SR * 0.45)], 'band', fs=SR, output='sos'), x)


def add(buf, sig, t0, gain=1.0):
    i = int(round(t0 * SR))
    if i >= len(buf) or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]; i = 0
    j = min(len(buf), i + len(sig))
    buf[i:j] += gain * sig[:j - i]


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def saw(f, n, detune=0.0):
    ph = f * (1 + detune) * t_arr(n)
    return 2 * (ph - np.floor(ph + 0.5))


def tri(f, n):
    return 2 * np.abs(saw(f, n)) - 1


def kick():
    n = int(0.45 * SR); t = t_arr(n)
    f = 52 + 110 * np.exp(-t / 0.035)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.20)
    click = hp(rng.standard_normal(n) * np.exp(-t / 0.004), 1500) * 0.25
    return np.tanh(1.6 * (body + click))


def clap():
    n = int(0.35 * SR); t = t_arr(n)
    e = np.zeros(n)
    for k, off in enumerate([0, 0.011, 0.022]):
        i = int(off * SR); e[i:] += np.exp(-t[:n - i] / (0.012 if k < 2 else 0.11))
    return bp(rng.standard_normal(n) * e, 900, 5200) * 0.9


def hat(open_=False):
    n = int((0.28 if open_ else 0.06) * SR); t = t_arr(n)
    return hp(rng.standard_normal(n), 7000, 4) * np.exp(-t / (0.09 if open_ else 0.014))


def epiano(notes, length):
    n = int(length * SR); t = t_arr(n); out = np.zeros(n)
    for m in notes:
        f = hz(m)
        mod = np.sin(2 * np.pi * f * 2 * t) * 1.2 * np.exp(-t / 0.25)
        out += np.sin(2 * np.pi * f * t + mod) * np.exp(-t / 0.9) + 0.25 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t / 0.15)
    return out * env_adsr(n, 0.004, 0.05, 0.9, 0.08) / max(len(notes), 1)


def pad_synth(notes, length, cutoff=1800):
    n = int(length * SR); out = np.zeros(n)
    for m in notes:
        f = hz(m); out += saw(f, n, -0.004) + saw(f, n, 0.005) + 0.5 * tri(f / 2, n)
    return lp(out, cutoff) * env_adsr(n, 0.35, 0.3, 0.8, 0.6) / (len(notes) * 2.5)


def bass(m, length):
    n = int(length * SR); f = hz(m)
    x = 0.7 * np.sin(2 * np.pi * f * t_arr(n)) + 0.45 * lp(saw(f, n), 900)
    return np.tanh(1.3 * x) * env_adsr(n, 0.005, 0.08, 0.75, 0.05)


def pluck(m, length=0.35):
    n = int(length * SR); t = t_arr(n); f = hz(m)
    return lp((tri(f, n) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * np.exp(-t / 0.10), 5000)


def bell():
    """Original two-note doorbell (ding-dong), sine bells with a soft strike."""
    n = int(1.4 * SR); t = t_arr(n); out = np.zeros(n)
    for m, d in ((79, 0.0), (75, 0.42)):
        i = int(d * SR); tt = t[:n - i]
        f = hz(m)
        out[i:] += (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2.76 * f * tt) * np.exp(-tt / 0.12)) * np.exp(-tt / 0.55)
    return out * 0.5


def rumble(length=0.9):
    """Low rolling rumble (a bed on castors)."""
    n = int(length * SR); t = t_arr(n)
    x = lp(rng.standard_normal(n), 160, 4) * 6.0
    x += 0.4 * np.sin(2 * np.pi * 48 * t) * (1 + 0.3 * np.sin(2 * np.pi * 9 * t))
    e = np.clip(t / 0.08, 0, 1) * np.clip((length - t) / 0.15, 0, 1)
    return np.tanh(1.2 * x) * e


def whoosh(length, up=True):
    n = max(int(length * SR), 64); t = t_arr(n)
    nz = rng.standard_normal(n); out = np.zeros(n); segs = 24
    for k in range(segs):
        a, b = k * n // segs, (k + 1) * n // segs
        frac = k / (segs - 1)
        fc = 400 * (12 ** (frac if up else 1 - frac))
        out[a:b] = bp(nz[a:b], fc * 0.7, fc * 1.6)
    e = (t / length) ** 2 if up else np.exp(-t / (length * 0.4))
    return lp(out, 9000) * e


def thud(f0=70):
    n = int(0.5 * SR); t = t_arr(n)
    f = f0 + 60 * np.exp(-t / 0.03)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.13)
    knock = bp(rng.standard_normal(n), 120, 900) * np.exp(-t / 0.02) * 0.6
    return np.tanh(1.4 * (body + knock))


def tick(f=1200):
    n = int(0.18 * SR); t = t_arr(n)
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.035) + 0.4 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t / 0.02)


def click():
    """Crisp latch click: two short high transients."""
    n = int(0.12 * SR); t = t_arr(n)
    a = hp(rng.standard_normal(n), 2500, 2) * np.exp(-t / 0.0025)
    b = np.zeros(n); i = int(0.018 * SR)
    b[i:] = hp(rng.standard_normal(n - i), 3500, 2) * np.exp(-t[:n - i] / 0.0018) * 0.7
    return (a + b + 0.5 * np.sin(2 * np.pi * 3100 * t) * np.exp(-t / 0.01)) * 0.9


def creak(length=1.7):
    """Slow wooden creak with a soft runner roll underneath (the bookcase section moving by hand)."""
    n = int(length * SR); t = t_arr(n)
    f = 190 + 60 * np.sin(2 * np.pi * 0.7 * t) + 25 * np.sin(2 * np.pi * 2.3 * t)
    ph = np.cumsum(f) / SR
    pulses = (np.sin(2 * np.pi * ph) > 0.92).astype(float)
    body = bp(pulses * (0.6 + 0.4 * rng.random(n)), 300, 2400) * 0.9
    roll = bp(rng.standard_normal(n), 80, 400) * 0.35
    e = np.clip(t / 0.12, 0, 1) * np.clip((length - t) / 0.25, 0, 1)
    return (body + roll) * e


def bs_hiss(length=1.2):
    """Gas-strut hiss (the bedroom-surprises lift bed): a soft airy band of noise that swells, then a short damped puff."""
    n = max(int(length * SR), 64); t = t_arr(n)
    x = bp(rng.standard_normal(n), 2200, 7000) * 0.55 + bp(rng.standard_normal(n), 500, 1400) * 0.25
    e = np.clip(t / 0.06, 0, 1) * (0.55 + 0.45 * np.sin(np.pi * np.clip(t / length, 0, 1))) * np.clip((length - t) / 0.12, 0, 1)
    return x * e


def chime():
    n = int(1.6 * SR); t = t_arr(n); out = np.zeros(n)
    for m, d in [(84, 0.0), (88, 0.05), (91, 0.10), (96, 0.16)]:
        i = int(d * SR); out[i:] += np.sin(2 * np.pi * hz(m) * t[:n - i]) * np.exp(-t[:n - i] / 0.5)
    return out * 0.35 + hp(rng.standard_normal(n), 3000) * np.exp(-t / 0.003) * 0.5


def bonk(f0=190):
    """Dull wooden bonk with a springy wobble (door hitting the bed)."""
    n = int(0.75 * SR); t = t_arr(n)
    f = f0 * (1 + 0.18 * np.exp(-t / 0.05)) * (1 + 0.06 * np.sin(2 * np.pi * 11 * t) * np.exp(-t / 0.25))
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16)
    spring = np.sin(2 * np.pi * np.cumsum(420 + 140 * np.sin(2 * np.pi * 14 * t)) / SR) * np.exp(-t / 0.22) * 0.35
    knock = bp(rng.standard_normal(n), 200, 1400) * np.exp(-t / 0.012) * 0.7
    return np.tanh(1.5 * (body + spring + knock))


def clack(f=880):
    """Dry wooden clack, like puzzle tiles meeting."""
    n = int(0.16 * SR); t = t_arr(n)
    tone = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.018) + 0.5 * np.sin(2 * np.pi * f * 2.6 * t) * np.exp(-t / 0.008)
    nz = bp(rng.standard_normal(n), 1500, 6000) * np.exp(-t / 0.004) * 0.8
    return np.tanh(1.3 * (tone + nz))


def scrape(length=0.6):
    """A long furniture scrape over a wooden floor."""
    n = int(length * SR); t = t_arr(n)
    nz = bp(rng.standard_normal(n), 250, 1600)
    am = 0.65 + 0.35 * np.sin(2 * np.pi * 23 * t) ** 2
    e = np.clip(t / 0.05, 0, 1) * np.clip((length - t) / 0.12, 0, 1)
    return nz * am * e * 0.9


def zip_(length=0.5):
    """Smooth rising zip of a runner, then a soft click."""
    n = int(length * SR); t = t_arr(n)
    nz = rng.standard_normal(n); out = np.zeros(n); segs = 20
    for k in range(segs):
        a, b2 = k * n // segs, (k + 1) * n // segs
        fc = 700 * (5 ** (k / (segs - 1)))
        out[a:b2] = bp(nz[a:b2], fc * 0.8, fc * 1.3)
    e = np.sin(np.pi * np.clip(t / length, 0, 1)) ** 0.7
    return out * e * 0.7


def chime2():
    """Bright two-note chime (where the bonk used to be)."""
    n = int(1.4 * SR); t = t_arr(n); out = np.zeros(n)
    for m, d in [(88, 0.0), (95, 0.12)]:
        i = int(d * SR); tt = t[:n - i]
        out[i:] += (np.sin(2 * np.pi * hz(m) * tt) + 0.3 * np.sin(2 * np.pi * hz(m) * 2 * tt)) * np.exp(-tt / 0.45)
    return out * 0.5


def clunk(f0=52, soft=False):
    """Deep mechanical dock: a low thud plus a short metallic latch."""
    n = int(0.7 * SR); t = t_arr(n)
    body = thud(f0)[:n] if n <= int(0.5 * SR) else np.concatenate([thud(f0), np.zeros(n - int(0.5 * SR))])
    latch = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((410, 0.05), (1130, 0.03), (2380, 0.018)))
    return body * (0.7 if soft else 1.0) + latch * (0.12 if soft else 0.28)


def tink(f=2600):
    n = int(0.35 * SR); t = t_arr(n)
    return sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / d) for a, m, d in ((1.0, 1.0, 0.09), (0.5, 2.76, 0.05), (0.3, 5.4, 0.03)))


def riffle():
    n = int(0.16 * SR); t = t_arr(n); out = np.zeros(n)
    for k in range(7):
        i = int(k * 0.018 * SR)
        m = n - i
        out[i:] += bp(rng.standard_normal(m), 1500, 5000) * np.exp(-t[:m] / 0.012) * (0.6 + 0.4 * (k % 2))
    return out


def bip():
    n = int(0.32 * SR); t = t_arr(n); out = np.zeros(n)
    for k, f in enumerate((1760, 2350)):
        i = int(k * 0.13 * SR); m = min(n - i, int(0.08 * SR))
        out[i:i + m] += np.sin(2 * np.pi * f * t[:m]) * np.clip(t[:m] / 0.004, 0, 1) * np.exp(-t[:m] / 0.05)
    return out


def hum(length):
    """Low motor hum that swells and fades with an eased move."""
    n = int(length * SR); t = t_arr(n); u = t / length
    env = np.sin(np.pi * u) ** 0.8
    f = 58 + 6 * np.sin(np.pi * u)
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.30 * np.sin(3 * ph) + 0.12 * np.sin(5 * ph)
    whine = np.sin(2 * np.pi * np.cumsum(430 + 160 * np.sin(np.pi * u)) / SR) * 0.10
    hiss = bp(rng.standard_normal(n), 300, 1400) * 0.10
    return np.tanh(1.2 * (tone * 0.5 + whine + hiss)) * env


def boing():
    n = int(0.55 * SR); t = t_arr(n)
    f = 180 + 260 * np.exp(-t / 0.12) * (1 + 0.35 * np.sin(2 * np.pi * 14 * t))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18) * np.clip(t / 0.005, 0, 1)


def clink(f=2350.0):
    """Ceramic clink: a few inharmonic partials with fast decay (plates, cups)."""
    n = int(0.45 * SR); t = t_arr(n); out = np.zeros(n)
    for r, a, d in ((1.0, 1.0, 0.09), (2.32, 0.55, 0.05), (3.71, 0.35, 0.03), (5.1, 0.2, 0.02)):
        out += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d)
    return out * 0.6 + hp(rng.standard_normal(n), 4000) * np.exp(-t / 0.002) * 0.4


def ratchet():
    """Ratchet clack-clack-clack (three quick wooden knocks, the last one firmest)."""
    n = int(0.3 * SR); out = np.zeros(n)
    for k, (d, a) in enumerate(((0.0, 0.5), (0.045, 0.6), (0.09, 1.0))):
        i = int(d * SR); m = n - i; t = t_arr(m)
        out[i:] += a * (bp(rng.standard_normal(m), 600, 2600) * np.exp(-t / 0.012) + 0.6 * np.sin(2 * np.pi * 420 * t) * np.exp(-t / 0.03))
    return out


def att_latch():
    """Two-note latch: a bright 'tk', then 0.09 s later a lower woody 'TOK' (the attic video's hidden-bay sound logo)."""
    r = np.random.default_rng(11); n = int(0.30 * SR); t = t_arr(n); out = np.zeros(n)
    out += hp(r.standard_normal(n), 2200, 2) * np.exp(-t / 0.002) * 0.6 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t / 0.008) * 0.5
    i = int(0.09 * SR); tt = t[:n - i]
    tok = (np.sin(2 * np.pi * 420 * tt) * np.exp(-tt / 0.04) + 0.5 * np.sin(2 * np.pi * 1100 * tt) * np.exp(-tt / 0.012)
           + bp(r.standard_normal(n - i), 300, 1800) * np.exp(-tt / 0.006) * 0.4)
    out[i:] += tok * 0.9
    return out * 0.8


def kr_chalk(length=0.22):
    """kids' room: a short chalk scratch on a board, band-passed noise with a fast stroke flutter (two little strokes)."""
    r = np.random.default_rng(23); n = int(length * SR); t = t_arr(n)
    env = np.sin(np.pi * np.clip(t / length, 0, 1)) ** 0.7 * (0.65 + 0.35 * np.sin(2 * np.pi * 31 * t))
    nz = bp(r.standard_normal(n), 1800, 6500, 2)
    return nz * env * 0.55


def hs_rewind(length=0.45):
    """Hillside video: a tape rewind, a fast warbling chirp that rises in pitch (original synthesis)."""
    n = int(length * SR); t = t_arr(n)
    f = 300 + 2600 * (t / length) ** 1.5
    ph_ = 2 * np.pi * np.cumsum(f) / SR
    x = 0.5 * np.sin(ph_) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t)) + 0.35 * bp(rng.standard_normal(n), 900, 5000)
    return x * np.linspace(0.4, 1, n) * np.minimum(1, (length - t) / 0.05)


def hs_drip(note=0):
    """Hillside video: a water drop, a short sine 'bloop' gliding up."""
    n = int(0.16 * SR); t = t_arr(n)
    f0 = 700 + 90 * (note % 5)
    f = f0 * (1 + 1.6 * t / 0.16)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035)


def hs_gush():
    """Hillside video: water out of a pipe, a soft splash of filtered noise with bubbles."""
    n = int(0.45 * SR); t = t_arr(n)
    x = lp(rng.standard_normal(n), 1800) * np.exp(-t / 0.15) * 0.8
    for k in range(4):
        add(x, hs_drip(k) * 0.4, 0.04 + 0.07 * k)
    return x


def bp_splash():
    """Bridge video: a splash into a river, a low plunge, a bright spray and a few drops."""
    n = int(0.6 * SR); t = t_arr(n)
    x = lp(rng.standard_normal(n), 700) * np.exp(-t / 0.10) * 0.9
    x += bp(rng.standard_normal(n), 1500, 7000) * np.exp(-t / 0.06) * 0.5 * np.clip(t / 0.01, 0, 1)
    x += 0.25 * np.sin(2 * np.pi * (90 - 40 * t) * t) * np.exp(-t / 0.08)
    for k in range(3):
        add(x, hs_drip(k + 1) * 0.25, 0.12 + 0.09 * k)
    return x


def bp_clang():
    """Bridge video: a steel sheet pile biting into the riverbed, a deep knock with a short metallic ring."""
    n = int(0.9 * SR); t = t_arr(n)
    x = np.zeros(n)
    for f, g, d in ((142.0, 0.5, 0.25), (318.0, 0.28, 0.18), (527.0, 0.18, 0.12), (1180.0, 0.08, 0.06)):
        x += g * np.sin(2 * np.pi * f * t) * np.exp(-t / d)
    x += 0.5 * lp(rng.standard_normal(n), 400) * np.exp(-t / 0.03)
    return x


def bp_pour(length=0.9):
    """Bridge video: wet concrete pouring, a thick low gloop with slow bubbles."""
    n = int(length * SR); t = t_arr(n)
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 0.6
    x = lp(rng.standard_normal(n), 380) * env * 0.9
    for k in range(int(length * 7)):
        f0 = 120 + 60 * ((k * 37) % 5)
        m = int(0.07 * SR); tt = t_arr(m)
        add(x, 0.25 * np.sin(2 * np.pi * (f0 + 300 * tt) * tt) * np.exp(-tt / 0.03), 0.04 + k / 7.0)
    return x


def bp_drain(length=2.3):
    """Bridge video: a cofferdam draining, a deep gurgle that falls as the water goes."""
    n = int(length * SR); t = t_arr(n)
    env = np.clip(t / 0.25, 0, 1) * np.clip((length - t) / 0.5, 0, 1)
    x = (lp(rng.standard_normal(n), 260) * (1 - 0.4 * t / length) + 0.4 * lp(rng.standard_normal(n), 140) * t / length) * env * 1.1
    for k in range(int(length * 9)):
        f0 = 160 + 50 * ((k * 13) % 4) - 40 * k / (length * 9)
        m = int(0.06 * SR); tt = t_arr(m)
        add(x, 0.18 * np.sin(2 * np.pi * (f0 + 500 * tt) * tt) * np.exp(-tt / 0.025), 0.05 + k / 9.0)
    return x


def bp_rush(length=2.8):
    """Bridge video: water rushing back in, a broad swell of filtered noise."""
    n = int(length * SR); t = t_arr(n)
    env = np.clip(t / 0.35, 0, 1) ** 1.5 * np.clip((length - t) / 1.2, 0, 1)
    x = (bp(rng.standard_normal(n), 200, 2200) * 0.8 + 0.3 * hp(rng.standard_normal(n), 3500)) * env
    x += 0.4 * lp(rng.standard_normal(n), 150) * env
    return x


def hs_rain(length=1.3):
    """Hillside video: light rain, band-passed patter."""
    n = int(length * SR)
    x = bp(rng.standard_normal(n), 2500, 9000) * 0.25
    for i in rng.integers(0, n - 2000, int(length * 40)):
        x[i:i + 300] += 0.3 * rng.standard_normal(300) * np.exp(-np.arange(300) / 60)
    env = np.minimum(1, np.minimum(t_arr(n) / 0.2, (length - t_arr(n)) / 0.3))
    return x * env


def ex_cut(length=0.22):
    """Explainer camera cut: an airy whoosh that ends on the cut, plus a soft low tap on it."""
    w = whoosh(length, up=True); t = t_arr(int(0.09 * SR))
    tap = np.sin(2 * np.pi * (95 - 40 * t / 0.09) * t) * np.exp(-t / 0.025)
    out = np.zeros(len(w) + len(tap)); out[:len(w)] += w * 0.9; out[len(w):] += tap * 0.5
    return out, length


def ex_hit():
    """A reveal or hook hit: a sub boom falling 62 to 38 Hz, a noise crack and a long airy tail."""
    n = int(1.6 * SR); t = t_arr(n)
    f = 38 + 24 * np.exp(-t / 0.12); boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.45)
    crack = lp(rng.standard_normal(n), 5000) * np.exp(-t / 0.03) * 0.5
    tail = bp(rng.standard_normal(n), 300, 3000) * np.exp(-t / 0.5) * 0.12
    return np.tanh(1.4 * (boom + crack + tail))


def ex_riser(length=1.4):
    """A riser ending at its event time: a rising whoosh plus a rising detuned tone."""
    n = int(length * SR); t = t_arr(n); f = 220 * 4 ** (t / length)
    tone = (np.sin(2 * np.pi * np.cumsum(f) / SR) + np.sin(2 * np.pi * np.cumsum(f * 1.007) / SR)) * 0.5
    return (whoosh(length, up=True) + 0.25 * tone * (t / length) ** 2) * 0.8


def ex_pop(f0=320):
    """Something appearing: a round bubbly pop, pitch rising about 1.5 octaves in 70 ms."""
    n = int(0.12 * SR); t = t_arr(n); f = f0 * 2.8 ** np.clip(t / 0.07, 0, 1)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035) * (1 - np.exp(-t / 0.002))


def ex_ding(note=84):
    """An 'aha' ding: a bright bell partial pair."""
    n = int(1.2 * SR); t = t_arr(n); f = hz(note)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / 0.35) * (1 - np.exp(-t / 0.003))


def reverb(x, secs=1.6, mix=0.18):
    n = int(secs * SR); t = t_arr(n)
    ir = lp(rng.standard_normal(n) * np.exp(-t / (secs / 5.5)), 6000)
    ir /= np.sqrt(np.sum(ir ** 2))
    return x * (1 - mix) + fftconvolve(x, ir)[:len(x)] * mix * 1.6


def default_sfx(e):
    m = e.get('motion')
    if m == 'cut':
        return dict(kind='swish', gain=0.25)
    if m == 'none':
        return dict(kind='chime', gain=0.55) if e.get('tgt') else dict(kind='none')
    if e.get('dur', 0) >= 0.4:
        return dict(kind='thud', gain=0.6, f0=70, whoosh=0.45)
    return dict(kind='tick', gain=0.35, freq=1300)


def build(cfg, sfx_only=False):
    bpm, dur = cfg.BPM, cfg.DUR
    beat = 60.0 / bpm; bar = 4 * beat
    N = int(SR * (dur + 0.5))
    M = getattr(cfg, 'MUSIC', {}) or {}
    events = sorted(cfg.EVENTS, key=lambda e: e['land'])
    first_land = min([e['land'] for e in events if e.get('motion') not in ('cut',)] or [0.0])
    drop_at = M.get('drop_at', None)
    drop_at = first_land if drop_at is None else drop_at
    drop_bar = int(round(drop_at / bar))
    chords = M.get('chords', [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]])
    roots = M.get('roots', [41, 40, 38, 36])
    drums = np.zeros(N); music = np.zeros(N); sfx = np.zeros(N); duck = np.ones(N); dip = np.ones(N)
    nbars = int(np.ceil(dur / bar))
    for b in range(nbars):
        t0 = b * bar
        ch = chords[b % len(chords)]
        last = b == nbars - 1
        intro = b < drop_bar
        add(music, pad_synth([m + 12 for m in ch], bar + 0.6 if not last else 2.6, cutoff=900 if intro else 1900), t0,
            0.72 * (0.55 if intro else 0.8))
        if not intro and not last:
            for k in range(4):
                add(music, epiano([m + 12 for m in ch], 0.32), t0 + k * beat + beat / 2, 0.40)
            for k in range(8):
                add(music, bass(roots[b % len(roots)] + (12 if k % 2 else 0), beat / 2 * 0.9), t0 + k * beat / 2, 0.36)
        if last:
            add(music, epiano([m + 12 for m in ch], 2.2), t0, 0.6)
            add(music, bass(roots[b % len(roots)], 1.6), t0, 0.6)
        for k in range(4):
            tb = t0 + k * beat
            if not intro and not last:
                add(drums, kick(), tb, 0.85)
                i = int(tb * SR); j = min(N, i + int(0.22 * SR))
                duck[i:j] = np.minimum(duck[i:j], 0.45 + 0.55 * np.linspace(0, 1, j - i) ** 0.6)
                if k in (1, 3):
                    add(drums, clap(), tb, 0.38)
            for hh in range(2):
                th = tb + hh * beat / 2
                if intro and hh == 1:
                    add(drums, hp(hat(), 9000), th, 0.07)
                elif not intro and not last:
                    add(drums, hat(open_=(k == 3 and hh == 1)), th, 0.11 if hh == 1 else 0.055)
        if last:
            add(drums, kick(), t0, 0.9)
    arp = [72, 76, 79, 84, 79, 76]
    pb = M.get('pluck_bars', [])
    if pb == 'all':                            # explainer bed: the plucked arp on every bar after the drop
        pb = [b for b in range(drop_bar, nbars - 1)]
    for b in pb:
        for k in range(8):
            add(music, pluck(arp[k % len(arp)]), b * bar + k * beat / 2 + beat / 4, 0.11)
    if M.get('riser', True) and drop_at > 0.5:
        add(sfx, whoosh(min(1.6, drop_at)), drop_at - min(1.6, drop_at), 0.28)
    for e in events:
        s = dict(default_sfx(e)); s.update(e.get('sfx', {}))
        t = e['land']; k = s.get('kind', 'none'); g = s.get('gain', 0.5)
        if s.get('whoosh'):
            add(sfx, whoosh(s['whoosh']), t - s['whoosh'], s.get('whoosh_gain', 0.22 * g / 0.8))
        if k == 'thud':
            add(sfx, thud(s.get('f0', 70)), t, g)
        elif k == 'tick':
            add(sfx, tick(s.get('freq', 1300)), t, g)
        elif k == 'clink':
            add(sfx, clink(), t, g)
        elif k == 'ratchet':                   # three quick wooden knocks (a table or rail locking out)
            add(sfx, ratchet(), t - 0.09, g)
        elif k == 'chime':
            add(sfx, chime(), t, g)
            add(sfx, whoosh(1.2, up=False), t, 0.10)
        elif k == 'swish':
            add(sfx, whoosh(0.3, up=True), t - 0.3, g)
        elif k == 'bonk':
            add(sfx, bonk(s.get('f0', 190)), t, g)
        elif k == 'clack':
            add(sfx, clack(s.get('freq', 880)), t, g)
        elif k == 'scrape':
            add(sfx, scrape(s.get('len', 0.6)), t, g)
        elif k == 'zip':
            add(sfx, zip_(s.get('len', 0.5)), t, g)
            add(sfx, clack(1500), t + s.get('len', 0.5), g * 0.5)
        elif k == 'chime2':
            add(sfx, chime2(), t, g)
        elif k == 'clunk':
            add(sfx, clunk(s.get('f0', 52), s.get('soft', False)), t, g)
        elif k == 'tink':
            add(sfx, tink(s.get('freq', 2600)), t, g)
        elif k == 'riffle':
            add(sfx, riffle(), t - 0.08, g)
        elif k == 'bip':
            add(sfx, bip(), t, g)
        elif k == 'boing':
            add(sfx, boing(), t, g)
        elif k == 'hum':
            L = s.get('length', 2.0)
            add(sfx, hum(L), t, g)
            i0, i1 = int(t * SR), min(N, int((t + L) * SR))
            if i1 > i0:
                dip.__setitem__(slice(i0, i1), np.minimum(dip[i0:i1], 10 ** (-4.5 / 20) + (1 - 10 ** (-4.5 / 20)) * (1 - np.sin(np.pi * np.linspace(0, 1, i1 - i0)) ** 0.5)))
        elif k == 'pip':                       # baby-sized items: a higher, softer tick
            add(sfx, tick(s.get('freq', 2400)), t, g)
        elif k == 'bwomp':                     # two-note falling "bwomp"
            add(sfx, lp(bass(50, 0.16), 1400), t, g)
            add(sfx, lp(bass(43, 0.30), 1100), t + 0.15, g)
        elif k == 'roll':                      # a plain soft roll (castors) ending as the piece parks
            n = int(0.45 * SR)
            add(sfx, lp(rng.standard_normal(n), 260) * np.linspace(0.2, 1, n) * np.exp(-np.linspace(0, 1, n) * 0.5), t - 0.45, g)
        elif k == 'pluck':
            add(sfx, pluck(s.get('note', 72), 0.9), t, g)
            add(sfx, pluck(s.get('note', 72) + 12, 0.5), t, 0.5 * g)
        elif k == 'bell':
            add(sfx, bell(), t, g)
        elif k == 'rumble':
            add(sfx, rumble(s.get('len', 0.9)), t - s.get('len', 0.9), g)
        elif k == 'clank':
            add(sfx, thud(95), t, g * 0.6)
            add(sfx, tick(2300) + 0.6 * tick(3400), t, g * 0.7)
        elif k == 'click':
            add(sfx, click(), t, g)
        elif k == 'creak':
            add(sfx, creak(s.get('dur', 1.7)), t, g)
        elif k == 'bs_hiss':                   # gas strut (event key 'dur' = seconds, starting at t)
            add(sfx, bs_hiss(s.get('dur', 1.2)), t, g)
        elif k == 'att_latch':
            add(sfx, att_latch(), t, g)
        elif k == 'kr_chalk':                  # kids' room: chalk scratch (event key 'dur' = seconds)
            add(sfx, kr_chalk(s.get('dur', 0.22)), t, g)
        elif k == 'pluck_step':
            add(sfx, pluck(s.get('note', 72), 0.4), t, g)
            add(sfx, whoosh(0.12, up=True), t - 0.12, g * 0.25)
        elif k == 'fr_latch':                  # the fridge door's magnetic latch: a "tk-CLUNK"
            add(sfx, tick(1900), t - 0.09, g * 0.6)
            add(sfx, clack(620), t, g)
            add(sfx, thud(85), t, g * 0.35)
        elif k == 'kw_crack':                  # plaster cracking: a sharp snap, a run of small splits, a low knock
            x = np.zeros(int(0.5 * SR))
            for dt_, gg in ((0.0, 1.0), (0.035, 0.55), (0.07, 0.7), (0.12, 0.45), (0.19, 0.35), (0.27, 0.25)):
                n = int(0.03 * SR); i0 = int(dt_ * SR)
                x[i0:i0 + n] += gg * hp(rng.standard_normal(n), 1400, 2) * np.exp(-t_arr(n) / 0.004)
            add(sfx, x, t, g)
            add(sfx, thud(60), t, g * 0.45)
        elif k == 'tr_rewind':                 # tree video: a tape rewind, a falling squeal over a reversed whoosh ('dur')
            L = s.get('dur', 0.55); n = int(L * SR); tt_ = t_arr(n)
            f = 2400 * np.exp(-tt_ / L * 1.6) + 300
            ph_ = 2 * np.pi * np.cumsum(f) / SR
            x = (0.35 * np.sin(ph_) + 0.25 * np.sin(2.01 * ph_)) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.7
            x += 0.6 * bp(rng.standard_normal(n), 600, 5000) * np.linspace(1, 0.2, n) ** 0.5 * np.sin(np.pi * np.linspace(0, 1, n))
            add(sfx, x, t, g)
        elif k == 'tr_drill':                  # tree video: a screw pile spinning in ('dur'), a rising buzz
            L = s.get('dur', 0.32); n = int(L * SR); tt_ = t_arr(n)
            f = 110 + 90 * tt_ / L
            ph_ = 2 * np.pi * np.cumsum(f) / SR
            x = np.sign(np.sin(ph_)) * 0.25 + 0.5 * lp(rng.standard_normal(n), 900)
            x = lp(x, 1800) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.6
            add(sfx, x, t, g)
        elif k == 'tr_wind':                   # tree video: a gust through leaves ('dur'): filtered noise with a slow swell
            L = s.get('dur', 1.8); n = int(L * SR)
            env_ = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6
            x = bp(rng.standard_normal(n), 300, 2600) * env_ + 0.35 * hp(rng.standard_normal(n), 4000) * env_ ** 2
            add(sfx, x, t, g)
        elif k == 'fr_crunch':                 # a cookie bite: three short band-passed noise bursts
            n = int(0.05 * SR)
            x = np.zeros(int(0.2 * SR))
            for dt_, gg in ((0.0, 1.0), (0.055, 0.8), (0.12, 0.6)):
                i0 = int(dt_ * SR)
                x[i0:i0 + n] += gg * bp(rng.standard_normal(n), 1800, 6000) * np.exp(-t_arr(n) / 0.012)
            if s.get('muffle'):
                x = lp(x, 900) * 2.0
            add(sfx, x, t, g)
        elif k == 'sd_crunch':                 # snow-door cabin: a footstep in deep snow, a soft packed crunch
            n = int(0.16 * SR)
            x = np.zeros(n)
            for dt_, gg in ((0.0, 0.6), (0.025, 1.0), (0.06, 0.7), (0.10, 0.35)):
                m_ = int(0.05 * SR); i0 = int(dt_ * SR)
                x[i0:i0 + m_] += gg * bp(rng.standard_normal(m_), 700, 3200) * np.exp(-t_arr(m_) / 0.018)
            x += 0.5 * lp(rng.standard_normal(n), 320) * np.exp(-t_arr(n) / 0.05)
            add(sfx, x, t, g)
        elif k == 'ig_rasp':                   # igloo video: a snow saw stroke, a toothy filtered-noise rasp ('dur')
            n = int(s.get('dur', 0.3) * SR)
            tt_ = t_arr(n)
            teeth = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 62 * tt_ + 3 * np.sin(2 * np.pi * 5 * tt_)))
            x = bp(rng.standard_normal(n), 1100, 5200) * teeth * np.sin(np.pi * np.clip(tt_ / (n / SR), 0, 1)) ** 0.8
            x += 0.35 * lp(rng.standard_normal(n), 400) * np.sin(np.pi * np.clip(tt_ / (n / SR), 0, 1))
            add(sfx, x, t, g)
        elif k == 'bb_crackle':                # billboard cabin: a wood fire catching, soft pops and crackles ('dur')
            L = s.get('dur', 1.2); n = int(L * SR)
            x = 0.10 * lp(rng.standard_normal(n), 700) * np.clip(t_arr(n) / 0.25, 0, 1) * np.clip((L - t_arr(n)) / 0.4, 0, 1)
            for i0 in np.sort(rng.integers(0, max(1, n - 800), int(L * 26))):
                m_ = int(rng.integers(120, 420))
                x[i0:i0 + m_] += rng.uniform(0.2, 0.8) * bp(rng.standard_normal(m_), 1200, 6000) * np.exp(-np.arange(m_) / (m_ / 5))
            add(sfx, x, t, g)
        elif k == 'bb_car':                    # billboard cabin: a car passing, a swelling tyre hiss and engine hum centred on t ('dur')
            L = s.get('dur', 1.2); n = int(L * SR); tt_ = t_arr(n)
            env = np.exp(-((tt_ - L / 2) / (L / 4.5)) ** 2)
            f = 95 * (1.06 - 0.12 * np.tanh((tt_ - L / 2) / (L / 6)))
            hum_ = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.4 * np.sin(4 * np.pi * np.cumsum(f) / SR)
            x = (0.7 * bp(rng.standard_normal(n), 300, 3200) + 0.25 * lp(hum_, 600)) * env
            add(sfx, x, t - L / 2, g)
        elif k == 'cut':                       # explainer: a whoosh ending on a hard camera cut at t
            w, L = ex_cut(s.get('len', 0.22)); add(sfx, w, t - L, g)
        elif k == 'hit':                       # explainer: the hook or reveal boom at t
            add(sfx, ex_hit(), t, g)
        elif k == 'riser':                     # explainer: a riser that ends at t ('len' seconds long)
            L = s.get('len', 1.4); add(sfx, ex_riser(L), t - L, g)
        elif k == 'pop':                       # explainer: something appearing ('f0' pitch, default 320 Hz)
            add(sfx, ex_pop(s.get('f0', 320)), t, g)
        elif k == 'ding':                      # explainer: an 'aha' ding ('note' = MIDI, default 84)
            add(sfx, ex_ding(s.get('note', 84)), t, g)
        elif k == 'bp_splash':                 # bridge video: a splash into the river
            add(sfx, bp_splash(), t - 0.01, g)
        elif k == 'bp_clang':                  # bridge video: a sheet pile biting in
            add(sfx, bp_clang(), t, g)
        elif k == 'bp_pour':                   # bridge video: concrete pouring ('dur')
            add(sfx, bp_pour(s.get('dur', 0.9)), t, g)
        elif k == 'bp_drain':                  # bridge video: the cofferdam draining ('dur')
            add(sfx, bp_drain(s.get('dur', 2.3)), t, g)
        elif k == 'bp_rush':                   # bridge video: water rushing back ('dur')
            add(sfx, bp_rush(s.get('dur', 2.8)), t, g)
        elif k == 'hs_rewind':                 # hillside: tape rewind (event key 'dur')
            add(sfx, hs_rewind(s.get('dur', 0.45)), t, g)
        elif k == 'hs_drip':                   # hillside: a water drop (event key 'note')
            add(sfx, hs_drip(s.get('note', 0)), t, g)
        elif k == 'hs_gush':                   # hillside: water out of the drain pipe
            add(sfx, hs_gush(), t, g)
        elif k == 'hs_rain':                   # hillside: light rain (event key 'dur')
            add(sfx, hs_rain(s.get('dur', 1.3)), t, g)
    for h0, h1 in M.get('hush', []):
        i0, i1 = int(h0 * SR), int(h1 * SR)
        drums[i0:i1] *= np.linspace(1, 0, max(i1 - i0, 1)) ** 4
    mute = np.ones(N)                          # "mute": [[t0, t1], ...] silences drums and music (not the sfx)
    for m0, m1 in M.get('mute', []):
        i0, i1 = int(m0 * SR), min(N, int(m1 * SR)); a, r = int(0.12 * SR), int(0.08 * SR)
        mute[i0:i1] = 0.0
        mute[i0:i0 + a] = np.linspace(1, 0, a); mute[i1:min(N, i1 + r)] = np.linspace(0, 1, min(N, i1 + r) - i1)
    if sfx_only:
        mix = 0.8 * reverb(sfx, 1.0, 0.12)
    else:
        mix = (drums * 0.9 + reverb(music * duck, 1.8, 0.22)) * dip * mute + 0.8 * reverb(sfx, 1.0, 0.12)
    mix = hp(mix, 28)
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    tt = t_arr(N)
    mix *= np.clip(tt / 0.15, 0, 1) * np.clip((dur + 0.4 - tt) / 0.9, 0, 1)
    mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
    return mix[: int(SR * dur)]


def write_wav(path, x):
    st = np.stack([x, x], 1)
    d = int(0.009 * SR); st[d:, 1] = 0.85 * x[:-d] + 0.15 * x[d:]
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())


class Cfg:
    pass


def load_cfg(workdir, bpm=None):
    j = json.load(open(os.path.join(workdir, 'frames.json')))
    over = {}
    p = os.path.join(workdir, 'music.json')
    if os.path.exists(p):
        over = json.load(open(p))
    cfg = Cfg()
    cfg.BPM = float(bpm or over.get('bpm', 126.0))
    cfg.DUR = j['dur']
    cfg.MUSIC = over.get('MUSIC', dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                        roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False))
    cfg.EVENTS = []
    for i, e in enumerate(j['events']):
        a = e.get('strength', 0.5); k = e.get('kind', 'tick')
        if k == 'thud':
            sfx = dict(kind='thud', gain=0.30 + 0.5 * a, f0=58 + 45 * (1 - a))
        elif k == 'swish':
            sfx = dict(kind='swish', gain=0.35)
        elif k == 'chime':
            sfx = dict(kind='chime', gain=0.5)
        elif k == 'none':
            sfx = dict(kind='none')
        elif k == 'bonk':
            sfx = dict(kind='bonk', gain=0.45 + 0.4 * a)
        elif k == 'clack':
            sfx = dict(kind='clack', gain=0.25 + 0.4 * a, freq=760 + 90 * (i % 5))
        elif k == 'scrape':
            sfx = dict(kind='scrape', gain=0.3 + 0.3 * a, len=e.get('len', 0.6))
        elif k == 'zip':
            sfx = dict(kind='zip', gain=0.35 + 0.3 * a, len=e.get('len', 0.5))
        elif k == 'chime2':
            sfx = dict(kind='chime2', gain=0.4 + 0.3 * a)
        elif k == 'clunk':
            sfx = dict(kind='clunk', gain=0.45 + 0.45 * a, f0=50, soft=a < 0.6)
        elif k == 'deep':
            sfx = dict(kind='thud', gain=1.0, f0=42, whoosh=0.0)
        elif k == 'tink':
            sfx = dict(kind='tink', gain=0.30, freq=2500 + 160 * (i % 4))
        elif k == 'riffle':
            sfx = dict(kind='riffle', gain=0.30)
        elif k == 'bip':
            sfx = dict(kind='bip', gain=0.30)
        elif k == 'boing':
            sfx = dict(kind='boing', gain=0.42)
        elif k == 'hum':
            sfx = dict(kind='hum', gain=0.55, length=e.get('dur', 2.0))
        elif k == 'pip':
            sfx = dict(kind='pip', gain=0.16 + 0.16 * a, freq=2200 + 160 * (i % 5))
        elif k == 'bwomp':
            sfx = dict(kind='bwomp', gain=0.55)
        elif k == 'roll':
            sfx = dict(kind='roll', gain=0.5)
        elif k == 'clink':
            sfx = dict(kind='clink', gain=0.20 + 0.25 * a)
        elif k == 'ratchet':
            sfx = dict(kind='ratchet', gain=0.45 + 0.3 * a)
        elif k == 'pluck':
            sfx = dict(kind='pluck', gain=0.35 + 0.4 * a, note=e.get('note', 72))
        elif k == 'bell':
            sfx = dict(kind='bell', gain=0.3 + 0.5 * a)
        elif k == 'rumble':
            sfx = dict(kind='rumble', gain=0.3 + 0.5 * a, len=e.get('len', 0.9))
        elif k == 'clank':
            sfx = dict(kind='clank', gain=0.3 + 0.5 * a)
        elif k == 'click':
            sfx = dict(kind='click', gain=0.45 + 0.4 * a)
        elif k == 'creak':
            sfx = dict(kind='creak', gain=0.35 + 0.3 * a, dur=e.get('dur', 1.7))
        elif k == 'bs_hiss':
            sfx = dict(kind='bs_hiss', gain=0.30 + 0.3 * a, dur=e.get('dur', 1.2))
        elif k == 'att_latch':
            sfx = dict(kind='att_latch', gain=0.40 + 0.35 * a)
        elif k == 'fr_latch':
            sfx = dict(kind='fr_latch', gain=0.45 + 0.35 * a)
        elif k == 'kw_crack':
            sfx = dict(kind='kw_crack', gain=0.45 + 0.4 * a)
        elif k == 'tr_rewind':
            sfx = dict(kind='tr_rewind', gain=0.35 + 0.35 * a, dur=e.get('dur', 0.55))
        elif k == 'tr_drill':
            sfx = dict(kind='tr_drill', gain=0.25 + 0.3 * a, dur=e.get('dur', 0.32))
        elif k == 'tr_wind':
            sfx = dict(kind='tr_wind', gain=0.30 + 0.4 * a, dur=e.get('dur', 1.8))
        elif k == 'fr_crunch':
            sfx = dict(kind='fr_crunch', gain=0.35 + 0.3 * a, muffle=e.get('muffle', False))
        elif k == 'sd_crunch':
            sfx = dict(kind='sd_crunch', gain=0.30 + 0.3 * a)
        elif k in ('bb_crackle', 'bb_car'):
            sfx = dict(kind=k, gain=0.25 + 0.35 * a, dur=e.get('dur', 1.2))
        elif k == 'ig_rasp':
            sfx = dict(kind='ig_rasp', gain=0.30 + 0.35 * a, dur=e.get('dur', 0.3))
        elif k == 'kr_chalk':
            sfx = dict(kind='kr_chalk', gain=0.30 + 0.3 * a, dur=e.get('dur', 0.22))
        elif k in ('bp_splash', 'bp_clang'):
            sfx = dict(kind=k, gain=0.25 + 0.5 * a)
        elif k in ('bp_pour', 'bp_drain', 'bp_rush'):
            sfx = dict(kind=k, gain=0.25 + 0.4 * a, dur=e.get('dur', {'bp_pour': 0.9, 'bp_drain': 2.3, 'bp_rush': 2.8}[k]))
        elif k in ('hs_rewind', 'hs_rain'):
            sfx = dict(kind=k, gain=0.35 + 0.35 * a, dur=e.get('dur', 0.45 if k == 'hs_rewind' else 1.3))
        elif k == 'hs_drip':
            sfx = dict(kind=k, gain=0.25 + 0.3 * a, note=e.get('note', 0))
        elif k == 'hs_gush':
            sfx = dict(kind=k, gain=0.3 + 0.3 * a)
        elif k in ('cut', 'riser'):
            sfx = dict(kind=k, gain=0.22 + 0.3 * a if k == 'cut' else 0.3 + 0.3 * a, len=e.get('len', 0.22 if k == 'cut' else 1.4))
        elif k == 'hit':
            sfx = dict(kind=k, gain=0.45 + 0.45 * a)
        elif k == 'pop':
            sfx = dict(kind=k, gain=0.25 + 0.35 * a, f0=e.get('f0', 300 + 25 * (i % 6)))
        elif k == 'ding':
            sfx = dict(kind=k, gain=0.25 + 0.3 * a, note=e.get('note', 84))
        elif k == 'pluck_step':
            scale = [0, 2, 4, 7, 9]
            nt = int(e.get('note', 0))
            sfx = dict(kind='pluck_step', gain=0.30 + 0.2 * a, note=74 + 12 * (nt // 5) + scale[nt % 5])
        else:
            sfx = dict(kind='tick', gain=0.26 + 0.25 * a, freq=980 + 140 * (i % 6))
        if 'f0' in e:                                    # per-event pitch override (e.g. wooden clacks)
            sfx['f0'] = e['f0']
        cfg.EVENTS.append(dict(name=e['name'], land=e['t'], dur=0.2, motion='drop', sfx=sfx))
    return cfg


def main():
    workdir = sys.argv[1]
    cfg = load_cfg(workdir, sys.argv[2] if len(sys.argv) > 2 else None)
    write_wav(os.path.join(workdir, 'music.wav'), build(cfg))
    write_wav(os.path.join(workdir, 'sfx_only.wav'), build(cfg, sfx_only=True))
    print('wrote', os.path.join(workdir, 'music.wav'), 'and sfx_only.wav')


if __name__ == '__main__':
    main()
