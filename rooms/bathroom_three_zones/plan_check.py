"""Top-view clearance check for PLAN.md: moving parts' swept areas against fixtures, figures and cameras.
Run: python3 plan_check.py  (prints every pair and its clearance in metres; any negative clearance is a FAIL)."""
import math

W, D = 2.80, 3.40
C, R = (1.40, 1.75), 0.30                          # tower centre, radius (turns in place: sweep = its own disc)
# boxes (x0, y0, x1, y1)
FIX = {
    'spine': (1.32, 2.07, 1.48, 3.40),
    'vanity_S': (0.00, 0.15, 0.48, 1.55),
    'shower_glass': (0.00, 2.49, 0.80, 2.51),
    'shower_tray': (0.00, 2.50, 1.32, 3.40),
    'wc_pan': (2.07, 2.70, 2.43, 3.20),
    'wc_frame': (1.95, 3.20, 2.55, 3.40),
    'basin_NE': (2.36, 1.95, 2.80, 2.55),
    'hamper': (2.40, 1.20, 2.75, 1.55),
    'rug': (0.70, 0.35, 2.10, 1.30),
}
# swept areas of moving parts
DOOR_W = (0.02, 1.687, 1.20, 1.749)                # three 18 mm leaves, 4 mm gaps, reach the west jamb at x 0.02
DOOR_E = (1.60, 1.751, 2.78, 1.813)
ENTRY = ('arc', (2.50, 0.00), 0.80, 0, 90)          # hinge, radius, swings into the room (quadrant x 1.70-2.50, y 0-0.80)
STEP = (0.48, 1.02, 0.80, 1.38)                     # toe-kick step pulled out (top 0.14)
# figures at rest (x, y, body radius)
FIG = {'teen_NW': (0.66, 2.15, 0.24), 'adult_NE': (2.06, 2.25, 0.25), 'child_S': (0.64, 1.20, 0.18),
       'adult_button': (1.60, 1.15, 0.25)}
# walk paths (polyline), body radius
PATHS = {'teen': ([(1.80, -0.46), (1.45, 0.55), (1.05, 1.25), (0.82, 1.60), (0.66, 2.15)], 0.24, (8.42, 10.15)),
         'child': ([(2.05, -0.12), (1.40, 0.42), (0.80, 0.80), (0.64, 1.20)], 0.18, (8.36, 9.85)),
         'adult_in': ([(2.32, -0.50), (2.08, 0.35), (1.78, 0.85), (1.60, 1.15)], 0.25, (8.55, 9.70)),
         'adult_ne': ([(1.60, 1.15), (2.05, 1.40), (2.06, 2.25)], 0.25, (10.62, 11.38))}
CAMS = {'F1': (1.40, 0.16, 2.35), 'S1_end': (1.00, 0.16, 2.35), 'S10_start': (1.81, 0.16, 2.35), 'S5_rush': (2.35, 1.45, 2.32),
        'S7_NW': (1.22, 2.34, 2.10), 'S8_S': (1.50, 0.86, 1.45), 'S9_NE': (1.65, 2.95, 2.30), 'S2_tower': (2.68, 1.28, 1.55),
        'S4_NE': (1.85, 1.40, 1.55), 'S6_start': (1.40, 0.30, 2.30)}


def box_gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    if dx == 0 and dy == 0:            # overlap: negative depth
        return -min(a[2] - b[0], b[2] - a[0], a[3] - b[1], b[3] - a[1])
    return math.hypot(dx, dy)


def pt_box(p, b):
    dx = max(b[0] - p[0], 0, p[0] - b[2]); dy = max(b[1] - p[1], 0, p[1] - b[3])
    return math.hypot(dx, dy)


def disc_box(c, r, b):
    return pt_box(c, b) - r


def seg_pts(poly, n=40):
    for (a, b) in zip(poly, poly[1:]):
        for k in range(n + 1):
            u = k / n
            yield (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


fails = 0


def rep(name, v, need=0.0):
    global fails
    ok = v >= need
    fails += 0 if ok else 1
    print(f'{"ok  " if ok else "FAIL"} {name:44s} {v:+.3f} m (need >= {need:.2f})')


print('--- tower disc (r 0.30) against fixtures')
for k, b in FIX.items():
    rep(f'tower vs {k}', disc_box(C, R, b), 0.01)
print('--- doors (swept bands) against fixtures')
for dn, d in (('door_W', DOOR_W), ('door_E', DOOR_E)):
    for k, b in FIX.items():
        if k == 'spine':
            continue
        rep(f'{dn} vs {k}', box_gap(d, b), 0.05 if k != 'rug' else 0.0)
    rep(f'{dn} vs step (out)', box_gap(d, STEP), 0.05)
print('--- spine end against tower disc corners')
for cx in (1.32, 1.48):
    rep(f'spine corner ({cx}, 2.07) to tower edge', math.hypot(cx - C[0], 2.07 - C[1]) - R, 0.01)
print('--- figures at rest against moving parts and fixtures')
for f, (x, y, r) in FIG.items():
    for dn, d in (('door_W', DOOR_W), ('door_E', DOOR_E)):
        if f == 'adult_button':
            continue
        rep(f'{f} vs {dn}', pt_box((x, y), d) - r, 0.10)
    rep(f'{f} vs tower', math.hypot(x - C[0], y - C[1]) - R - r, 0.02)
    for k, b in FIX.items():
        if k in ('rug',) or (f == 'child_S' and k == 'vanity_S'):
            continue
        rep(f'{f} vs {k}', pt_box((x, y), b) - r, 0.0)
print('--- walk paths (body radius) against the tower and fixtures (doors are still stored while anyone walks)')
for p, (poly, r, (t0, t1)) in PATHS.items():
    dmin = min(math.hypot(q[0] - C[0], q[1] - C[1]) for q in seg_pts(poly)) - R - r
    rep(f'path {p} ({t0}-{t1} s) vs tower', dmin, 0.02)
    for k, b in FIX.items():
        if k in ('rug', 'shower_tray') or (p == 'child' and k == 'vanity_S'):
            continue
        rep(f'path {p} vs {k}', min(pt_box(q, b) for q in seg_pts(poly)) - r, 0.0)
print('--- cameras against figures at rest (lens must stay > 0.6 m from any figure)')
for c, (x, y, z) in CAMS.items():
    for f, (fx, fy, r) in FIG.items():
        if f == 'adult_button' and c not in ('S2_tower', 'F1'):
            continue                      # the adult stands at the button only 9.7-10.35 s (station S6)
        h = 1.2 if 'child' in f else 1.5
        dz = max(0.0, z - h)
        rep(f'cam {c} vs {f}', math.hypot(math.hypot(x - fx, y - fy) - r, dz), 0.6)
# camera-vs-moving-figure and figure-vs-figure distances are checked frame by frame in dyn_check.py
print('--- entry door swing (into the room, hinge (2.50, 0), r 0.80)')
for k in ('rug', 'hamper', 'vanity_S'):
    b = FIX[k]
    # nearest point of the quadrant x in [1.70, 2.50], y in [0, 0.80] within radius 0.8 of the hinge
    best = 9.0
    for i in range(41):
        for j in range(41):
            px, py = 1.70 + 0.8 * i / 40, 0.8 * j / 40
            if math.hypot(px - 2.50, py) <= 0.80:
                best = min(best, pt_box((px, py), b))
    rep(f'entry door sweep vs {k}', best, 0.0 if k == 'rug' else 0.03)
print('FAILS:', fails)
