"""One Bathroom, Three Zones (short, 18.0 s): a 2.8 x 3.4 m family bathroom builds itself around a round oak towel
tower. At morning rush hour three people crowd the door; the tower turns 90 degrees and two telescoping oak doors shoot
out of it to the walls, splitting the room into a T-shaped plan of three private zones used at once. No on-screen text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, stations
    ROOM_ST=S1,S7 ROOM_REST=1 [ROOM_END=1] ...                                         # chosen stations (start / end)
    ROOM_DOORS=1 ROOM_TOWER=-90 ROOM_FIGS=1                                            # rest-mode state switches
    python3 ../../pipeline/run.py project.py <workdir> preview --size 216x384
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Units: metres. x = east, y = north, z = up. Room x 0..2.80, y 0..3.40, ceiling 2.50.
Tower: centre (1.40, 1.75), radius 0.30; its open bay faces east at rest and south after the turn.
Spine (fixed stub wall) x 1.32..1.48, y 2.07..3.40. Doors W / E telescope out along y 1.687..1.749 / 1.751..1.813.
Zones: NW shower + round mirror, NE basin (east wall) + WC (north wall) + window, S double vanity (west wall) + door.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, lathe, rprof, tube, ellipsoid, rbox, grid_tris, T, S, R, about, xform,
                     wood_mats, rect_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import hold_camera
import figure as fg

REST = os.environ.get('ROOM_REST') == '1'
W, D, H = 2.80, 3.40, 2.50
FPS = 25
DUR = 18.0
CAPTIONS = []
C = (1.40, 1.75)                     # tower centre
TR = 0.30                            # tower radius
TH = 2.40                            # tower height
DOOR_Z = 2.05
I4 = np.eye(4)

# times (see PLAN.md)
T_HOOK0, T_HOOK = 0.04, 0.28
T_TURN0, T_TURN1 = 10.75, 11.50
DW0, DW_DOCK = 11.50, (11.75, 11.875, 12.00)
DE0, DE_DOCK = 12.00, (12.25, 12.375, 12.50)
T_RET0, T_RET1 = 16.55, 17.00
CEIL_HIDE = (9.70, 12.95)


# ------------------------------------------------------------------------------------------- materials
def materials():
    dbg = os.environ.get('DBG_TEX')                    # debug: DBG_TEX=12 renders that texture type as plain colour
    if dbg:
        _m = rk.mat
        def m2(name, tex=0, **kw):
            if str(tex) in dbg.split(','):
                tex = 0; kw.pop('p', None)
            _m(name, tex=tex, **kw)
        globals()['mat'] = m2
    for ax, nm in ((0, 'tile_x'), (1, 'tile_y')):          # wall tiles 0.60 x 0.30 (stack bond), pale grey grout
        mat(nm, tex=12, col=srgb(244, 244, 242), col2=srgb(214, 215, 216), rough=0.2, f0=0.04, glossy=True,
            p=(0.60, 0.30, 0.0025, ax, 0.0))
    mat('floor', tex=1, col=srgb(226, 205, 174), col2=srgb(212, 190, 160), rough=0.4, f0=0.04, glossy=True, p=(0.20, 1.8))
    mat('tile_blush', tex=12, col=srgb(214, 172, 170), col2=srgb(232, 220, 218), rough=0.18, f0=0.04, glossy=True,
        p=(0.10, 0.10, 0.003, 0, 0.0))
    mat('wall', col=srgb(244, 244, 242))
    mat('ceiling', col=srgb(246, 246, 245))
    mat('studio', col=srgb(236, 236, 236), emis=(0.55, 0.55, 0.56))
    mat('white_in', col=srgb(240, 240, 238), rough=0.45)
    mat('white_gl', col=srgb(246, 246, 245), rough=0.12, f0=0.05, glossy=True)          # ceramic, quartz top
    mat('plinth', col=srgb(212, 212, 210))
    wood_mats('oak', srgb(214, 180, 138), seed=3.0)
    mat('oak_edge', col=srgb(196, 168, 132), rough=0.5)
    mat('metal', col=srgb(206, 207, 210), rough=0.32, f0=0.06, glossy=True)              # matte pale grey, no chrome
    mat('slot', col=srgb(150, 140, 128))
    mat('mirror', col=srgb(240, 241, 243), rough=0.03, metal=1)
    mat('glass', col=srgb(232, 240, 240), rough=0.05, f0=0.05, glossy=True)
    mat('frost', col=srgb(246, 248, 250), emis=(1.35, 1.38, 1.45))
    mat('led', col=(0, 0, 0), emis=(7.0, 6.9, 6.6))
    mat('led_off', col=srgb(236, 236, 234))
    mat('panel', col=srgb(248, 248, 248), emis=(1.3, 1.3, 1.33))
    mat('hall_floor', col=srgb(232, 230, 226))
    mat('rug', tex=7, col=srgb(242, 230, 228), col2=srgb(214, 162, 160), p=(0, 0.12))
    mat('mat_nw', tex=7, col=srgb(242, 230, 228), col2=srgb(214, 162, 160), p=(1, 0.08))
    mat('mat_ne', tex=5, col=srgb(206, 208, 212), col2=srgb(190, 192, 198), rough=0.95, p=(0, 0.012))
    mat('woven', tex=3, col=srgb(214, 190, 156), p=(0.25,))
    mat('hidden', col=srgb(128, 128, 128))
    mat('cap_blush', col=srgb(238, 212, 208), rough=0.5, emis=(0.12, 0.10, 0.10))
    mat('led_blush', col=(0, 0, 0), emis=(9.0, 5.6, 5.4))
    # towels and toiletries: the colour of the room (one muted accent: blush)
    for nm, c in (('tw_blush', (214, 160, 158)), ('tw_white', (244, 243, 240)), ('tw_grey', (196, 200, 206)),
                  ('tw_sky', (150, 186, 226)), ('tw_butter', (240, 208, 120)), ('tw_rose', (226, 172, 168))):
        mat(nm, tex=5, col=srgb(*c), col2=srgb(*(int(v * 0.9) for v in c)), rough=0.95, p=(2, 0.012))
    for nm, c in (('b_blush', (226, 168, 166)), ('b_sky', (160, 190, 222)), ('b_butter', (240, 214, 130)),
                  ('b_mint', (176, 214, 200)), ('b_white', (246, 246, 244)), ('b_lilac', (200, 186, 222)),
                  ('b_peach', (240, 190, 160)), ('b_grey', (190, 194, 198))):
        mat(nm, col=srgb(*c), rough=0.25, f0=0.045, glossy=True)
    for nm, c in (('bz_fig_adult', (190, 184, 214)), ('bz_fig_teen', (150, 180, 222)), ('bz_fig_child', (170, 208, 212))):
        mat(nm, col=srgb(*c), rough=0.48, f0=0.04)


# ------------------------------------------------------------------------------------------- helpers
def quad(a, b, c, d):
    """Two triangles a-b-c-d with the face normal from the winding."""
    a, b, c, d = (np.array(v, float) for v in (a, b, c, d))
    n = np.cross(b - a, c - a); n /= np.linalg.norm(n) + 1e-12
    return np.array([[a, b, c], [a, c, d]]), np.array([[n] * 3, [n] * 3])


def cat(*parts):
    return np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def tile_box(inst, x0, y0, z0, x1, y1, z1):
    """A tiled box: the tile pattern follows its larger side face."""
    add(inst, box(x0, y0, z0, x1, y1, z1), 'tile_x' if (x1 - x0) < (y1 - y0) else 'tile_y')


def oak(x0, x1, y0, y1, z0, z1, name='oak'):
    ax = int(np.argmax((x1 - x0, y1 - y0, z1 - z0)))
    return f'{name}_{"xyz"[ax]}'


def obox(inst, x0, y0, z0, x1, y1, z1):
    add(inst, box(x0, y0, z0, x1, y1, z1), oak(x0, x1, y0, y1, z0, z1))


def bottle(inst, x, y, z, r, h, m, cap='b_white', pump=False):
    prof = [(0, z), (r * 0.92, z), (r, z + 0.01), (r, z + h * 0.78), (r * 0.55, z + h * 0.9), (r * 0.42, z + h * 0.92), (0, z + h * 0.92)]
    add(inst, lathe(prof, 16, (x, y)), m)
    add(inst, lathe(rprof(r * 0.42, z + h * 0.92, z + h, 0.004, 2), 12, (x, y)), cap)
    if pump:
        add(inst, tube([(x, y, z + h), (x, y, z + h + 0.03), (x + 0.03, y, z + h + 0.03)], 0.005, 6), cap)


def tube_flat(inst, x, y, z, ax, L, r, m):
    """A lying cosmetic tube."""
    d = np.array([1.0, 0, 0]) if ax == 'x' else np.array([0, 1.0, 0])
    p0 = np.array([x, y, z + r]); p1 = p0 + d * L
    add(inst, tube([p0, p1], [r, r * 0.6], 10), m)


def towel_roll(inst, cx, cy, z, r, L, ang, m):
    """A rolled towel lying on a shelf, its axis horizontal at angle ang (radians from +x)."""
    d = np.array([math.cos(ang), math.sin(ang), 0.0])
    c = np.array([cx, cy, z + r])
    pts = [c - d * L / 2, c - d * (L / 2 - 0.01), c + d * (L / 2 - 0.01), c + d * L / 2]
    add(inst, tube(pts, [r * 0.86, r, r, r * 0.86], 14), m)


# ------------------------------------------------------------------------------------------- shell
NICHE = (0.25, 0.85, 1.00, 1.60)          # x0, x1, z0, z1: the blush niche in the north wall inside the shower

def build_shell():
    r = 'room'
    add(r, box(-0.12, -0.12, -0.25, W + 0.12, D + 0.12, -0.002), 'plinth')               # slab under the floor
    for i in range(5):                                                                        # floor tiles (one piece)
        pass
    add(r, box(0.0, 0.0, -0.012, W, D, 0.0), 'floor')
    add(r, box(1.70, -0.12, -0.012, 2.50, 0.0, 0.0), 'floor')                                 # threshold
    # walls: west, east, north (window x 1.95..2.55, z 1.45..2.15), south (door x 1.70..2.50, z 0..2.05)
    add(r, box(-0.12, -0.12, -0.012, 0.0, D + 0.12, H), 'tile_x')
    add(r, box(W, -0.12, -0.012, W + 0.12, D + 0.12, H), 'tile_x')
    WX0, WX1, WZ0, WZ1 = 1.95, 2.55, 1.45, 2.15
    nx0, nx1, nz0, nz1 = NICHE
    ND = D + 0.09                                                                             # niche back plane
    for b in (box(0.0, D, -0.012, nx0, D + 0.12, H), box(nx1, D, -0.012, WX0, D + 0.12, H),
              box(nx0, D, -0.012, nx1, D + 0.12, nz0), box(nx0, D, nz1, nx1, D + 0.12, H),
              box(nx0, ND + 0.0005, nz0, nx1, D + 0.12, nz1)):
        add(r, b, 'tile_y')
    add('niche', box(nx0 + 0.0005, ND - 0.006, nz0 + 0.0005, nx1 - 0.0005, ND, nz1 - 0.0005), 'tile_blush')
    for b in (box(nx0 + 0.0005, D + 0.0005, nz0 + 0.0005, nx0 + 0.006, ND - 0.0065, nz1 - 0.0005),
              box(nx1 - 0.006, D + 0.0005, nz0 + 0.0005, nx1 - 0.0005, ND - 0.0065, nz1 - 0.0005),
              box(nx0 + 0.0065, D + 0.0005, nz0 + 0.0005, nx1 - 0.0065, ND - 0.0065, nz0 + 0.006),
              box(nx0 + 0.0065, D + 0.0005, nz1 - 0.006, nx1 - 0.0065, ND - 0.0065, nz1 - 0.0005)):
        add('niche', b, 'tile_blush')
    add('niche_led', box(nx0 + 0.02, D + 0.008, nz1 - 0.0075, nx1 - 0.02, D + 0.028, nz1 - 0.0062), 'led')
    for b in (box(WX1, D, -0.012, W, D + 0.12, H),
              box(WX0, D, -0.012, WX1, D + 0.12, WZ0), box(WX0, D, WZ1, WX1, D + 0.12, H)):
        add(r, b, 'tile_y')
    add(r, box(WX0 + 0.004, D + 0.004, WZ0, WX1 - 0.004, D + 0.03, WZ0 + 0.004), 'white_gl')   # sill (inside reveal)
    add('frost', box(WX0 + 0.004, D + 0.06, WZ0 + 0.004, WX1 - 0.004, D + 0.07, WZ1 - 0.004), 'frost')
    DX0, DX1 = 1.70, 2.50
    for b in (box(0.0, -0.12, -0.012, DX0, 0.0, H), box(DX1, -0.12, -0.012, W, 0.0, H), box(DX0, -0.12, DOOR_Z, DX1, 0.0, H)):
        add(r, b, 'tile_y')
    # hall beyond the door
    add(r, box(1.10, -1.70, -0.25, 3.10, -0.12, -0.012), 'hall_floor')
    add(r, box(1.00, -1.70, -0.012, 1.10, -0.12, H), 'wall')
    add(r, box(3.10, -1.70, -0.012, 3.20, -0.12, H), 'wall')
    add(r, box(1.00, -1.80, -0.012, 3.20, -1.70, H), 'wall')
    add('ceil_hall', box(1.00, -1.80, H, 3.20, -0.12, H + 0.1), 'ceiling')
    # ceiling (hidden while the camera cranes above it) and its three LED panels (one per zone)
    add('ceil', box(-0.12, -0.12, H, W + 0.12, D + 0.12, H + 0.10), 'ceiling')
    for k, (x0, y0) in enumerate(((1.10, 0.55), (0.36, 2.30), (1.84, 2.30))):
        add('ceil', box(x0, y0, H - 0.006, x0 + 0.60, y0 + 0.60, H), 'led_off')
        add('ceil_pan', box(x0 + 0.01, y0 + 0.01, H - 0.0075, x0 + 0.59, y0 + 0.59, H - 0.0062), 'panel')
    # white studio box (camera-only; overhead and swings never see a void)
    S0 = 'studio'
    add(S0, box(-2.5, -3.0, -0.30, 5.3, 6.4, -0.26), 'studio')
    for b in (box(-2.6, -3.0, -0.30, -2.5, 6.4, 7.0), box(5.3, -3.0, -0.30, 5.4, 6.4, 7.0),
              box(-2.6, -3.1, -0.30, 5.4, -3.0, 7.0), box(-2.6, 6.4, -0.30, 5.4, 6.5, 7.0)):
        add(S0, b, 'studio')
    # time carrier
    add('clock', box(-2.0, -2.9, 5.0, -1.99, -2.89, 5.01), 'hidden')


# ------------------------------------------------------------------------------------------- spine + shower (NW)


def build_spine():
    sp = 'spine'
    tile_box(sp, 1.32, 2.07, 0.0, 1.48, D - 0.001, 2.10)
    add(sp, box(1.322, 2.072, 2.10, 1.478, D - 0.001, 2.112), 'white_gl')                   # cap


def build_shower():
    add('tray', box(0.002, 2.505, 0.0, 1.318, D - 0.002, 0.03), 'white_gl')
    add('tray', box(0.55, 3.10, 0.03, 0.75, 3.13, 0.0315), 'metal')                         # drain bar
    add('glass', box(0.002, 2.494, 0.03, 0.80, 2.506, 2.00), 'glass')
    add('glass', box(0.002, 2.492, 2.00, 0.80, 2.508, 2.02), 'metal')                       # top bar
    add('glass', box(0.79, 2.492, 0.03, 0.80, 2.508, 2.00), 'metal')
    add('rain', tube([(0.65, D - 0.002, 2.24), (0.65, 3.05, 2.24), (0.65, 3.00, 2.20)], 0.012, 8), 'metal')
    add('rain', lathe(rprof(0.13, 2.17, 2.195, 0.008, 3), 28, (0.65, 3.00)), 'metal')
    # niche contents (three bottles), round mirror, a hook with a blush towel
    nx0, nx1, nz0, nz1 = NICHE
    for k, (x, m, h) in enumerate(((0.40, 'b_blush', 0.22), (0.55, 'b_mint', 0.18), (0.70, 'b_white', 0.24))):
        bottle(f'nb{k}', x, D + 0.045, nz0 + 0.006, 0.030, h, m, pump=(k != 1))
    add('glass_towel', rbox((0.40, 2.50, 1.86), (0.34, 0.07, 0.32), 0.03), 'tw_blush')      # over the screen bar (17.45)
    add('rmirror', lathe(rprof(0.30, 0.0, 0.025, 0.006, 3), 40, (0.0, 0.0)), 'metal')
    add('rmirror', lathe(rprof(0.285, 0.0, 0.028, 0.004, 3), 40, (0.0, 0.0)), 'mirror')
    # rotate the round mirror onto the west wall (its axis along +x)
    Mm = T(0.002, 2.15, 1.50) @ R('y', math.pi / 2)
    P, N = cat(*[(p, n) for p, n, m in []]) if False else (None, None)
    rk.INST['rmirror'] = [(xform((p.reshape(-1, 3, 3), n.reshape(-1, 3, 3)), Mm)[0].astype(np.float32),
                           xform((p.reshape(-1, 3, 3), n.reshape(-1, 3, 3)), Mm)[1].astype(np.float32), m)
                          for p, n, m in rk.INST['rmirror']]
    add('nw_hook', box(0.002, 1.88, 1.55, 0.03, 1.92, 1.58), 'metal')
    add('nw_towel', rbox((0.05, 1.90, 1.20), (0.05, 0.30, 0.70), 0.02), 'tw_blush')


# ------------------------------------------------------------------------------------------- tower
BAY = math.radians(65)                 # half-angle of the open bay (faces local +x = east at rest)
SHELF_Z = (0.30, 0.62, 0.94, 1.26, 1.58, 1.90)
BACK_X = 0.07                          # local x of the bay's back panel (door leaves live behind it)


def arc_wall(r0, r1, a0, a1, z0, z1, n=40):
    """Cylindrical shell sector (outer face, inner face, two end faces) about the tower centre."""
    cx, cy = C
    out = lathe([(r1, z0), (r1, z1)], n, (cx, cy), a0, a1)
    inn = lathe([(r0, z1), (r0, z0)], n, (cx, cy), a0, a1)
    ends = []
    for a, sg in ((a0, -1), (a1, 1)):
        ca, sa = math.cos(a), math.sin(a)
        p = lambda rr, zz: (cx + rr * ca, cy + rr * sa, zz)
        q = quad(p(r0, z0), p(r1, z0), p(r1, z1), p(r0, z1))
        nrm = np.array([-sa, ca, 0.0]) * sg
        if np.dot(q[1][0][0], nrm) < 0:
            q = quad(p(r0, z0), p(r0, z1), p(r1, z1), p(r1, z0))
        ends.append(q)
    return cat(out, inn, *ends)


def sector_slab(r, a0, a1, xmin, z0, z1, n=24):
    """A shelf: the part of the disc of radius r between angles a0..a1 and in front of local x = xmin."""
    cx, cy = C
    am = math.acos(xmin / r)
    a0, a1 = max(a0, -am), min(a1, am)
    pts = [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(a0, a1, n)]
    ends = [(cx + xmin, cy + r * math.sin(a0))] + pts + [(cx + xmin, cy + r * math.sin(a1))]
    pts = [q for i, q in enumerate(ends) if i == 0 or math.dist(q, ends[i - 1]) > 1e-5]
    if math.dist(pts[0], pts[-1]) < 1e-5:
        pts = pts[:-1]
    P, N = [], []
    ctr = np.mean(np.array(pts), axis=0)
    m = len(pts)
    for k in range(m):
        a, b = pts[k], pts[(k + 1) % m]
        P += [[(*ctr, z1), (*a, z1), (*b, z1)], [(*ctr, z0), (*b, z0), (*a, z0)]]
        N += [[(0, 0, 1)] * 3, [(0, 0, -1)] * 3]
        e = np.array(b) - np.array(a)
        nn = np.array([e[1], -e[0], 0.0]); nn /= np.linalg.norm(nn) + 1e-12
        P += [[(*a, z0), (*b, z0), (*b, z1)], [(*a, z0), (*b, z1), (*a, z1)]]
        N += [[nn] * 3, [nn] * 3]
    return np.array(P), np.array(N, float)


def build_tower():
    tw = 'tower'
    cx, cy = C
    add(tw, arc_wall(0.282, TR, BAY, 2 * math.pi - BAY, 0.05, TH - 0.04), 'oak_z')
    add(tw, lathe(rprof(TR, 0.0, 0.05, 0.004, 2), 48, C), 'plinth')                     # base
    add(tw, lathe(rprof(TR, TH - 0.04, TH, 0.006, 2), 48, C), 'white_gl')               # top cap (pale: the doors carry the contrast)
    add(tw, box(cx + BACK_X - 0.018, cy - 0.27, 0.05, cx + BACK_X, cy + 0.27, TH - 0.04), 'white_in')   # bay back
    for z in SHELF_Z:
        add(tw, sector_slab(0.281, -BAY - 0.3, BAY + 0.3, BACK_X + 0.001, z, z + 0.02), 'white_in')
    add(tw, sector_slab(0.281, -BAY - 0.3, BAY + 0.3, BACK_X + 0.001, 0.05, 0.052), 'white_in')        # bay floor
    # door slots at local +-90 deg (N hidden by the spine at rest, S shows the leaf edge: the clue)
    for sg in (1, -1):
        xa, xb = (cx - 0.065, cx + 0.001) if sg > 0 else (cx - 0.001, cx + 0.065)
        yo = cy + sg * (TR + 0.0012)
        yi = cy + sg * (TR - 0.012)
        add(tw, box(xa, min(yo, yi), 0.06, xb, max(yo, yi), DOOR_Z + 0.01), 'slot')
        for k in range(3):                                   # the three leaf edges show in the slot (the clue)
            lx0 = 0.004 + 0.022 * k
            xa2, xb2 = (cx - lx0 - 0.018, cx - lx0) if sg > 0 else (cx + lx0, cx + lx0 + 0.018)
            add(tw, box(xa2, min(yo + sg * 0.0006, yi), 0.07, xb2, max(yo + sg * 0.0006, yi), DOOR_Z - 0.005), 'oak_edge')
    # the button (adult presses it before the turn): south face at rest, z 1.10
    add('button', lathe(rprof(0.022, 0.0, 0.010, 0.003, 2), 16, (0.0, 0.0)), 'metal')
    add('button', lathe([(0.026, 0.0), (0.034, 0.0), (0.034, 0.004), (0.026, 0.004)], 20, (0.0, 0.0)), 'led_blush')
    ab = math.radians(-50.0)
    Mb = T(cx + (TR + 0.002) * math.cos(ab), cy + (TR + 0.002) * math.sin(ab), 1.10) @ R('z', ab + math.pi / 2) @ R('x', math.pi / 2)
    rk.INST['button'] = [(xform((p, n), Mb)[0].astype(np.float32), xform((p, n), Mb)[1].astype(np.float32), m)
                         for p, n, m in rk.INST['button']]
    add('tower_post', lathe(rprof(0.026, TH, H, 0.003, 2), 16, C), 'metal')
    add('tower_led', box(cx + BACK_X + 0.002, cy - 0.22, TH - 0.052, cx + BACK_X + 0.015, cy + 0.22, TH - 0.0405), 'led')
    # rolled towels: 6 shelves (local frame at rest: bay toward +x), pieces tw0..tw5, plus a top basket
    cols = [('tw_white', 'tw_grey', 'tw_white', 'tw_blush', 'tw_grey'),
            ('tw_blush', 'tw_rose', 'tw_blush', 'tw_white', 'tw_blush'),
            ('tw_sky', 'tw_white', 'tw_sky', 'tw_sky', 'tw_grey'),
            ('tw_butter', 'tw_white', 'tw_butter', 'tw_butter', 'tw_white'),
            ('tw_blush', 'tw_blush', 'tw_rose', 'tw_blush', 'tw_white'),
            ('tw_grey', 'tw_sky', 'tw_grey', 'tw_white', 'tw_sky')]
    rr = 0.05
    for k, z in enumerate(SHELF_Z[:-1] + (SHELF_Z[-1],)):
        z0 = z + 0.02
        cs = cols[k]
        for j, ly in enumerate((-0.11, 0.0, 0.11)):                     # bottom row of three, radial axis
            towel_roll(f'tw{k}', cx + 0.175, cy + ly, z0, rr, 0.20, 0.0, cs[j])
        for j, ly in enumerate((-0.055, 0.055)):                        # two on top
            towel_roll(f'tw{k}', cx + 0.175, cy + ly, z0 + 2 * rr * 0.86, rr, 0.20, 0.0, cs[3 + j])
    # bay base level: woven basket with toiletries; top: a basket
    add('tw_basket', lathe([(0, 0.052), (0.12, 0.052), (0.13, 0.062), (0.13, 0.22), (0.124, 0.22), (0.12, 0.06), (0, 0.06)], 24,
                           (cx + 0.165, cy)), 'woven')
    add('top_basket', lathe([(0, 1.922), (0.11, 1.922), (0.12, 1.93), (0.12, 2.10), (0.114, 2.10), (0.11, 1.93), (0, 1.93)], 24,
                            (cx + 0.165, cy)), 'woven')
    for j, (dy, m) in enumerate(((-0.05, 'b_sky'), (0.0, 'b_butter'), (0.05, 'b_lilac'))):
        bottle('top_basket', cx + 0.16, cy + dy, 1.93, 0.024, 0.17, m)


# door leaves (built extended, world frame after the turn): (name, x0, x1, y0, y1, stored offset in x)
def leaf_specs():
    cx = C[0]
    out = []
    for nm, (x0, x1), (y0, y1) in (('dwA', (0.74, 1.20), (1.731, 1.749)), ('dwB', (0.38, 0.84), (1.709, 1.727)),
                                   ('dwC', (0.02, 0.48), (1.687, 1.705)),
                                   ('deA', (1.60, 2.06), (1.751, 1.769)), ('deB', (1.96, 2.42), (1.773, 1.791)),
                                   ('deC', (2.32, 2.78), (1.795, 1.813))):
        out.append((nm, x0, x1, y0, y1, cx - (x0 + x1) / 2))
    return out


def build_doors():
    for nm, x0, x1, y0, y1, off in leaf_specs():
        add(nm, box(x0, y0, 0.012, x1, y1, DOOR_Z), 'oak_x')
        add(nm, box(x0 + 0.004, y0 - 0.0008, DOOR_Z - 0.004, x1 - 0.004, y1 + 0.0008, DOOR_Z), 'oak_edge')    # top lip
    # receiving jambs on the west and east walls
    add('jambs', box(0.0005, 1.680, 0.0, 0.0195, 1.757, DOOR_Z + 0.01), 'oak_z')
    add('jambs', box(W - 0.0195, 1.743, 0.0, W - 0.0005, 1.820, DOOR_Z + 0.01), 'oak_z')


# ------------------------------------------------------------------------------------------- S zone: vanity, mirror
VY0, VY1, VX = 0.15, 1.55, 0.46        # vanity y span, front face x


def build_vanity():
    v = 'vanity'
    add(v, box(0.002, VY0 + 0.02, 0.0, 0.38, VY1 - 0.02, 0.15), 'plinth')             # recessed plinth (front 0.38)
    add(v, box(0.002, VY0, 0.15, VX - 0.018, VY1, 0.82), 'white_in')                  # carcass
    add(v, box(0.002, VY0 - 0.01, 0.82, 0.50, VY1 + 0.01, 0.86), 'white_gl')           # top
    for (ya, yb) in ((VY0, 0.849), (0.851, VY1)):
        obox(v, VX - 0.018, ya + 0.002, 0.152, VX, yb - 0.002, 0.46)                    # lower drawer fronts
    obox(v, VX - 0.018, 0.853, 0.462, VX, VY1 - 0.002, 0.818)                          # top-right drawer front
    for (ya, yb, z) in ((VY0, 0.849, 0.30), (0.851, VY1, 0.30), (0.851, VY1, 0.64)):
        add(v, box(VX, (ya + yb) / 2 - 0.10, z, VX + 0.012, (ya + yb) / 2 + 0.10, z + 0.014), 'metal')
    # the drawer that opens (top-left), with its organiser
    obox('vdrawer', VX - 0.018, VY0 + 0.002, 0.462, VX, 0.847, 0.818)
    add('vdrawer', box(VX + 0.0, 0.40, 0.70, VX + 0.012, 0.60, 0.714), 'metal')
    add('vdrawer', box(0.10, VY0 + 0.02, 0.48, VX - 0.02, 0.83, 0.50), 'white_in')      # drawer box floor
    for b in (box(0.10, VY0 + 0.02, 0.50, 0.115, 0.83, 0.70), box(0.10, VY0 + 0.02, 0.50, VX - 0.02, VY0 + 0.035, 0.70),
              box(0.10, 0.815, 0.50, VX - 0.02, 0.83, 0.70)):
        add('vdrawer', b, 'white_in')
    org = [('cups', 0.20, 0.30, 'b_blush'), ('cups', 0.20, 0.46, 'b_sky'), ('cups', 0.20, 0.62, 'b_butter')]
    for k, (_, x, y, m) in enumerate(org):
        add(f'org{k}', lathe([(0, 0.50), (0.035, 0.50), (0.038, 0.60), (0.034, 0.60), (0.031, 0.505), (0, 0.505)], 16, (x, y)), m)
    tube_flat('org0', 0.33, 0.25, 0.50, 'y', 0.13, 0.016, 'b_mint')
    tube_flat('org1', 0.36, 0.42, 0.50, 'y', 0.12, 0.014, 'b_peach')
    tube_flat('org2', 0.33, 0.60, 0.50, 'y', 0.14, 0.016, 'b_lilac')
    # basins (vessels) and taps
    for k, y in enumerate((0.50, 1.20)):
        add(f'basin{k}', lathe([(0, 0.862), (0.10, 0.862), (0.17, 0.90), (0.185, 0.985), (0.175, 0.985), (0.16, 0.905), (0.095, 0.875), (0, 0.875)],
                                36, (0.25, y)), 'white_gl')
        add(f'basin{k}', tube([(0.002, y, 1.08), (0.09, y, 1.08), (0.10, y, 1.06)], 0.011, 8), 'metal')
        add(f'basin{k}', lathe(rprof(0.024, 0.0, 0.012, 0.004, 2), 14, (0.0, 0.0)), 'metal') if False else None
    add('kcup', lathe([(0, 0.862), (0.032, 0.862), (0.036, 0.96), (0.032, 0.96), (0.029, 0.868), (0, 0.868)], 16, (0.40, 1.44)), 'b_sky')
    add('kcup', tube([(0.40, 1.44, 0.93), (0.41, 1.445, 1.05)], 0.005, 6), 'b_butter')
    # toe-kick step (stored under the vanity x 0.10..0.40; pulls out +0.38)
    st = 'step'
    obox(st, 0.10, 1.02, 0.008, 0.39, 1.38, 0.14)
    add(st, box(0.39, 1.025, 0.012, 0.40, 1.375, 0.135), 'plinth')
    # lit mirror on the west wall
    lm = 'lmirror'
    add(lm, box(0.004, 0.22, 1.07, 0.03, 1.48, 1.83), 'mirror')
    for b in (box(0.002, 0.20, 1.05, 0.028, 1.50, 1.07), box(0.002, 0.20, 1.83, 0.028, 1.50, 1.85),
              box(0.002, 0.20, 1.07, 0.028, 0.22, 1.83), box(0.002, 1.48, 1.07, 0.028, 1.50, 1.83)):
        add('lm_led', b, 'led')
    # rug, hamper
    add('rug', rbox((1.15, 0.825, 0.007), (1.10, 0.95, 0.014), 0.006, 3), 'rug')
    add('mat_nw', rbox((0.55, 2.13, 0.006), (0.80, 0.52, 0.012), 0.005, 3), 'mat_nw')
    add('mat_ne', rbox((1.98, 2.25, 0.006), (0.62, 0.60, 0.012), 0.005, 3), 'mat_ne')
    add('hamper', lathe([(0, 0.0), (0.16, 0.0), (0.175, 0.02), (0.175, 0.56), (0.168, 0.56), (0.16, 0.02), (0, 0.02)], 28, (2.575, 1.375)), 'woven')
    add('hamper', rbox((2.575, 1.375, 0.555), (0.30, 0.30, 0.03), 0.012), 'tw_white')
    add('hamper', rbox((2.575, 1.215, 0.45), (0.26, 0.03, 0.24), 0.012), 'tw_blush')


# ------------------------------------------------------------------------------------------- NE zone: basin, cabinet, WC
def build_ne():
    nb = 'ne_vanity'
    obox(nb, 2.36, 1.95, 0.45, W - 0.002, 2.55, 0.82)
    add(nb, box(2.34, 1.94, 0.82, W - 0.002, 2.56, 0.86), 'white_gl')
    add(nb, lathe([(0, 0.862), (0.09, 0.862), (0.15, 0.89), (0.165, 0.975), (0.155, 0.975), (0.14, 0.895), (0.085, 0.873), (0, 0.873)],
                  32, (2.56, 2.25)), 'white_gl')
    add(nb, tube([(W - 0.002, 2.25, 1.04), (2.70, 2.25, 1.04), (2.69, 2.25, 1.02)], 0.010, 8), 'metal')
    add(nb, box(2.355, 2.15, 0.74, 2.36, 2.35, 0.752), 'metal')
    # mirror cabinet: carcass x 2.66..2.80, y 1.98..2.52, z 1.15..1.85; two mirror doors hinged at y 1.98 / 2.52
    mc = 'mcab'
    add(mc, box(2.672, 1.98, 1.15, W - 0.002, 2.52, 1.162), 'white_in')
    add(mc, box(2.672, 1.98, 1.838, W - 0.002, 2.52, 1.85), 'white_in')
    add(mc, box(2.672, 1.98, 1.162, W - 0.002, 1.992, 1.838), 'white_in')
    add(mc, box(2.672, 2.508, 1.162, W - 0.002, 2.52, 1.838), 'white_in')
    add(mc, box(W - 0.014, 1.992, 1.162, W - 0.002, 2.508, 1.838), 'white_in')
    for z in (1.40, 1.62):
        add(mc, box(2.68, 1.992, z, W - 0.014, 2.508, z + 0.01), 'white_gl')
    add('mc_led', box(2.69, 2.00, 1.832, 2.70, 2.50, 1.8375), 'led')
    for k, (ya, yb) in enumerate(((1.982, 2.249), (2.251, 2.518))):
        add(f'mcd{k}', box(2.657, ya, 1.152, 2.671, yb, 1.848), 'white_in')
        add(f'mcd{k}', box(2.655, ya + 0.008, 1.16, 2.6565, yb - 0.008, 1.84), 'mirror')
    for k, (y, z, m, h) in enumerate(((2.06, 1.17, 'b_peach', 0.15), (2.17, 1.17, 'b_sky', 0.19), (2.30, 1.17, 'b_white', 0.13),
                                      (2.42, 1.17, 'b_mint', 0.16), (2.10, 1.41, 'b_lilac', 0.13), (2.24, 1.41, 'b_blush', 0.16),
                                      (2.38, 1.41, 'b_butter', 0.12), (2.15, 1.63, 'b_grey', 0.14), (2.33, 1.63, 'b_blush', 0.12))):
        bottle(f'mcb{k // 3}', 2.73, y, z + 0.002, 0.028, h, m)
    # WC: boxed cistern frame on the north wall with a shelf top; wall-hung pan
    wc = 'wc'
    tile_box(wc, 1.95, 3.20, 0.0, 2.55, D - 0.002, 1.10)
    obox(wc, 1.94, 3.19, 1.10, 2.56, D - 0.002, 1.13)
    add(wc, box(2.17, 3.195, 0.86, 2.33, 3.20, 0.97), 'metal')
    add(wc, rbox((2.25, 2.95, 0.33), (0.36, 0.50, 0.14), 0.06), 'white_gl')
    add(wc, rbox((2.25, 3.05, 0.25), (0.26, 0.30, 0.20), 0.08), 'white_gl')
    add(wc, rbox((2.25, 2.94, 0.415), (0.37, 0.50, 0.03), 0.014), 'white_gl')
    for k, (x, m) in enumerate(((2.06, 'tw_sky'), (2.40, 'tw_blush'))):
        add('wc_baskets', lathe([(0, 1.132), (0.10, 1.132), (0.11, 1.14), (0.11, 1.30), (0.104, 1.30), (0.10, 1.14), (0, 1.14)], 22,
                                (x + 0.04, 3.30)), 'woven')
        add('wc_baskets', rbox((x + 0.04, 3.30, 1.30), (0.16, 0.12, 0.05), 0.02), m)


# ------------------------------------------------------------------------------------------- entry door
def build_entry():
    add('edoor', box(1.705, -0.040, 0.004, 2.495, -0.002, 2.045), 'white_in')
    add('edoor', box(1.80, -0.002, 1.00, 1.95, 0.016, 1.018), 'metal')
    add('edoor', box(1.80, -0.058, 1.00, 1.95, -0.040, 1.018), 'metal')
    for b in (box(1.68, 0.0005, 0.0, 1.70, 0.012, DOOR_Z + 0.02), box(2.50, 0.0005, 0.0, 2.52, 0.012, DOOR_Z + 0.02),
              box(1.68, 0.0005, DOOR_Z, 2.52, 0.012, DOOR_Z + 0.02)):
        add('room', b, 'white_gl')


# ------------------------------------------------------------------------------------------- build
ADULT = TEEN = KID = None


def build():
    rk.reset()
    materials()
    build_shell()
    build_spine()
    build_shower()
    build_tower()
    build_doors()
    build_vanity()
    build_ne()
    build_entry()
    global ADULT, TEEN, KID
    ADULT = fg.figure('ad', 'adult', pose='stand', at=(2.06, 2.25, 90.0), floor=0.012, mat='bz_fig_adult')
    TEEN = fg.figure('tn', 'teen', pose='stand', at=(0.62, 2.15, -90.0), mat='bz_fig_teen')
    KID = fg.figure('kd', 'child', pose='stand', at=(0.64, 1.20, -90.0), floor=0.14, mat='bz_fig_child')


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch)


F1 = P(1.40, 0.16, 2.35, -8.0, -30.0)               # vfov 96
_d = np.array([-1.0, 0.0, 0.0])                     # the seam move: a slide west along the south wall
_p1 = np.array(F1['pos'])
V_SEAM = 0.28                                       # m/s along _d at the loop seam
ST = dict(
    S1=(F1, P(*(_p1 + _d * V_SEAM * 2.0), -8.0, -30.0)),
    S2=(P(2.70, 1.25, 1.55, -66.0, -8.0), P(2.32, 1.12, 1.50, -58.0, -10.0)),
    S3=(P(1.82, 0.45, 1.55, -78.0, -22.0), P(1.66, 1.08, 1.50, -100.0, -22.0)),
    S4=(P(1.98, 1.88, 1.55, 84.0, -8.0), P(2.06, 2.06, 1.50, 94.0, -10.0)),
    S5=(P(2.08, 1.05, 2.25, 180.0, -32.0), P(2.02, 1.00, 2.25, 245.0, -30.0)),
    S6=(P(1.40, 0.30, 2.30, 0.0, -50.0), P(1.40, 0.50, 4.00, -12.0, -70.0)),
    S7=(P(0.18, 1.84, 2.25, 58.0, -40.0), P(0.22, 1.88, 2.22, 48.0, -38.0)),
    S8=(P(1.50, 0.86, 1.50, -68.0, -28.0), P(1.45, 0.70, 1.47, -76.0, -28.0)),
    S9=(P(1.65, 2.95, 2.30, 128.0, -34.0), P(1.72, 2.85, 2.28, 118.0, -33.0)),
    S10=(P(*(_p1 - _d * V_SEAM * 2.60), -8.0, -30.0), F1),
)
ST_VFOV = dict(S1=96.0, S2=84.0, S4=58.0, S5=74.0, S6=78.0, S7=95.0, S10=96.0)
HOLDS_T = [(0.00, 2.00, 'S1'), (2.25, 4.20, 'S2'), (4.45, 6.40, 'S3'), (6.60, 7.85, 'S4'), (7.85, 9.45, 'S5'),
           (9.70, 12.95, 'S6'), (12.95, 13.70, 'S7'), (13.70, 14.55, 'S8'), (14.55, 15.40, 'S9'), (15.40, 18.00, 'S10')]

def s6_cam(t):
    """The wow crane: 85 % of the rise by the first door (11.50), yaw against each door in turn."""
    u = c01((t - 9.70) / 2.80)
    r = 1 - (1 - u) ** 1.7
    a, b = ST['S6']
    pos = tuple(np.array(a['pos']) + r * (np.array(b['pos']) - np.array(a['pos'])))
    pitch = a['pitch'] + r * (b['pitch'] - a['pitch'])
    keys = [(9.70, 0.0), (11.50, -14.0), (12.00, 14.0), (12.50, -10.0), (12.95, -13.0)]
    yaw = keys[-1][1]
    for (t0, y0), (t1, y1) in zip(keys, keys[1:]):
        if t0 <= t < t1:
            v = (t - t0) / (t1 - t0)
            yaw = y0 + (y1 - y0) * (v if t0 >= 12.50 else smooth(v))
            break
    return dict(pos=pos, yaw=yaw, pitch=pitch, vfov=78.0 + 8.0 * r)


def make_camera():
    if os.environ.get('ROOM_ST'):
        names = os.environ['ROOM_ST'].split(',')
        end = os.environ.get('ROOM_END') == '1'
        sts = [(ST[n][1], ST[n][0]) if end else ST[n] for n in names]
        holds = [(k, k + 1, s) for k, s in enumerate(sts)]
        cam = hold_camera(holds, 85.0, rest=True)
        return lambda t: dict(cam(t), vfov=ST_VFOV.get(names[min(len(names) - 1, int(t))], 85.0))
    if REST:
        holds = [(t0, t1, ST[n]) for t0, t1, n in HOLDS_T]
        cam = hold_camera(holds, 85.0, rest=True)
        return lambda t: dict(cam(t), vfov=ST_VFOV.get(HOLDS_T[min(len(HOLDS_T) - 1, int(t))][2], 85.0))
    holds = [(t0, t1, ST[n]) for t0, t1, n in HOLDS_T]
    cam = hold_camera(holds, 85.0, lift=2.0, final_lift=0.0)

    def camera(t):
        c = cam(t)
        if 9.70 <= t < 12.95:
            c = s6_cam(t)
        vf = 85.0
        for i, (t0, t1, n) in enumerate(HOLDS_T):
            nxt = HOLDS_T[i + 1][0] if i + 1 < len(HOLDS_T) else t1
            if t0 <= t < t1 and n in ST_VFOV:
                vf = ST_VFOV[n]
            elif t1 <= t < nxt:                    # swing: blend the lens between the two stations
                a = ST_VFOV.get(n, 85.0); b = ST_VFOV.get(HOLDS_T[i + 1][2], 85.0)
                vf = a + (b - a) * smooth((t - t1) / (nxt - t1))
        return dict(c, vfov=vf)
    return camera


camera = make_camera()


# ------------------------------------------------------------------------------------------- motion functions
def tower_ang(t):
    """Tower angle in degrees (0 at rest, -90 after the turn; clockwise seen from above)."""
    if REST:
        return float(os.environ.get('ROOM_TOWER', '0'))
    if t < T_TURN0:
        return 0.0
    if t < T_TURN1:
        return -93.0 * smooth((t - T_TURN0) / (T_TURN1 - T_TURN0))
    tau = t - T_TURN1
    return -90.0 - 3.0 * math.exp(-tau / 0.05) * math.cos(2 * math.pi * tau / 0.20)


def tower_hook(t):
    """Matrix of the hook flight (from the camera), identity after it lands."""
    if REST or t >= T_HOOK:
        tau = 0.0 if REST else t - T_HOOK
        s = 1.0 if REST else Timeline.settle(tau, 0.012)
        piv = (C[0], C[1], 0.0)
        return about(piv, S(s, s, s))
    u = c01((t - T_HOOK0) / (T_HOOK - T_HOOK0))
    cam = np.array(F1['pos'])
    piv = np.array([C[0], C[1], 1.2])
    off = (1 - smooth(u)) * 0.78 * (cam - piv)
    s = 0.55 + 0.45 * smooth(u / 0.4)
    return T(*off) @ about(piv, S(s, s, s))


def tower_M(t):
    return tower_hook(t) @ about((C[0], C[1], 0.0), R('z', math.radians(tower_ang(t))))


def leaf_ext(t, dock, t0):
    """Extension 0..1 of a leaf that starts at t0 and docks at dock; retracts 16.10-16.60."""
    if REST:
        return 1.0 if os.environ.get('ROOM_DOORS') == '1' else 0.0
    if t < t0:
        return 0.0
    if t < T_RET0:
        u = (t - t0) / (dock - t0)
        return eob(u, 0.6) if u < 1 else 1.0
    return 1.0 - smooth((t - T_RET0) / (T_RET1 - T_RET0))


def leaf_M(spec, t):
    nm, x0, x1, y0, y1, off = spec
    west = nm.startswith('dw')
    k = 'ABC'.index(nm[-1])
    dock, t0 = (DW_DOCK[k], DW0) if west else (DE_DOCK[k], DE0)
    e = leaf_ext(t, dock, t0)
    Ms = T(off * (1 - e), 0, 0)
    a = tower_ang(t)
    return about((C[0], C[1], 0.0), R('z', math.radians(a + 90.0))) @ Ms


def entry_ang(t):
    if REST:
        return 0.0
    if 7.85 <= t < 9.45:
        return -88.0 * eoc((t - 7.85) / 0.22)
    if 9.45 <= t < 9.65:
        return -88.0 * (1 - ((t - 9.45) / 0.20) ** 2)
    if 9.65 <= t < 9.95:
        tau = t - 9.65
        return 1.2 * math.exp(-tau / 0.04) * math.sin(math.pi * tau / 0.07)
    return 0.0


# ------------------------------------------------------------------------------------------- lights
LK = float(os.environ.get('ROOM_LK', '0.55'))     # overall room light level (calibrated on probes)
LCEIL = tuple(v * LK for v in (13.0, 13.0, 12.8))
LSKY = tuple(v * LK for v in (9.0, 9.4, 10.2))
LTOP = tuple(v * LK for v in (0.55, 0.55, 0.56))
LHALL = tuple(v * LK for v in (5.0, 4.95, 4.85))
LLED = (26.0, 25.4, 24.0)
LDOLL = tuple(v * LK for v in (1.1, 1.1, 1.1))
LFILL = tuple(v * LK for v in (1.6, 1.6, 1.58))


def ramp(t, t0, dt=0.15):
    return c01((t - t0) / dt)


def in_ceil_hide(t):
    return CEIL_HIDE[0] <= t < CEIL_HIDE[1]


def lstate(t):
    if REST:
        on = 1.0 if os.environ.get('ROOM_LIT', '1') == '1' else 0.0
        return dict(lmir=1.0, mcab=on, niche=on, plinth=on, tower=on, doll=1.0 if os.environ.get('ROOM_NOCEIL') == '1' else 0.0,
                    fill=1.0)
    s = {}
    s['lmir'] = ramp(t, 5.25, 0.10)
    s['mcab'] = 1.0 if (6.70 <= t < 7.55) or t >= 14.65 else 0.0
    s['niche'] = ramp(t, 12.55)
    s['plinth'] = ramp(t, 13.85)
    s['tower'] = ramp(t, 17.15)
    s['doll'] = 1.0 if in_ceil_hide(t) else 0.0
    s['fill'] = 2.0 if 12.95 <= t < 13.70 else 1.0
    return s


def lights(mats4, vis):
    t = float(mats4['clock'][0, 3]) if 'clock' in mats4 else 0.0
    s = lstate(t)

    def k(L, f):
        return tuple(v * f for v in L)
    Ls = []
    Ls.append(rect_light((2.55, D + 0.055, 1.45), (0, 0, 0.70), (-0.60, 0, 0), LSKY, always=1))                 # 0 window (-y)
    Ls.append(rect_light((1.70, -0.9, 0.1), (0, 0, 2.0), (0.80, 0, 0), LHALL))                                     # 1 hall fill (+y)
    Ls.append(rect_light((0.2, 0.2, H - 0.02), (0, 3.0, 0), (2.4, 0, 0), LTOP))                                    # 2 ceiling bounce
    on_ceil = 0.0 if in_ceil_hide(t) and not REST else 1.0
    for x0, y0 in ((1.11, 0.56), (0.37, 2.31), (1.85, 2.31)):                                                       # 3-5 ceiling panels
        Ls.append(rect_light((x0, y0, H - 0.008), (0, 0.58, 0), (0.58, 0, 0), k(LCEIL, 1.0)))
    Ls.append(rect_light((0.03, 0.22, 1.10), (0, 1.26, 0), (0, 0, 0.70), k((6.0, 5.9, 5.7), s['lmir'])))          # 6 lit mirror glow (+x)
    Ls.append(rect_light((2.69, 2.00, 1.83), (0.10, 0, 0), (0, 0.50, 0), k(LLED, s['mcab'])))                     # 7 cabinet (down)
    Ls.append(rect_light((NICHE[0] + 0.02, D + 0.008, NICHE[3] - 0.009), (0, 0.02, 0), (0.56, 0, 0), k(LLED, s['niche'])))   # 8 niche
    Ls.append(rect_light((0.37, VY0 + 0.05, 0.145), (0, 1.30, 0), (0.02, 0, 0), k(LLED, s['plinth'])))           # 9 plinth
    Mt = tower_M(t)
    c0 = (Mt @ np.array([C[0] + BACK_X + 0.003, C[1] - 0.22, TH - 0.053, 1.0]))[:3]
    eu = Mt[:3, :3] @ np.array([0, 0.44, 0]); ev = Mt[:3, :3] @ np.array([0.012, 0, 0])
    Ls.append(rect_light(tuple(c0), tuple(eu), tuple(ev), k(LLED, s['tower'])))                                    # 10 tower bay
    Ls.append(rect_light((-0.3, -0.3, 3.4), (0, 4.0, 0), (3.4, 0, 0), k(LDOLL, s['doll'])))                       # 11 overhead fill
    Ls.append(rect_light((0.4, 0.4, 2.30), (0, 2.6, 0), (2.0, 0, 0), k(LFILL, s['fill'])))                        # 12 low fill
    return Ls


BLENDER = dict(
    exposure=-0.30,
    persistent=False,                  # fresh scene data each frame (long sequential renders)
    look='AgX - Medium High Contrast',
    separate=['studio'],
    glass=['glass'],
    fill_lights=[1, 2, 11, 12],
    wood_scale=(55.0, 1.6),
    bake_px={'floor': 0.0015},
    world=0.05,
)


# ------------------------------------------------------------------------------------------- timeline
LEAVES = None


def tower_pieces():
    return ['tower', 'tower_post', 'tower_led', 'button', 'tw_basket', 'top_basket'] + [f'tw{k}' for k in range(6)]


def rest_timeline():
    tl = Timeline(rk, FPS)
    hide = lambda t: (I4, False)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    for nm in tower_pieces():
        tl.custom(nm, lambda t: (tower_M(0.0), True))
    for sp in leaf_specs():
        tl.custom(sp[0], lambda t, sp=sp: (leaf_M(sp, 0.0), True))
    if os.environ.get('ROOM_NOCEIL') == '1':
        for nm in ('ceil', 'ceil_pan'):
            tl.custom(nm, hide)
    if os.environ.get('ROOM_FIGS') != '1':
        for nm in ADULT.pieces + TEEN.pieces + KID.pieces:
            tl.custom(nm, hide)
    if os.environ.get('ROOM_LIT', '1') != '1':
        for nm in ('niche_led', 'tower_led'):
            tl.custom(nm, hide)
    return tl


def timeline():
    if REST:
        return rest_timeline()
    return story_timeline()


def music_cfg():
    return {"bpm": 120, "MUSIC": {"drop_at": 0.0, "chords": [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                  "roots": [45, 41, 43, 40], "pluck_bars": [1], "riser": False, "hush": [[10.50, 11.50]]}}


# figure poses (kept inside this project, prefix bz_)
BZ = dict(
    bz_press=dict(sh_r=78, sh_r_out=4, elbow_r=10, spine=4, neck=2, sh_l_out=5, elbow_l=8),
    bz_brush=dict(sh_r=62, sh_r_out=14, sh_r_rot=-10, elbow_r=128, neck=6, spine=4, sh_l=34, sh_l_out=6, elbow_l=40),
    bz_hair=dict(sh_l=142, sh_r=142, sh_l_out=34, sh_r_out=34, elbow_l=118, elbow_r=118, neck=4, spine=-2),
    bz_lean=dict(spine=12, neck=-6, sh_l=20, sh_r=20, elbow_l=20, elbow_r=20, hip_l=6, hip_r=6),
)


def brushing(t0):
    def f(t):
        p = dict(BZ['bz_brush'])
        w = math.sin(2 * math.pi * 3.2 * (t - t0))
        p['elbow_r'] += 7 * w; p['sh_r_out'] += 5 * w
        return p
    return f


def hairdo(t0):
    def f(t):
        p = dict(BZ['bz_hair'])
        w = math.sin(2 * math.pi * 1.6 * (t - t0))
        p['elbow_l'] += 10 * w; p['elbow_r'] -= 10 * w; p['neck_turn'] = 8 * w; p['spine_side'] = 3 * w
        return p
    return f


def walk_path(points, t0, t1, fig, end_yaw=None, turn=0.25, ramp_=0.3):
    """Walk through points without stopping (Catmull-Rom path, trapezoid speed) -> (pose_fn, at_fn) on [t0, t1]."""
    pts = np.array(points, float)
    stride = 0.7 * (fig.p['ankle'] + fig.p['shin'] + fig.p['thigh'])
    ext = np.vstack([pts[0] - (pts[1] - pts[0]), pts, pts[-1] + (pts[-1] - pts[-2])])
    samp = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        tt = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            tt.append(tt[-1] + max(np.linalg.norm(b - a) ** 0.5, 1e-4))
        for u in np.linspace(tt[1], tt[2], 60, endpoint=False):
            A1 = (tt[1] - u) / (tt[1] - tt[0]) * p0 + (u - tt[0]) / (tt[1] - tt[0]) * p1
            A2 = (tt[2] - u) / (tt[2] - tt[1]) * p1 + (u - tt[1]) / (tt[2] - tt[1]) * p2
            A3 = (tt[3] - u) / (tt[3] - tt[2]) * p2 + (u - tt[2]) / (tt[3] - tt[2]) * p3
            B1 = (tt[2] - u) / (tt[2] - tt[0]) * A1 + (u - tt[0]) / (tt[2] - tt[0]) * A2
            B2 = (tt[3] - u) / (tt[3] - tt[1]) * A2 + (u - tt[1]) / (tt[3] - tt[1]) * A3
            samp.append((tt[2] - u) / (tt[2] - tt[1]) * B1 + (u - tt[1]) / (tt[2] - tt[1]) * B2)
    samp.append(pts[-1])
    samp = np.array(samp)
    cum = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(samp, axis=0), axis=1))])
    L = float(cum[-1]); Tt = t1 - t0
    r = min(ramp_, Tt / 2); vmax = L / max(Tt - r, 1e-6)

    def s_of(t):
        tau = c01((t - t0) / Tt) * Tt
        if tau < r:
            return 0.5 * vmax * tau * tau / r
        if tau < Tt - r:
            return 0.5 * vmax * r + vmax * (tau - r)
        return L - 0.5 * vmax * (Tt - tau) ** 2 / r

    def pos(s):
        s = min(max(s, 0.0), L)
        return np.array([np.interp(s, cum, samp[:, 0]), np.interp(s, cum, samp[:, 1])])

    def at_fn(t):
        s = s_of(t)
        p = pos(s)
        a, b = pos(s - 0.12), pos(s + 0.12)
        d = b - a
        yaw = math.degrees(math.atan2(d[0], d[1])) if np.linalg.norm(d) > 1e-6 else (end_yaw or 0.0)
        if end_yaw is not None and t > t1 - turn:
            u = smooth((t - (t1 - turn)) / turn)
            yaw = yaw + ((end_yaw - yaw + 180) % 360 - 180) * u
        if end_yaw is not None and t >= t1:
            yaw = end_yaw
        return (float(p[0]), float(p[1]), yaw)

    def pose_fn(t):
        s = s_of(t)
        amt = smooth(min(s, L - s) / (0.5 * stride))
        return fg.walk_pose(s / (2 * stride), amt)
    return pose_fn, at_fn


def piecewise(*segs):
    """segs = (t_start, fn) in time order; returns the fn of the latest segment that has started."""
    def f(t):
        cur = segs[0][1]
        for t0, fn in segs:
            if t >= t0:
                cur = fn
        return cur(t) if callable(cur) else cur
    return f


def story_timeline():
    tl = Timeline(rk, FPS)

    def ev(t, name, s=0.5, kind='tick', **kw):
        tl.events.append(dict(t=round(t, 3), name=name, strength=s, kind=kind, **kw))

    def appear(name, t_on, t_off=None, base=None):
        def f(t):
            v = t >= t_on and (t_off is None or t < t_off)
            if base is not None:
                M, bv = base(t)
                return M, v and bv
            return I4, v
        tl.custom(name, f)
        return f

    def fly(name, t1, off, s=0.5, kind='thud', dt=0.22, arc=0.05, parent=None):
        piv = tl.cen[name]; off = np.array(off, float); t0 = t1 - dt

        def f(t):
            if t < t0:
                return I4, False
            u = (t - t0) / dt
            B, bv = parent(t) if parent is not None else (I4, True)
            if u < 1:
                o = (1 - eoc(u)) * off + np.array([0, 0, arc * math.sin(math.pi * u)])
                sc = 0.6 + 0.4 * smooth(u / 0.3)
            else:
                o = np.zeros(3); sc = tl.settle(t - t1, 0.015)
            return B @ T(*o) @ about(piv, S(sc, sc, sc)), bv
        tl.custom(name, f)
        if kind != 'none':
            ev(t1, name, s, kind)
        return f

    def drop(name, t1, h=0.25, s=0.4, kind='pip', parent=None, dt=0.14):
        return tl.drop(name, t1 - dt, t1, h, 0.05, s, kind, parent=parent)

    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    # ---- ceiling hides while the camera cranes through it (S6)
    for nm in ('ceil', 'ceil_pan'):
        tl.custom(nm, lambda t: (I4, not in_ceil_hide(t)))
    # ================= S1 (0-2.0): the hook, the spine, the shower, the rug
    tw_f = lambda t: (tower_M(t), t >= T_HOOK0)
    for nm in ('tower', 'tower_post', 'button'):
        tl.custom(nm, tw_f)
    ev(T_HOOK, 'hook_deep', 1.0, 'deep'); ev(T_HOOK, 'hook_thud', 0.9, 'thud')
    tl.custom('tower_led', lambda t: (tower_M(t), t >= 17.15))
    fly('spine', 0.60, (-1.30, 0.0, 0.0), 0.8, 'thud', dt=0.26, arc=0.10)
    fly('tray', 0.80, (0.0, 0.0, 0.45), 0.5, 'thud', dt=0.16, arc=0.0)
    tl.slide('glass', 0.82, 1.00, (-0.90, 0, 0), 0.6, 0.5, 'tink')
    tl.custom('niche_led', lambda t: (I4, t >= 12.55))
    for k, t1 in enumerate((1.62, 1.72, 1.85)):
        drop(f'nb{k}', t1, 0.22, 0.45, 'pip', dt=0.12)
    fly('wc', 1.15, (0.0, -0.80, 0.10), 0.8, 'thud', dt=0.22)
    tl.slide('ne_vanity', 1.18, 1.35, (0, -0.70, 0), 0.8, 0.7, 'thud')
    fly('rain', 1.50, (0.0, 0.0, 0.25), 0.4, 'tink', dt=0.14, arc=0.0)
    drop('rug', 0.45, 0.35, 0.6, 'thud', dt=0.14)
    drop('wc_baskets', 2.00, 0.25, 0.4, 'tick', dt=0.14)
    drop('mat_nw', 1.30, 0.30, 0.4, 'tick', dt=0.14)
    drop('mat_ne', 1.88, 0.30, 0.4, 'tick', dt=0.14)
    appear('hamper', 1.95)
    fly('rmirror', 1.75, (0.6, -0.4, 0.0), 0.4, 'tick', dt=0.18); appear('nw_hook', 1.75)
    drop('nw_towel', 13.20, 0.30, 0.5, 'none', dt=0.16)
    # ================= S2 (2.25-4.2): the tower bay fills with rolled towels, rising notes
    tw_on = lambda t0: (lambda t: (tower_M(t), t >= t0))
    tl.custom('tw_basket', tw_on(2.20))
    for k, t1 in enumerate((2.50, 2.75, 3.00, 3.25, 3.50, 3.75)):
        drop(f'tw{k}', t1, 0.20, 0.5, 'none', parent=lambda t: (tower_M(t), True), dt=0.14)
        tl.events.pop() if tl.events and tl.events[-1]['name'] == f'tw{k}' else None
        ev(t1, f'tw_note{k}', 0.55, 'pluck_step', note=k)
        ev(t1, f'tw_pip{k}', 0.4, 'pip')
    drop('top_basket', 4.00, 0.25, 0.5, 'tick', parent=lambda t: (tower_M(t), True), dt=0.16)
    # ================= S3 (4.45-6.4): double vanity, basins, lit mirror, drawer, toe-kick step
    tl.slide('vanity', 4.28, 4.50, (1.10, 0, 0), 0.8, 0.8, 'thud')
    drop('basin0', 4.95, 0.30, 0.5, 'clink')
    drop('basin1', 5.10, 0.30, 0.5, 'clink')
    fly('lmirror', 5.25, (0.9, -0.2, 0.0), 0.6, 'thud', dt=0.2)
    appear('lm_led', 5.25)

    def vdr(t):
        k = 0.0
        if t >= 5.40:
            if t < 5.95:
                k = eob((t - 5.40) / 0.18, 1.1)
            elif t < 6.11:
                k = 1 - smooth((t - 5.95) / 0.16)
            else:
                tau = t - 6.11
                k = -0.02 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.12)
        return T(0.30 * k, 0, 0), t >= 4.80
    tl.custom('vdrawer', lambda t: (tl.anims['vanity'](t)[0] @ vdr(t)[0], t >= 4.55))
    ev(5.40, 'vdr_open', 0.5, 'zip', len=0.14); ev(6.11, 'vdr_shut', 0.6, 'thud')
    for k, t1 in enumerate((5.60, 5.72, 5.84)):
        drop(f'org{k}', t1, 0.20, 0.45, 'pip', parent=lambda t: (vdr(t)[0], True), dt=0.12)

    def step_k(t):
        if t < 6.10:
            return 0.0
        if t < 6.32:
            return eob((t - 6.10) / 0.14, 1.4)
        if t < 6.48:
            return 1 - smooth((t - 6.32) / 0.16)
        if t < 9.30:
            return 0.0
        return eob((t - 9.30) / 0.14, 1.4)
    tl.custom('step', lambda t: (tl.anims['vanity'](t)[0] @ T(0.38 * step_k(t), 0, 0), t >= 4.55))
    ev(6.24, 'step_boing', 0.6, 'boing'); ev(6.48, 'step_in', 0.5, 'click')
    # ================= S4 (6.6-7.7): NE basin, mirror cabinet (opens, fills, shuts), WC, baskets
    fly('mcab', 6.66, (-0.70, 0.0, 0.0), 0.6, 'thud', dt=0.18)
    appear('mc_led', 6.66)

    def mcd_ang(t):
        if REST:
            return 0.0
        a = 0.0
        for to, tc in ((6.70, 7.50), (14.90, 15.20)):
            if to <= t < tc:
                a = 100.0 * eoc((t - to) / 0.16)
            elif tc <= t < tc + 0.14:
                a = 100.0 * (1 - ((t - tc) / 0.14) ** 2)
        return a
    tl.custom('mcd0', lambda t: (tl.anims['mcab'](t)[0] @ about((2.664, 1.982, 0), R('z', math.radians(mcd_ang(t)))), t >= 6.44))
    tl.custom('mcd1', lambda t: (tl.anims['mcab'](t)[0] @ about((2.664, 2.518, 0), R('z', -math.radians(mcd_ang(t)))), t >= 6.44))
    ev(6.70, 'mc_open', 0.5, 'swish'); ev(7.64, 'mc_shut', 0.6, 'thud')
    for k, t1 in enumerate((6.80, 7.00, 7.25)):
        drop(f'mcb{k}', t1, 0.15, 0.45, 'pip', dt=0.10)
    # ================= S5 (7.9-9.7): the morning rush at the entry door
    tl.custom('edoor', lambda t: (about((2.50, 0.0, 0.0), R('z', math.radians(entry_ang(t)))), True))
    ev(7.85, 'door_open', 0.6, 'swish'); ev(8.07, 'door_stop', 0.4, 'bonk')
    ev(9.65, 'door_shut', 0.7, 'thud')
    # the crowd: three in the doorway, a shoulder bump, then the rush
    tp, ta = walk_path([(1.80, -0.46), (1.45, 0.55), (1.05, 1.25), (0.82, 1.60), (0.66, 2.15)], 8.42, 10.15, TEEN, end_yaw=-90.0)
    kp, ka = walk_path([(2.05, -0.12), (1.40, 0.42), (0.80, 0.80)], 8.36, 9.10, KID, end_yaw=-20.0)
    apos, aat = walk_path([(2.32, -0.50), (2.10, 0.35), (1.95, 0.95), (1.88, 1.28)], 8.55, 9.70, ADULT, end_yaw=-50.0)
    a2p, a2a = walk_path([(1.88, 1.28), (2.08, 1.50), (2.06, 2.25)], 10.62, 11.38, ADULT, end_yaw=90.0)

    def bump(t, t0, dx):
        u = c01((t - t0) / 0.30)
        return dx * math.sin(math.pi * u)
    TEEN.animate(tl, pose=piecewise((0.0, lambda t: fg.lerp_pose('stand', BZ['bz_lean'], math.sin(math.pi * c01((t - 8.12) / 0.32)))),
                                    (8.42, tp), (10.15, hairdo(10.15))),
                 at=piecewise((0.0, lambda t: (1.80 + bump(t, 8.14, 0.035), -0.46, 0.0)), (8.42, ta), (10.15, (0.66, 2.15, -90.0))),
                 visible=lambda t: t >= 7.90)
    ADULT.animate(tl, pose=piecewise((0.0, lambda t: fg.lerp_pose('stand', BZ['bz_lean'], math.sin(math.pi * c01((t - 8.12) / 0.32)))),
                                     (8.55, apos), (9.70, 'stand'),
                                     (10.25, fg.track([(10.25, 'stand'), (10.45, BZ['bz_press']), (10.55, BZ['bz_press']), (10.62, 'stand')])),
                                     (10.62, a2p), (11.38, brushing(11.38))),
                  at=piecewise((0.0, lambda t: (2.32 - bump(t, 8.14, 0.035), -0.50, 0.0)), (8.55, aat), (9.70, (1.88, 1.28, -50.0)),
                               (10.62, a2a), (11.38, (2.06, 2.25, 90.0))),
                  visible=lambda t: t >= 7.90)
    ev(8.30, 'bump', 0.5, 'bwomp')

    KH0, KH1 = 9.55, 9.85                      # the hop onto the step, after the teen has passed

    def kid_at(t):
        if t < 8.36:
            return (2.05, -0.12, 0.0)
        if t < KH0:
            return ka(t)
        u = smooth(c01((t - KH0) / (KH1 - KH0)))
        return (0.80 + (0.64 - 0.80) * u, 0.80 + (1.20 - 0.80) * u, -20.0 + (-90.0 + 20.0) * u)

    def kid_floor(t):
        if t < KH0:
            return 0.0
        u = c01((t - KH0) / (KH1 - KH0))
        return 0.14 * u + 0.10 * math.sin(math.pi * u)
    KID.animate(tl, pose=piecewise((0.0, 'stand'), (8.36, kp), (9.10, 'stand'),
                                   (KH0, lambda t: fg.lerp_pose('stand', fg.POSES['step_up'], math.sin(math.pi * c01((t - KH0) / (KH1 - KH0))))),
                                   (KH1, brushing(KH1))),
                at=kid_at, floor=kid_floor, visible=lambda t: t >= 7.90)
    ev(9.44, 'step_out', 0.6, 'boing'); ev(KH1, 'kid_hop', 0.5, 'pip')
    ev(8.70, 'steps1', 0.25, 'tick'); ev(9.00, 'steps2', 0.25, 'tick')
    # ================= S6 (9.95-12.75): the button, the turn, the doors
    ev(10.50, 'button', 0.6, 'bip')
    ev(T_TURN0, 'turn_hum', 0.7, 'hum', dur=0.80)
    ev(T_TURN1, 'turn_clunk', 0.9, 'clunk'); ev(T_TURN1, 'turn_deep', 0.6, 'deep')
    for sp in leaf_specs():
        tl.custom(sp[0], lambda t, sp=sp: (leaf_M(sp, t), t >= 9.0))
    ev(DW0, 'dw_zip', 0.6, 'zip', len=0.40)
    for k, td in enumerate(DW_DOCK):
        ev(td, f'dw_dock{k}', 0.5 + 0.2 * k, 'clack' if k == 2 else 'tick')
    ev(DE0, 'de_zip', 0.6, 'zip', len=0.40)
    for k, td in enumerate(DE_DOCK):
        ev(td, f'de_dock{k}', 0.5 + 0.2 * k, 'clack' if k == 2 else 'tick')
    ev(12.55, 'zones', 0.7, 'chime2')
    appear('jambs', 0.62)
    # ================= S7-S9 (12.95-15.65): each zone in use, its light comes on
    ev(13.20, 'nw_towel', 0.5, 'tick')
    ev(13.85, 'plinth_on', 0.6, 'chime')
    drop('kcup', 14.20, 0.25, 0.5, 'pip', dt=0.14)
    ev(14.65, 'cab_on', 0.6, 'chime'); ev(14.90, 'cab_open', 0.4, 'swish'); ev(15.34, 'cab_shut', 0.5, 'thud')
    # ================= S10 (15.95-18.0): the doors glide home, the tower bay lights, drift into frame 1
    ev(T_RET0, 'ret_zip', 0.5, 'zip', len=0.40)
    ev(17.15, 'tower_on', 0.7, 'chime2'); ev(17.00, 'ret_home', 0.7, 'clunk')
    drop('glass_towel', 16.25, 0.30, 0.5, 'tick', dt=0.16)
    for i in range(4):
        ev(17.15 + 0.1 * i, f'ripple{i}', 0.4, 'pluck_step', note=5 + i)
    return tl


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))
    dur = (len(os.environ['ROOM_ST'].split(',')) if os.environ.get('ROOM_ST') else len(HOLDS_T)) if REST else DUR
    timeline().export(dur, camera, lights, out)
