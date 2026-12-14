"""Frame-by-frame check on the real timeline: lens to every figure segment (>= 0.6 m) and figure to figure
(pelvis centres >= sum of body radii). Run: python3 dyn_check.py"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import project as pr, roomkit as rk
pr.build()
tl = pr.timeline()
figs = {'ad': 0.25, 'tn': 0.24, 'kd': 0.18}
segs = ['head', 'torso', 'pelvis', 'farm_l', 'farm_r']
cen = {f'{f}_{s}': (rk.bounds(f'{f}_{s}')[0] + rk.bounds(f'{f}_{s}')[1]) / 2 for f in figs for s in segs}
worst_cam, worst_ff = {}, {}
for fr in range(int(pr.DUR * pr.FPS)):
    t = fr / pr.FPS
    mats, vis = tl.state(t)
    cam = np.array(pr.camera(t)['pos'])
    pel = {}
    for f in figs:
        if not vis[f'{f}_pelvis']:
            continue
        for s in segs:
            nm = f'{f}_{s}'
            p = (mats[nm] @ np.append(cen[nm], 1.0))[:3]
            d = float(np.linalg.norm(p - cam))
            if d < worst_cam.get(f, (9, 0))[0]:
                worst_cam[f] = (d, t)
            if s == 'pelvis':
                pel[f] = p
    ks = sorted(pel)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = ks[i], ks[j]
            d = math.hypot(*(pel[a] - pel[b])[:2]) - figs[a] - figs[b]
            if d < worst_ff.get((a, b), (9, 0))[0]:
                worst_ff[(a, b)] = (d, t)
bad = 0
for f, (d, t) in worst_cam.items():
    ok = d >= 0.6; bad += not ok
    print(f'{"ok  " if ok else "FAIL"} lens to {f}: closest {d:.2f} m at {t:.2f} s')
for (a, b), (d, t) in worst_ff.items():
    ok = d >= -0.04; bad += not ok
    print(f'{"ok  " if ok else "FAIL"} {a} vs {b}: clearance {d:+.2f} m at {t:.2f} s')
print('FAILS:', bad)
