"""Top-view sweep check for the tree-stair twist (python3 check_sweep.py). Prints clearances in metres."""
import math
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mech as m

# obstacles: (name, x0, y0, x1, y1, z0, z1)
OBST = [
    ('storage wall', 0.0, 3.60, 3.80, 4.20, 0.0, 2.30),
    ('deck', 0.0, 3.25, 3.80, 4.20, 2.30, 2.42),
    ('bench', 0.0, 1.20, 0.52, 3.10, 0.0, 0.50),
    ('west wall', -0.1, 0.0, 0.0, 4.2, 0.0, 4.3),
    ('east wall', 3.8, 0.0, 3.9, 4.2, 0.0, 4.3),
    ('south wall', 0.0, -0.1, 3.8, 0.0, 0.0, 4.3),
    ('gifts', 2.66, 1.50, 3.36, 2.10, 0.0, 0.30),
    ('kid stand', 1.90, 0.48, 2.24, 0.82, 0.0, 1.15),
]


def seg_box_dist(p, q, b):
    """min distance from segment pq (2D) to axis box b (2D), by sampling."""
    best = 9
    for i in range(41):
        s = i / 40
        x = p[0] + (q[0] - p[0]) * s; y = p[1] + (q[1] - p[1]) * s
        dx = max(b[0] - x, 0, x - b[2]); dy = max(b[1] - y, 0, y - b[3])
        best = min(best, math.hypot(dx, dy))
    return best


worst = {}
for k in range(m.NB):
    zb, zt = m.ZT[k] - m.TH, m.ZT[k]
    for i in range(101):
        p = i / 100
        ang, sl = m.pose(k, p)
        c = m.corners(k, ang, sl)
        edges = [(c[0], c[1]), (c[2], c[3]), (c[0], c[2]), (c[1], c[3])]
        for nm, x0, y0, x1, y1, z0, z1 in OBST:
            if zt < z0 or zb > z1:
                continue
            d = min(seg_box_dist(a, b, (x0, y0, x1, y1)) for a, b in edges)
            key = (nm, k)
            worst[key] = min(worst.get(key, 9), d)
print('board lengths', m.L)
print('board tops   ', m.ZT)
print('stair angles ', [180 + a for a in m.ALPHA])
for (nm, k), d in sorted(worst.items(), key=lambda kv: kv[1])[:14]:
    print(f'{nm:13s} board {k:2d}: min clearance {d:.3f} m' + ('   <-- HIT' if d < 0.02 else ''))
# stair-mode tips and walk line
for k in range(m.NB):
    ang, sl = m.pose(k, 1.0)
    tip = m.board_xy(k, ang, sl, -m.L[k] / 2, -m.OFF)
    w = m.tread_point(k, m.WALK_S[k])
    print(f'board {k:2d} tread dir {180 + m.ALPHA[k]:5.0f}  tip ({tip[0]:.2f},{tip[1]:.2f})  walk ({w[0]:.2f},{w[1]:.2f}) z {m.ZT[k]:.2f}')

# child head vs deck: on each tread the body (radius 0.15) must stay south of the deck edge while the head is above
for k in range(m.NB):
    w = m.tread_point(k, m.WALK_S[k])
    head = m.ZT[k] + 1.15
    if head > 2.30:
        print(f'board {k}: head z {head:.2f}, body north edge y {w[1] + 0.15:.2f} vs deck edge {m.DECK_Y}', 'OK' if w[1] + 0.15 < m.DECK_Y else 'HIT')
