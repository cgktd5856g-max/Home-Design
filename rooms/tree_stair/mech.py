"""Tree-stair mechanism maths, shared by project.py and check_sweep.py (no roomkit imports).

Pole at (PX, PY). Board k (0 = bottom) is L_k long, DEP deep, TH thick, top at ZT_k. In its local frame u runs along
the board (east in tree mode), v across it (north in tree mode). The board's centre line sits at v = -OFF, beside the
pole (it slides through a steel collar bracket clamped to the pole). Tree mode: centred, u in [-L/2, L/2].
Stair mode: turned ALPHA_k anticlockwise about the pole and slid toward -u so it spans u in [-L + E_IN, E_IN]:
its west half becomes a tread pointing at angle 180 + ALPHA_k (degrees, anticlockwise from east).
"""
import math

PX, PY = 1.90, 2.52
NB = 11
DEP, TH, OFF, E_IN = 0.26, 0.045, 0.17, 0.10
L = [round(1.64 - 0.094 * k, 4) for k in range(NB)]
ZT = [round(0.22 + 0.20 * k, 4) for k in range(NB)]
DECK_Y, DECK_Z = 3.25, 2.42          # deck front edge, deck top
WALK_S = [max(0.50, 1.00 - 0.12 * k) for k in range(NB)]   # walk line, metres out from the pole
ALPHA = [90.0 + 18.0 * k for k in range(NB)]


def c01(x):
    return min(max(x, 0.0), 1.0)


def smooth(u):
    u = c01(u)
    return u * u * (3 - 2 * u)


def smoother(u):
    u = c01(u)
    return u * u * u * (u * (6 * u - 15) + 10)


# twist schedule: (t_start of board 0, stagger, per-board duration, direction +1 twist / -1 untwist)
TWIST = (10.70, 0.075, 0.90)
UNTWIST = (16.20, 0.06, 0.95)          # top board first


def progress(k, t, T=None):
    """0 = tree, 1 = stair, for board k at time t (wind-up 3 deg back, smooth move, 1.5 deg settle)."""
    a0, st, du = TWIST
    b0, sb, db = UNTWIST
    t_a = a0 + st * k
    t_b = b0 + sb * (NB - 1 - k)
    if t < t_a:
        return 0.0, 0.0
    if t < t_b:
        u = (t - t_a) / du
        return smoother(u), (settle(t - t_a - du) if u >= 1 else 0.0)
    u = (t - t_b) / db
    return 1.0 - smoother(u), (-settle(t - t_b - db) if u >= 1 else 0.0)


def settle(tau):
    return 1.5 * math.exp(-tau / 0.10) * math.sin(2 * math.pi * tau / 0.22) if tau > 0 else 0.0


def windup(k, t):
    a0, st, du = TWIST
    t_a = a0 + st * k
    u = (t - (t_a - 0.14)) / 0.14
    if 0 <= u < 1:
        return -3.0 * math.sin(math.pi * u)
    return 0.0


def pose(k, p, extra_deg=0.0):
    """(angle in degrees, slide along u in metres) at stair progress p."""
    ang = ALPHA[k] * p + extra_deg
    slide = -(L[k] / 2 - E_IN) * p
    return ang, slide


def board_xy(k, ang, slide, u, v):
    """World (x, y) of local board point (u, v) at the given angle and slide."""
    a = math.radians(ang)
    uu = u + slide
    return PX + uu * math.cos(a) - v * math.sin(a), PY + uu * math.sin(a) + v * math.cos(a)


def corners(k, ang, slide):
    h = L[k] / 2
    return [board_xy(k, ang, slide, u, v) for u in (-h, h) for v in (-OFF - DEP / 2, -OFF + DEP / 2)]


def tread_point(k, s, p=1.0):
    """Walk-line point on board k, s metres out from the pole along the tread (stair mode)."""
    ang, slide = pose(k, p)
    u = -s
    return board_xy(k, ang, 0.0, u, -OFF)
