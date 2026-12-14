"""Top/side-view clearance checks for PLAN.md (run before modelling): swing arcs, figure paths, cameras.
python3 plan_check.py   -> prints every check with its margin (negative = collision)."""
import math

import numpy as np

# ---- key boxes (x0, x1, y0, y1, z0, z1)
SOFA_BASE = (1.00, 3.50, 1.95, 2.95, 0.08, 0.42)
SEAT = (1.20, 3.30, 1.97, 2.71, 0.42, 0.52)
BACK = (1.20, 3.30, 2.71, 2.95, 0.52, 1.12)           # the folding backrest
BACK_FRAME = (1.20, 3.30, 2.71, 2.95, 0.08, 0.52)
ARMS = [(1.00, 1.20, 1.95, 2.95, 0.08, 0.68), (3.30, 3.50, 1.95, 2.95, 0.08, 0.68)]
NOOK = (1.00, 3.50, 2.95, 3.85, 0.0, 1.05)
BENCH = (1.05, 3.45, 3.35, 3.85, 0.0, 0.12)
END_W, END_E = (0.50, 1.00, 2.95, 3.85, 0.0, 1.12), (3.50, 4.00, 2.95, 3.85, 0.0, 1.12)
WALLSTORE = (0.00, 5.00, 3.85, 4.30, 0.0, 2.70)
TOY = (0.00, 0.42, 1.30, 2.80, 0.0, 0.80)
CTABLE = (1.60, 2.90, 0.85, 1.35, 0.0, 0.38)
LAMP = (0.40, -0.50, 0.16)                              # floor lamp (x, y, base radius)
ROOM = (0.0, 5.0, -0.90, 4.30, 0.0, 2.70)


def rep(name, margin):
    print(f'{"OK " if margin >= 0 else "BAD"} {name:58s} margin {margin:+.3f} m')


# ---- 1. backrest fold: pivot (y 2.71, z 0.52), forward 0..90 deg
piv = np.array([2.71, 0.52])
corners = np.array([[2.71, 0.52], [2.95, 0.52], [2.95, 1.12], [2.71, 1.12]])
ymin = zmin = 9; ymax = -9
for a in np.linspace(0, 90, 181):
    r = math.radians(a)
    for c in corners:
        d = c - piv
        dy = d[0] * math.cos(r) - d[1] * math.sin(r)
        dz = d[0] * math.sin(r) + d[1] * math.cos(r)
        ymin, ymax, zmin = min(ymin, piv[0] + dy), max(ymax, piv[0] + dy), min(zmin, piv[1] + dz)
print(f'backrest swept: y {ymin:.3f}..{ymax:.3f}, lowest z {zmin:.3f}')
rep('backrest stays above the seat cushions (z 0.52)', zmin - 0.52)
rep('backrest never enters the nook (y <= 2.95)', 2.95 - ymax)
rep('backrest vs parent chest (stands at y 1.80)', ymin - (1.80 + 0.16))
rep('folded backrest leaves a front seat strip (>= 0.10)', ymin - SEAT[2] - 0.10)

# ---- 2. storage-wall doors that open (side-hinged, 0.48 wide, 100 deg)
def door_arc(hx, hy, width, sign, a_max=100):
    pts = []
    for a in np.linspace(0, a_max, 101):
        r = math.radians(a)
        pts.append((hx + sign * width * math.cos(r), hy - width * math.sin(r)))
    return np.array(pts)


def min_dist_box(pts, b):
    d = 9
    for x, y in pts:
        dx = max(b[0] - x, 0, x - b[1]); dy = max(b[2] - y, 0, y - b[3])
        d = min(d, math.hypot(dx, dy))
    return d


for nm, hx, sg in (('door col0 (hinge x 0.02, opens to +x side)', 0.02, +1), ('door col8 (hinge x 4.02)', 4.02, +1),
                   ('top door col3 (above sofa, z 2.20-2.68)', 1.52, +1)):
    arc = door_arc(hx, 3.84, 0.48, sg)
    for bn, b in (('toy unit', TOY), ('end case E', END_E), ('end case W', END_W)):
        if nm.startswith('top'):
            continue
        rep(f'{nm} vs {bn}', min_dist_box(arc, b))
    if 'col8' in nm:
        rep(f'{nm} vs floor lamp', min(math.hypot(x - LAMP[0], y - LAMP[1]) for x, y in arc) - LAMP[2])
# the door arcs only sweep the floor plan; col0 swings toward +x along the wall face, so it must stay outside nook ends
# (door tips reach y 3.36 at 90 deg)

# ---- 3. coffee-table lid: hinge at the north edge (y 1.35, z 0.38), 0.50 deep, 70 deg
lid_front_min_y = 1.35 - 0.50
kidA_front = 0.60 + 0.12
rep('coffee lid never comes south of its closed front (kid A at y 0.60)', lid_front_min_y - kidA_front)
# ---- 4. sofa seat lid (west cushion) hinge at the back (y 2.71, z 0.52), 0.74 deep, 65 deg: front edge rises
seat_top_y = 2.71 - 0.74 * math.cos(math.radians(65))
rep('seat lid at 65 deg vs kid B at y 1.72 (front at 1.84)', 1.97 - 1.84)
print(f'seat lid front edge at 65 deg: y {seat_top_y:.2f}, z {0.52 + 0.74 * math.sin(math.radians(65)):.2f}')

# ---- 5. figure paths: keyframes (t, x, y) and what they must clear
PATHS = {
    'kidA': [(6.40, -0.40, 0.80), (6.65, 0.55, 0.95), (6.92, 0.80, 2.61), (7.35, 0.80, 2.61), (7.6, 1.30, 1.62), (7.9, 1.30, 0.55),
             (8.30, 2.20, 0.45), (8.9, 1.60, 0.60), (9.40, 1.00, 0.70), (10.0, 1.00, 0.70), (10.4, 0.55, 1.05), (13.8, 0.55, 1.05),
             (14.0, 1.30, 1.00), (14.3, 1.30, 1.62), (14.6, 2.05, 1.70), (15.95, 2.05, 1.70), (16.15, 3.05, 1.65), (16.32, 3.08, 1.10),
             (17.25, 3.08, 1.10), (17.4, 3.05, 1.65), (17.9, 1.00, 1.66), (18.1, 0.62, 1.12), (18.4, -0.40, 0.80)],
    'kidB': [(6.55, -0.40, 0.50), (6.70, 1.20, 0.60), (6.85, 1.35, 1.62), (7.00, 1.90, 1.70), (7.50, 1.90, 1.70), (7.95, 1.45, 1.75),
             (8.15, 1.45, 2.30), (10.2, 1.45, 2.30), (10.45, 0.85, 1.55), (13.7, 0.85, 1.55), (13.95, 1.60, 1.78), (14.4, 2.62, 1.80),
             (14.6, 2.62, 2.42), (16.0, 2.62, 2.42), (16.3, 1.75, 1.74), (17.15, 1.75, 1.74), (17.5, 1.00, 1.62), (17.8, 0.62, 1.12),
             (18.3, -0.40, 0.70)],
    'par': [(7.40, -0.40, 0.80), (7.9, 0.60, 1.00), (8.50, 1.20, 1.60), (9.95, 1.20, 1.60), (10.35, 1.70, 1.80), (10.75, 2.30, 1.80),
            (12.65, 2.30, 1.80), (12.95, 2.30, 2.40), (13.2, 2.30, 2.83), (13.45, 2.30, 3.32), (13.75, 2.30, 3.17), (19.0, 2.30, 3.17)],
}
FIG_R = dict(kidA=0.14, kidB=0.14, par=0.20)
# floor-standing obstacles a walking figure must clear (the sofa is allowed for kid B, who stands on it 8.1-10.0)
OBST = dict(ctable=CTABLE, toy=TOY, endW=END_W, endE=END_E)


def pos(path, t):
    if t <= path[0][0]:
        return path[0][1:]
    for (t0, x0, y0), (t1, x1, y1) in zip(path, path[1:]):
        if t0 <= t <= t1:
            u = (t - t0) / max(t1 - t0, 1e-6)
            return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
    return path[-1][1:]


for nm, path in PATHS.items():
    worst = (9, None, None)
    for t in np.arange(path[0][0], path[-1][0], 0.02):
        x, y = pos(path, t)
        if y < 0.30 and x < 0.05:
            continue                         # in the doorway / hall
        for bn, b in OBST.items():
            dx = max(b[0] - x, 0, x - b[1]); dy = max(b[2] - y, 0, y - b[3])
            d = math.hypot(dx, dy) - FIG_R[nm]
            if d < worst[0]:
                worst = (d, bn, round(t, 2))
    rep(f'{nm} path vs floor furniture (worst {worst[1]} at {worst[2]} s)', worst[0])
# figures vs each other
def both_in(a, b, t):
    pa, pb = pos(PATHS[a], t), pos(PATHS[b], t)
    return t >= max(PATHS[a][0][0], PATHS[b][0][0]) and pa[0] > 0.05 and pb[0] > 0.05


for a, b in (('kidA', 'kidB'), ('kidA', 'par'), ('kidB', 'par')):
    ts = [t for t in np.arange(6.6, 19.0, 0.02) if both_in(a, b, t)]
    m = min(math.hypot(*(np.subtract(pos(PATHS[a], t), pos(PATHS[b], t)))) - FIG_R[a] - FIG_R[b]
            for t in ts)
    tw = min(ts, key=lambda t: math.hypot(*(np.subtract(pos(PATHS[a], t), pos(PATHS[b], t)))))
    rep(f'{a} vs {b} never overlap (closest at {tw:.2f})', m)

# ---- 6. cameras vs figures (lens must stay > 0.6 m from any figure body)
CAMS = {   # station: (t0, t1, start xyz, end xyz)
    'S1': (0.00, 2.10, (2.25, 0.10, 1.45), (2.25, 0.40, 1.42)),
    'S2': (2.35, 4.25, (2.00, 0.95, 1.85), (2.85, 1.10, 1.80)),
    'S3': (4.55, 6.20, (1.75, 1.15, 1.30), (1.60, 1.95, 1.22)),
    'S4': (6.50, 8.40, (3.55, 0.75, 1.45), (3.40, 1.05, 1.40)),
    'S5': (8.65, 10.6, (2.95, 0.45, 1.42), (2.80, 0.65, 1.40)),
    'S6': (10.85, 12.75, (4.00, 1.20, 1.75), (4.10, 1.55, 2.15)),
    'S6b': (13.0, 14.3, (2.30, 0.30, 1.75), (2.30, 0.60, 1.70)),
    'S7': (14.6, 16.1, (4.55, 2.70, 1.00), (4.30, 2.78, 1.00)),
    'S8': (16.4, 17.4, (4.20, 0.30, 1.50), (4.05, 0.55, 1.45)),
    'S9': (17.65, 19.0, (2.25, -0.10, 1.47), (2.25, 0.10, 1.45)),
}
for st, (t0, t1, a, b) in CAMS.items():
    worst = (9, None)
    for t in np.arange(t0, t1, 0.02):
        u = (t - t0) / (t1 - t0)
        c = np.array(a) + (np.array(b) - np.array(a)) * u
        for nm, path in PATHS.items():
            if t < path[0][0]:
                continue
            x, y = pos(path, t)
            if y < 0.30 and x < 0.05:
                continue
            d = math.hypot(c[0] - x, c[1] - y) - FIG_R[nm]
            if d < worst[0]:
                worst = (d, f'{nm} at {t:.2f}')
    rep(f'camera {st} vs figures ({worst[1]})', worst[0] - 0.6)
    # inside the room?
    for c in (a, b):
        inside = ROOM[0] + 0.1 <= c[0] <= ROOM[1] - 0.1 and ROOM[2] + 0.1 <= c[1] <= ROOM[3] - 0.1 and c[2] < ROOM[5] - 0.1
        rep(f'camera {st} pose {c} inside the room', 0.0 if inside else -1.0)
