#!/usr/bin/env python3
"""hh_metrics' own sampling (0.2 s, its grid): list the runs where the change stays under 4 (near-still) and the
per-0.2 s change around the start. usage: stills.py <video.mp4>"""
import importlib.util, os, sys
spec = importlib.util.spec_from_file_location('hh', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'research', 'hh_metrics.py'))
hh = importlib.util.module_from_spec(spec); spec.loader.exec_module(hh)
S = hh.samples(hh.frames(sys.argv[1]))
print('first 2 s df:', ' '.join(f"{s['df']:.1f}" for s in S[:11]))
run, t0 = 0, None
for s in S[1:]:
    if s['df'] < 4:
        run += 1; t0 = t0 if t0 is not None else s['t']
    else:
        if run * hh.STEP >= 1.0:
            print(f'near-still {t0 - hh.STEP:.1f}-{s["t"] - hh.STEP:.1f} s ({run * hh.STEP:.1f} s)')
        run, t0 = 0, None
low = [f"{s['t']:.1f}" for s in S[1:] if s['df'] < 6]
print('df<6 at:', ' '.join(low))
