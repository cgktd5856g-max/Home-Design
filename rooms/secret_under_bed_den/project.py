"""The Secret Gaming Room Under the Bed (N5): a bright teen bedroom whose lift-up bed hides a hatch to a gaming den.
A 3.4 x 3.8 m bedroom, 2.7 m high. The oak box bed lies along the south wall (head west). Its base lifts on two gas
struts, hinged at the head. Inside the box, near the foot, a 0.55 x 0.60 hatch opens onto a vertical oak ladder down
into a 2.4 x 2.0 m den, 2.1 m high, directly under the bed. Hook: the teen with a controller at the glowing hatch in
the bare room; the bed box slams over it. The bedroom builds (bed, wardrobe wall, desk under the blinded window,
bookcase, rug, pendant). He checks the door, lifts the bed, the hatch opens, and a cut-away (section plane y = 0)
follows him down the ladder. WOW: LED strips flick on and the den builds around him: rug, beanbag, low desk, monitor,
posters, fairy lights, headphones, packed game shelves, a mini fridge of cans, a snack drawer. He drops into the
beanbag. Funny beat in the dollhouse section: Mum opens the door, looks round the tidy room, shrugs and leaves; below,
he waves. A drifting wide ends it. White shell, light oak, dusty-blue accent. 40 s.
    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    ROOM_CUT=1 (section: south walls hidden) for the rest probes; ROOM_LIFT=1 (bed lifted, hatch open)
Units: metres. x = east, y = north, z = up. Bedroom floor top at z = 0.
"""
import json
import math
import os
import sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import (srgb, mat, add, box, grid_tris, lathe, rprof, tube, ellipsoid, rbox, T, S, R, about, xform, wood,
                     wood_mats, rect_light, sphere_light, spot_rect)
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
import kitprops as kp
try:
    import polyhaven as ph
except Exception:
    ph = None
REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
REST_CAM = os.environ.get('ROOM_CAM')
REST_CUT = int(os.environ.get('ROOM_CUT', '0'))
REST_LIFT = os.environ.get('ROOM_LIFT') == '1'
KIT = os.environ.get('NOKIT') != '1'
W, D, H = 3.4, 3.8, 2.7
FPS = 25
DUR = 24.0 if REST else 40.0
BPM = 122.0
SLAB = -0.22                    # underside of the bedroom floor slab (the den ceiling)
DZ0 = -2.32                     # den floor top
DX1, DY1 = 2.40, 2.00           # den interior x 0..DX1, y 0..DY1
BX0, BX1, BY0, BY1 = 0.08, 2.18, 0.04, 1.30   # bed box outside
BH = 0.36                       # box rail height
RT = 0.03                       # rail thickness
HX, HZ = 0.22, 0.40             # lift hinge (axis along y)
LIFT_A = 65.0                   # degrees
HAT = (1.40, 1.95, 0.30, 0.90)  # hatch x0, x1, y0, y1 (hinged on its north edge)
LADX = 1.935                    # ladder rails (vertical), rungs stick out to the west
LADY = (0.42, 0.78)
RUNGS = [DZ0 + 0.30 + 0.28 * k for k in range(7)]       # -2.02 .. -0.34
WARD = (0.0, 2.10, 3.22)        # wardrobe x0, x1, front y
WZ = 2.42                       # wardrobe top
DOOR = (2.45, 3.25, 2.10)       # bedroom door on the north wall: x0, x1, top
WIN = (1.50, 2.70, 0.95, 2.35)  # east window y0, y1, z0, z1
DESK = (2.82, 1.42, 2.78, 0.76)  # x0, y0, y1, top (to the east wall)
BOOK = (2.96, 0.012, 1.25, 2.20)  # x0, y0, y1, top (to the east wall)
SUN_DIR = np.array([-0.80, -0.36, -0.50]) / np.linalg.norm([-0.80, -0.36, -0.50])
NSL = 46                        # blind slats
SL_TOP, SL_BOT = WIN[3] - 0.06, WIN[2] + 0.04
SL_P = (SL_TOP - SL_BOT) / (NSL - 1)
CAPTIONS = []
# ------------------------------------------------------------------------------------------- geometry helpers
def disc(inst, c, r, z0, z1, m, n=28):
    add(inst, lathe(rprof(r, z0, z1, min(0.004, (z1 - z0) * 0.45), 3), n, c), m)
def pillow(inst, c, size, tilt, m, yaw=0.0):
    c = np.array(c, float)
    hw, t0, hh = size[0] / 2, size[1], size[2] / 2
    n = 18
    us = np.linspace(-1, 1, n)
    for sg in (1, -1):
        V = np.zeros((n, n, 3))
        for i, u in enumerate(us):
            for j, v in enumerate(us):
                th = t0 * 0.5 * max(0.0, (1 - abs(u) ** 3.5) * (1 - abs(v) ** 3.5)) ** 0.55 + 0.004
                corner = 1 - 0.06 * (abs(u) * abs(v)) ** 3
                V[i, j] = (u * hw * corner, sg * th, v * hh * corner)
        add(inst, xform(grid_tris(V), T(*c) @ R('z', yaw) @ R('x', tilt)), m)
def placed(fn, inst, M, *a, **kw):
    fn('_tmp', (0.0, 0.0, 0.0), *a, **kw)
    parts = rk.INST.pop('_tmp'); rk.ORDER.remove('_tmp')
    if inst not in rk.INST:
        rk.INST[inst] = []; rk.ORDER.append(inst)
    Rm = M[:3, :3].astype(np.float32); tv = M[:3, 3].astype(np.float32)
    for P, N, mi in parts:
        rk.INST[inst].append(((P @ Rm.T + tv).astype(np.float32), (N @ Rm.T).astype(np.float32), mi))
def duvet(inst, x0, x1, y0, y1, z_top, z_hem, r, m, seed, puff=0.016):
    """A draped duvet on a bed against the south wall: wrinkled top, skirts on the north side and the east (foot) end."""
    phs = np.random.default_rng(seed).uniform(0, 6.283, 5)
    yc, hw = (y0 + y1) / 2, (y1 - y0) / 2
    def wob(x, y):
        return (0.008 * math.sin(x * 8 + phs[0]) * math.sin(y * 6 + phs[1]) + 0.005 * math.sin(x * 17 + y * 11 + phs[2])
                + puff * max(0.0, 1 - ((y - yc) / hw) ** 2))
    nx, ny = 36, 26
    V = np.zeros((nx, ny, 3))
    for i, x in enumerate(np.linspace(x0, x1, nx)):
        for j, y in enumerate(np.linspace(y0, y1, ny)):
            V[i, j] = (x, y, z_top + wob(x, y))
    add(inst, grid_tris(V), m)
    def skirt(along, fixed, sign, lo, hi):
        nu, nv = 30, 11
        V = np.zeros((nu, nv, 3))
        for i, u in enumerate(np.linspace(lo, hi, nu)):
            fold = 0.011 * math.sin(u * 14 + phs[3]) + 0.005 * math.sin(u * 31 + phs[4])
            for j in range(nv):
                tt = j / (nv - 1)
                if tt < 0.4:
                    th = (tt / 0.4) * math.pi / 2
                    o, dz = r * math.sin(th), -r * (1 - math.cos(th))
                else:
                    q = (tt - 0.4) / 0.6
                    o, dz = r + fold * q, -r - (z_top - r - z_hem) * q
                w = wob(u, fixed) if along == 'x' else wob(fixed, u)
                if along == 'x':
                    V[i, j] = (u, fixed + sign * o, z_top + w * (1 - tt) + dz)
                else:
                    V[i, j] = (fixed + sign * o, u, z_top + w * (1 - tt) + dz)
        if sign < 0:
            V = V[::-1]
        add(inst, grid_tris(V), m)
    skirt('x', y1, +1, x0, x1 + r * 0.85)          # north side
    skirt('x', y0, -1, x0, x1 + r * 0.85)          # wall side (seen in the cut-away)
    skirt('y', x1, +1, y0, y1 + r * 0.85)          # foot end
# ------------------------------------------------------------------------------------------- materials
GPAL = [(226, 92, 80), (80, 150, 220), (250, 204, 70), (110, 190, 120), (240, 150, 180), (246, 244, 240), (60, 72, 110),
        (150, 120, 200), (90, 190, 200), (250, 160, 90)]
def materials():
    mat('subfloor', tex=3, col=srgb(96, 92, 88), p=(0.06,))
    mat('floor', tex=1, col=srgb(222, 198, 164), col2=srgb(204, 178, 142), rough=0.4, f0=0.04, glossy=True, p=(0.19, 1.5))
    mat('floor_den', tex=1, col=srgb(224, 202, 170), col2=srgb(208, 184, 150), rough=0.4, f0=0.04, glossy=True, p=(0.17, 1.4))
    mat('wall', tex=3, col=srgb(244, 244, 243), p=(0.012,))
    mat('wall_den', tex=3, col=srgb(246, 246, 245), p=(0.010,))
    mat('ceiling', col=srgb(249, 249, 248))
    mat('poche', col=srgb(226, 226, 224), rough=0.9)
    mat('studio', col=srgb(236, 236, 234), emis=(0.80, 0.80, 0.80))
    mat('white_cab', col=srgb(244, 244, 242), rough=0.42)
    mat('white_in', col=srgb(238, 238, 236))
    wood_mats('oak', srgb(216, 188, 152), seed=3.0)
    mat('marble', tex=11, col=srgb(240, 240, 238), col2=srgb(196, 198, 202), rough=0.25, f0=0.04, glossy=True, p=(0.5,))
    mat('slat', col=srgb(234, 234, 232), rough=0.35, f0=0.04, glossy=True)
    mat('alu', col=srgb(206, 208, 212), rough=0.3, metal=1)
    mat('steel_g', col=srgb(190, 192, 196), rough=0.35, metal=1)
    mat('blackm', col=srgb(40, 42, 46), rough=0.4, f0=0.04, glossy=True)
    mat('screen_off', col=srgb(30, 32, 36), rough=0.15, f0=0.04, glossy=True)
    mat('backdrop', tex=9, emis=(1.35, 1.35, 1.35), p=(0.0, 1.0))
    mat('bulb', col=(0, 0, 0), emis=(9.0, 8.2, 6.6))
    mat('led_on', col=(0, 0, 0), emis=(2.4, 9.5, 10.5))
    mat('led_bias', col=(0, 0, 0), emis=(7.0, 4.6, 10.0))
    mat('led_off', col=srgb(236, 236, 232), rough=0.5)
    mat('fl_on', col=(0, 0, 0), emis=(12.0, 9.6, 6.2))
    mat('fl_off', col=srgb(240, 236, 226), rough=0.3)
    mat('seam', col=(0, 0, 0), emis=(1.4, 4.6, 6.8))
    mat('wire', col=srgb(70, 74, 70), rough=0.5)
    mat('shade', col=srgb(248, 246, 242), rough=0.8)
    mat('ceramic', col=srgb(244, 243, 240), rough=0.22, f0=0.04, glossy=True)
    mat('blue_fab', tex=6, col=srgb(132, 158, 186))           # the dusty-blue accent (headboard, beanbag)
    mat('fridge', col=srgb(150, 176, 200), rough=0.3, f0=0.04, glossy=True)
    mat('fridge_in', col=srgb(246, 248, 248), rough=0.3)
    mat('duvet', tex=7, col=srgb(248, 248, 246), col2=srgb(150, 172, 198), p=(1, 0.11))
    mat('sheet', col=srgb(246, 246, 244), rough=0.8)
    mat('pillow_w', tex=6, col=srgb(248, 248, 246))
    mat('pillow_b', tex=6, col=srgb(150, 172, 198))
    mat('throw', tex=5, col=srgb(236, 232, 224), p=(0, 0.012))
    mat('matt', col=srgb(246, 246, 244), rough=0.8)
    mat('cush_a', tex=6, col=srgb(236, 170, 176))
    mat('cush_b', tex=6, col=srgb(250, 212, 120))
    mat('cush_c', tex=6, col=srgb(150, 196, 150))
    mat('rug', tex=7, col=srgb(244, 242, 238), col2=srgb(160, 180, 202), p=(0, 0.16))
    mat('rug_den', tex=7, col=srgb(246, 244, 238), col2=srgb(236, 150, 120), p=(1, 0.09))
    mat('chair_seat', tex=6, col=srgb(230, 228, 222))
    for nm, c in (('toy_red', (226, 92, 80)), ('toy_blue', (80, 150, 220)), ('toy_yel', (250, 204, 70)), ('toy_grn', (110, 190, 120)),
                  ('toy_wht', (246, 244, 240))):
        mat(nm, col=srgb(*c), rough=0.35, f0=0.04, glossy=True)
    # the monitor's abstract landscape (emission only: no logos, no UI, no text)
    mat('scr_sky', col=(0, 0, 0), emis=(1.30, 1.75, 2.30))
    mat('scr_sun', col=(0, 0, 0), emis=(2.60, 2.30, 1.40))
    mat('scr_hill', col=(0, 0, 0), emis=(0.55, 1.45, 0.80))
    mat('scr_hill2', col=(0, 0, 0), emis=(0.30, 1.00, 0.85))
    mat('scr_lake', col=(0, 0, 0), emis=(0.45, 1.10, 1.80))
    mat('scr_pink', col=(0, 0, 0), emis=(2.30, 1.10, 1.60))
    mat('art_a', col=srgb(210, 214, 220)); mat('art_b', col=srgb(214, 222, 214))
    mat('post_a', col=srgb(200, 170, 190)); mat('post_b', col=srgb(170, 200, 220)); mat('post_c', col=srgb(220, 200, 150))
    if ph is not None and KIT:
        import textures
        for m, kind, pal, seed, tile in (('art_a', 'waves', [(150, 172, 198), (246, 246, 242), (200, 214, 226), (230, 200, 190)], 3, (1.0, 0.7)),
                                         ('art_b', 'geo', 'pastel', 5, (0.5, 0.6)),
                                         ('post_a', 'geo', 'kids', 11, (0.46, 0.62)),
                                         ('post_b', 'confetti', 'pastel', 12, (0.40, 0.56)),
                                         ('post_c', 'waves', 'fresh', 13, (0.46, 0.58))):
            ph.image(m, textures.make_print(kind, seed, pal), tile=tile, rough=0.6)
def kit_looks():
    if ph is None or not KIT:
        return
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=srgb(222, 200, 168), tint_amount=0.75, rough=0.9)
    ph.texture('floor_den', 'laminate_floor_02', rot=0, tint=srgb(226, 206, 174), tint_amount=0.75, rough=0.9)
    oak = srgb(216, 188, 152)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    for m in ('wall', 'wall_den'):
        ph.texture(m, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.18, normal=0.3)
    ph.texture('marble', 'marble_01', tile=0.8, tint=srgb(240, 240, 238), tint_amount=0.6, rough=0.6, detail=0.6)
    for m, tex, tile in (('blue_fab', 'rough_linen', 0.2), ('cush_a', 'rough_linen', 0.2), ('cush_b', 'rough_linen', 0.2),
                         ('cush_c', 'rough_linen', 0.2), ('pillow_w', 'cotton_jersey', 0.14), ('pillow_b', 'rough_linen', 0.2),
                         ('sheet', 'cotton_jersey', 0.14), ('chair_seat', 'rough_linen', 0.2), ('throw', 'knitted_fleece', 0.14)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for m in ('rug', 'rug_den', 'duvet'):
        ph.shade(m, sheen=0.3)
# ------------------------------------------------------------------------------------------- shell
def build_shell():
    r = 'room'
    # bedroom floor slab with the hatch hole (its front face at y = 0 is the section's cut face)
    x0, x1, y0, y1 = HAT
    for b in (box(0, 0, SLAB, W, y0, -0.012), box(0, y1, SLAB, W, D, -0.012), box(0, y0, SLAB, x0, y1, -0.012),
              box(x1, y0, SLAB, W, y1, -0.012)):
        add('slab', b, 'poche')
    for b in (box(0, 0, -0.012, W, y0, 0.0), box(0, y1, -0.012, W, D, 0.0), box(0, y0, -0.012, x0, y1, 0.0),
              box(x1, y0, -0.012, W, y1, 0.0)):
        add(r, b, 'floor')
    # hatch shaft lining
    for b in (box(x0, y0, SLAB, x1, y0 + 0.012, -0.014), box(x0, y1 - 0.012, SLAB, x1, y1, -0.014),
              box(x0, y0 + 0.012, SLAB, x0 + 0.012, y1 - 0.012, -0.014), box(x1 - 0.012, y0 + 0.012, SLAB, x1, y1 - 0.012, -0.014)):
        add('shaft', b, 'white_in')
    # walls (south wall is its own piece so the cut-away can hide it)
    add('wall_s', box(-0.3, -0.3, SLAB, W + 0.3, 0, H + 0.12), 'wall')
    add(r, box(-0.3, 0, SLAB, 0, D + 0.3, H + 0.12), 'wall')                                       # west
    wy0, wy1, wz0, wz1 = WIN
    add(r, box(W, 0, SLAB, W + 0.3, wy0, H + 0.12), 'wall')                                        # east, around the window
    add(r, box(W, wy1, SLAB, W + 0.3, D + 0.3, H + 0.12), 'wall')
    add(r, box(W, wy0, SLAB, W + 0.3, wy1, wz0 - 0.03), 'wall')
    add(r, box(W, wy0, wz1, W + 0.3, wy1, H + 0.12), 'wall')
    fx0, fx1 = W + 0.16, W + 0.21
    for b in (box(fx0, wy0, wz0, fx1, wy0 + 0.05, wz1), box(fx0, wy1 - 0.05, wz0, fx1, wy1, wz1),
              box(fx0, wy0 + 0.05, wz1 - 0.05, fx1, wy1 - 0.05, wz1), box(fx0, wy0 + 0.05, wz0, fx1, wy1 - 0.05, wz0 + 0.05),
              box(fx0, (wy0 + wy1) / 2 - 0.025, wz0 + 0.05, fx1, (wy0 + wy1) / 2 + 0.025, wz1 - 0.05)):
        add(r, b, 'white_cab')
    for b in (box(W, wy0, wz0, fx0, wy0 + 0.008, wz1), box(W, wy1 - 0.008, wz0, fx0, wy1, wz1),
              box(W, wy0 + 0.008, wz1 - 0.008, fx0, wy1 - 0.008, wz1)):
        add(r, b, 'white_in')
    add('sill', box(W - 0.06, wy0 - 0.04, wz0 - 0.05, W + 0.16, wy1 + 0.04, wz0 - 0.002), 'marble')     # stone sill
    # north wall with the bedroom door, and a short lit corridor behind it
    dx0, dx1, dzt = DOOR
    add(r, box(0, D, SLAB, dx0, D + 0.3, H + 0.12), 'wall')
    add(r, box(dx1, D, SLAB, W, D + 0.3, H + 0.12), 'wall')
    add(r, box(dx0, D, dzt, dx1, D + 0.3, H + 0.12), 'wall')
    for b in (box(dx0 - 0.06, D - 0.012, 0, dx0, D + 0.01, dzt + 0.06), box(dx1, D - 0.012, 0, dx1 + 0.06, D + 0.01, dzt + 0.06),
              box(dx0, D - 0.012, dzt, dx1, D + 0.01, dzt + 0.06)):
        add(r, b, 'white_cab')
    c = 'corr'
    add(c, box(1.6, D + 0.3, -0.012, 4.4, D + 1.6, 0.0), 'floor')
    add(c, box(1.6, D + 1.6, SLAB, 4.4, D + 1.9, 2.9), 'wall')
    add(c, box(1.3, D + 0.3, SLAB, 1.6, D + 1.6, 2.9), 'wall')
    add(c, box(4.4, D + 0.3, SLAB, 4.7, D + 1.9, 2.9), 'wall')
    add(c, box(1.3, D + 0.3, 2.62, 4.7, D + 1.9, 2.9), 'ceiling')
    add(c, box(2.4, D + 1.58, 0.9, 3.2, D + 1.6, 1.9), 'oak_y')
    add(c, box(2.45, D + 1.575, 0.95, 3.15, D + 1.58, 1.85), 'art_b')
    add('ceil', box(-0.3, 0.0, H, W + 0.3, D + 0.3, H + 0.12), 'ceiling')
    add('ceil_s', box(-0.3, -0.3, H, W + 0.3, 0.0, H + 0.12), 'ceiling')
    # skirting
    for b in (box(BOOK[0] - 0.01, BOOK[2] + 0.01, 0, W, BOOK[2] + 0.02, 0.0), box(W - 0.012, BOOK[2] + 0.02, 0, W, DESK[1] - 0.01, 0.07),
              box(W - 0.012, DESK[2] + 0.01, 0, W, D - 0.012, 0.07), box(dx1 + 0.06, D - 0.012, 0, W - 0.012, D, 0.07)):
        add(r, b, 'white_cab')
    # window view, studio box and the ground
    add('backdrop', box(W + 4.0, -10, -5, W + 4.05, 14, 9), 'backdrop')
    add('studio', box(-9, -9, -3.0, 12, 12, -2.95), 'studio')                                      # ground
    add('studio', box(-9, 12, -3.0, 12, 12.05, 9), 'studio')
    add('studio', box(-9, -9, -3.0, -8.95, 12, 9), 'studio')
    add('studio', box(-9, -9.05, -3.0, 12, -9, 9), 'studio')
    add('studio', box(-9, -9, 8.95, 12, 12, 9), 'studio')
def build_den_shell():
    """The ground round the den (pale cut face at y = 0), the den's white lining, its oak floor."""
    e = 'earth'
    zb = DZ0 - 0.30
    add(e, box(-0.3, 0, zb, 0, D + 0.3, SLAB), 'poche')                    # west of the den (under the west wall)
    add(e, box(DX1, 0, zb, W + 0.3, D + 0.3, SLAB), 'poche')               # east of the den
    add(e, box(0, DY1, zb, DX1, D + 0.3, SLAB), 'poche')                   # north of the den
    add(e, box(0, 0, zb, DX1, DY1, DZ0 - 0.012), 'poche')                  # under the den floor
    add(e, box(-0.3, -0.3, zb - 0.01, W + 0.3, D + 0.3, zb), 'poche')      # a neat bottom edge
    d = 'den'
    add(d, box(0, 0, DZ0 - 0.012, DX1, DY1, DZ0), 'floor_den')
    g = 0.002
    add(d, box(g, 0, DZ0, g + 0.012, DY1 - g, SLAB - g), 'wall_den')                       # west lining
    add(d, box(DX1 - g - 0.012, 0, DZ0, DX1 - g, DY1 - g, SLAB - g), 'wall_den')           # east lining
    add(d, box(g + 0.012, DY1 - g - 0.012, DZ0, DX1 - g - 0.012, DY1 - g, SLAB - g), 'wall_den')   # north lining
    x0, x1, y0, y1 = HAT
    for b in (box(g, 0, SLAB - g - 0.012, DX1 - g, y0, SLAB - g), box(g, y1, SLAB - g - 0.012, DX1 - g, DY1 - g, SLAB - g),
              box(g, y0, SLAB - g - 0.012, x0, y1, SLAB - g), box(x1, y0, SLAB - g - 0.012, DX1 - g, y1, SLAB - g)):
        add(d, b, 'ceiling')
    # skirting in the den
    add(d, box(g + 0.012, DY1 - g - 0.024, DZ0, DX1 - g - 0.012, DY1 - g - 0.012, DZ0 + 0.06), 'white_cab')
# ------------------------------------------------------------------------------------------- the bed and the hatch
def build_bed():
    b = 'bedbox'
    wood(b, BX0, BY0, 0.0, BX1, BY0 + RT, BH, 'oak')               # south rail
    wood(b, BX0, BY1 - RT, 0.0, BX1, BY1, BH, 'oak')               # north rail (faces the room)
    wood(b, BX1 - RT, BY0 + RT, 0.0, BX1, BY1 - RT, BH, 'oak')     # foot rail
    wood(b, BX0, BY0 + RT, 0.0, BX0 + RT, BY1 - RT, BH, 'oak')     # head rail
    for yy in (BY0 + RT, BY1 - RT - 0.025):                         # ledges the base rests on
        add(b, box(BX0 + RT, yy, BH - 0.05, BX1 - RT, yy + 0.025, BH - 0.025), 'white_in')
    # headboard: an upholstered dusty-blue panel on an oak back
    hb = 'headb'
    wood(hb, 0.0, BY0 - 0.02, 0.0, 0.045, BY1 + 0.02, 1.08, 'oak')
    add(hb, rbox((0.075, (BY0 + BY1) / 2, 0.78), (0.06, BY1 - BY0 - 0.04, 0.56), 0.025, 4), 'blue_fab')
    for yy in np.linspace(BY0 + 0.20, BY1 - 0.20, 4):
        add(hb, ellipsoid((0.106, yy, 0.78), (0.006, 0.010, 0.010), 6), 'blue_fab')
    # the lifting base (platform + mattress); bedding rides on it
    bs = 'base'
    add(bs, box(BX0 + RT + 0.004, BY0 + RT + 0.004, BH - 0.025, BX1 - RT - 0.004, BY1 - RT - 0.004, BH + 0.010), 'oak_x')
    for xx in (0.6, 1.05, 1.5):                                     # slats seen from below when it lifts
        add(bs, box(xx, BY0 + RT + 0.02, BH - 0.06, xx + 0.05, BY1 - RT - 0.02, BH - 0.025), 'oak_y')
    add('matt', rbox(((BX0 + BX1) / 2, (BY0 + BY1) / 2, BH + 0.010 + 0.11), (BX1 - BX0 - 0.02, BY1 - BY0 - 0.02, 0.22), 0.05, 4), 'matt')
    zt = BH + 0.010 + 0.22
    duvet('duv', 0.62, BX1 + 0.01, BY0 + 0.02, BY1 + 0.005, zt + 0.035, zt - 0.17, 0.035, 'duvet', 5)
    add('duv', box(0.12, BY0 + 0.03, zt - 0.002, 0.64, BY1 - 0.01, zt + 0.006), 'sheet')
    pillow('pil0', (0.30, 0.38, zt + 0.10), (0.55, 0.11, 0.36), 0.0, 'pillow_w', yaw=math.pi / 2 - 0.25)
    pillow('pil1', (0.30, 0.95, zt + 0.10), (0.55, 0.11, 0.36), 0.0, 'pillow_w', yaw=math.pi / 2 + 0.25)
    pillow('pil2', (0.46, 0.68, zt + 0.10), (0.42, 0.10, 0.30), 0.0, 'pillow_b', yaw=math.pi / 2 + 0.1)
    # folded throw across the foot
    add('throw', rbox((1.82, (BY0 + BY1) / 2 + 0.03, zt + 0.06), (0.36, BY1 - BY0 + 0.04, 0.035), 0.015, 3), 'throw')
    # two gas struts (cylinder + rod), built at rest pose along x; animated by the lift
    for i, yy in enumerate(STRUT_Y):
        a, b_ = STRUT_LO, STRUT_HI
        add(f'scyl{i}', tube([(a[0], yy, a[1]), (a[0] + 0.40, yy, a[1])], 0.016, 10), 'blackm')
        add(f'srod{i}', tube([(b_[0], yy, b_[1]), (b_[0] - 0.42, yy, b_[1])], 0.007, 8), 'steel_g')
    # the hatch: an oak lid, its frame and glowing seams
    x0, x1, y0, y1 = HAT
    add('hatch', box(x0 + 0.016, y0 + 0.016, -0.040, x1 - 0.016, y1 - 0.016, -0.002), 'oak_y')
    add('hatch', box((x0 + x1) / 2 - 0.06, y0 + 0.03, -0.002, (x0 + x1) / 2 + 0.06, y0 + 0.042, 0.004), 'alu')   # a flush ring pull
    for b in (box(x0, y0, -0.004, x1, y0 + 0.014, -0.0008), box(x0, y1 - 0.014, -0.004, x1, y1, -0.0008),
              box(x0, y0 + 0.014, -0.004, x0 + 0.014, y1 - 0.014, -0.0008), box(x1 - 0.014, y0 + 0.014, -0.004, x1, y1 - 0.014, -0.0008)):
        add('seam', b, 'seam')
    # the ladder (vertical oak rails, rungs to the west)
    for yy in LADY:
        add('ladder', box(LADX - 0.020, yy - 0.020, DZ0, LADX + 0.020, yy + 0.020, SLAB - 0.04), 'oak_z')
        add('ladder', box(LADX - 0.020, yy - 0.020, SLAB - 0.04, LADX + 0.012, yy + 0.020, -0.03), 'oak_z')
    for z in RUNGS:
        add('ladder', tube([(LADX - 0.035, LADY[0] + 0.02, z), (LADX - 0.035, LADY[1] - 0.02, z)], 0.017, 10), 'oak_y')
STRUT_Y = (BY0 + RT + 0.07, BY1 - RT - 0.07)
STRUT_LO = (0.55, 0.08)         # x, z of the lower anchor (on the box)
STRUT_HI = (1.25, BH - 0.03)    # x, z of the upper anchor (on the base, at rest)
# ------------------------------------------------------------------------------------------- the wardrobe wall
def build_wardrobe(rng):
    x0, x1, yf = WARD
    yb = D
    w = 'ward'
    add(w, box(x0, yf, 0.0, x1, yb, 0.07), 'white_cab')                                     # plinth
    add(w, box(x0, yf + 0.02, WZ - 0.02, x1, yb, WZ), 'white_cab')                           # top
    for xx in (x0, 0.69, 1.40, x1 - 0.018):
        add(w, box(xx, yf + 0.02, 0.07, xx + 0.018, yb, WZ - 0.02), 'white_cab')
    add(w, box(x0 + 0.018, yb - 0.012, 0.07, x1 - 0.018, yb, WZ - 0.02), 'white_in')         # back
    add(w, box(x0, yf + 0.02, WZ, x1, yb, H), 'white_cab')                                   # bulkhead to the ceiling
    # bay A (x 0.018..0.69): long hanging, a shelf above
    add(w, box(0.018, yf + 0.04, 2.02, 0.69, yb - 0.012, 2.04), 'white_cab')
    add(w, tube([(0.03, 3.52, 1.92), (0.68, 3.52, 1.92)], 0.012, 10), 'alu')
    # bay B (0.708..1.40): five shelves
    for z in (0.07 + 0.40 * k for k in range(1, 6)):
        add(w, box(0.708, yf + 0.04, z, 1.40, yb - 0.012, z + 0.02), 'white_cab')
    # bay C (1.418..2.082): two drawers below, short hanging above
    add(w, box(1.418, yf + 0.04, 0.78, x1 - 0.018, yb - 0.012, 0.80), 'white_cab')
    add(w, box(1.418, yf + 0.04, 2.02, x1 - 0.018, yb - 0.012, 2.04), 'white_cab')
    add(w, tube([(1.43, 3.52, 1.92), (x1 - 0.03, 3.52, 1.92)], 0.012, 10), 'alu')
    for i, (z0, z1) in enumerate(((0.08, 0.42), (0.44, 0.77))):
        nm = f'wdr{i}'
        add(nm, box(1.422, yf + 0.004, z0, x1 - 0.022, yf + 0.024, z1), 'oak_x')
        add(nm, box(1.65, yf - 0.006, z1 - 0.05, 1.85, yf + 0.004, z1 - 0.04), 'alu')
        add(nm, box(1.44, yf + 0.024, z0, x1 - 0.04, yf + 0.50, z0 + 0.012), 'white_in')
        for b in (box(1.44, yf + 0.024, z0 + 0.012, 1.452, yf + 0.50, z1 - 0.06), box(x1 - 0.052, yf + 0.024, z0 + 0.012, x1 - 0.04, yf + 0.50, z1 - 0.06),
                  box(1.452, yf + 0.488, z0 + 0.012, x1 - 0.052, yf + 0.50, z1 - 0.06)):
            add(nm, b, 'white_in')
    # doors (oak veneer, hinged on their outer edges; they swing into the room)
    for i, (a, b) in enumerate(((0.0, 0.70), (0.70, 1.40), (1.40, 2.10))):
        nm = f'wdoor{i}'
        add(nm, box(a + 0.003, yf - 0.022, 0.075, b - 0.003, yf - 0.002, WZ - 0.003), 'oak_z')
        hx = a + 0.05 if i == 2 else b - 0.05
        add(nm, box(hx - 0.006, yf - 0.030, 0.90, hx + 0.006, yf - 0.022, 1.40), 'alu')
def build_ward_contents(rng):
    yf = WARD[2]
    tees = [((240, 150, 180), 'motif'), ((80, 140, 214), None), ((246, 246, 244), 'dots'), ((110, 186, 130), None),
            ((250, 200, 80), 'dots'), ((52, 66, 104), None), ((226, 92, 80), None), ((176, 180, 186), None)]
    for i, (col, pr) in enumerate(tees):                            # bay A: eight long garments, facing the room
        kp.tee(f'tA{i}', 0.07 + i * 0.077, 3.52, 1.92, col, axis='x', print_=pr, seed=i, length=0.95 if i % 3 else 0.70, width=0.46)
    for i, (col, pr) in enumerate(tees[3:] + tees[:2]):             # bay C: short hanging
        kp.tee(f'tC{i}', 1.47 + i * 0.085, 3.52, 1.92, col, axis='x', print_=pr, seed=20 + i, length=0.58, width=0.42)
    cols = [(236, 110, 100), (80, 140, 214), (250, 200, 80), (110, 170, 120), (240, 150, 180), (246, 246, 244), (60, 72, 110),
            (180, 160, 214)]
    k = 0
    for row in range(5):                                           # bay B: two folded stacks per shelf
        z = 0.07 + 0.40 * (row + 1) + 0.02 if row < 4 else 0.09
        z = 0.09 + 0.40 * row if row else 0.09
        for c in range(2):
            n = 5 if row < 4 else 4
            kp.folded(f'fB{k}', 0.88 + c * 0.35, yf + 0.27, z, (0.30, 0.34, 0.055), [cols[(k + j) % len(cols)] for j in range(6)], n, rng,
                      axis='x', prints=[None, 'stripes', None, 'dots', None, 'check'])
            k += 1
    for i in range(2):                                             # drawers: rolled tees in a row
        z0 = (0.08, 0.44)[i] + 0.012
        for j in range(4):
            kp.folded(f'wdr{i}_f{j}', 1.52 + 0.14 * j, yf + 0.25, z0, (0.12, 0.36, 0.05), [cols[(i * 3 + j + q) % len(cols)] for q in range(3)],
                      3 if i else 2, rng, axis='y')
    for i, (w_, pr, pal) in enumerate(((0.30, 'geo', 'pastel'), (0.24, 'check', 'fresh'), (0.30, 'dots', 'kids'), (0.22, 'stripes', 'berry'))):
        kp.boxed(f'wtop{i}', (0.18 + 0.46 * i, yf + 0.28, 2.04), (w_, 0.34, 0.24 + 0.04 * (i % 2)), print_=pr, palette=pal, seed=40 + i)
# ------------------------------------------------------------------------------------------- desk, bookcase, room things
def build_desk(rng):
    x0, y0, y1, zt = DESK
    d = 'desk'
    add(d, box(x0, y0, zt - 0.03, W - 0.003, y1, zt), 'marble')
    for yy in (y0 + 0.01, y1 - 0.03):
        add(d, box(x0 + 0.02, yy, 0.0, W - 0.01, yy + 0.02, zt - 0.03), 'oak_z')
    add(d, box(x0 + 0.02, y0 + 0.03, zt - 0.20, x0 + 0.05, y1 - 0.03, zt - 0.03), 'oak_y')            # apron (drawer frame)
    dr = 'ddesk'
    ya, yb = y0 + 0.36, y0 + 0.92
    add(dr, box(x0 + 0.0, ya, zt - 0.17, x0 + 0.022, yb, zt - 0.045), 'oak_y')
    add(dr, box(x0 - 0.008, (ya + yb) / 2 - 0.08, zt - 0.08, x0, (ya + yb) / 2 + 0.08, zt - 0.068), 'alu')
    add(dr, box(x0 + 0.022, ya + 0.01, zt - 0.168, W - 0.06, yb - 0.01, zt - 0.156), 'white_in')
    for b in (box(x0 + 0.022, ya + 0.01, zt - 0.156, W - 0.06, ya + 0.022, zt - 0.08), box(x0 + 0.022, yb - 0.022, zt - 0.156, W - 0.06, yb - 0.01, zt - 0.08),
              box(W - 0.072, ya + 0.022, zt - 0.156, W - 0.06, yb - 0.022, zt - 0.08)):
        add(dr, b, 'white_in')
    for i in range(4):                                              # drawer: notebooks, pens, a snack
        nm = f'dd_p{i}'
        kp.boxed(nm, (x0 + 0.16 + 0.12 * (i % 2), ya + 0.12 + 0.12 * i, zt - 0.156), (0.10, 0.16, 0.025 + 0.01 * (i % 2)),
                 print_=('geo', 'dots', 'stripes', 'waves')[i], palette=('pastel', 'kids', 'fresh', 'berry')[i], seed=50 + i, yaw=0)
    for j in range(5):
        add('dd_pens', tube([(x0 + 0.27, ya + 0.38 + 0.025 * j, zt - 0.148), (x0 + 0.43, ya + 0.38 + 0.025 * j, zt - 0.148)], 0.0045, 6),
            ('toy_red', 'toy_blue', 'toy_yel', 'toy_grn', 'toy_wht')[j])
    # desk lamp (oak and white)
    lx, ly = 3.22, y1 - 0.18
    add('lamp', lathe([(0, zt), (0.07, zt), (0.07, zt + 0.015), (0.0, zt + 0.02)], 20, (lx, ly)), 'white_cab')
    add('lamp', tube([(lx, ly, zt + 0.015), (lx - 0.02, ly - 0.02, zt + 0.36)], 0.008, 8), 'oak_z')
    add('lamp', tube([(lx - 0.02, ly - 0.02, zt + 0.36), (lx - 0.16, ly - 0.08, zt + 0.42)], 0.007, 8), 'oak_z')
    add('lamp', xform(lathe([(0.0, 0.0), (0.035, 0.0), (0.065, -0.09), (0.0, -0.09)], 20, (0, 0)), T(lx - 0.17, ly - 0.085, zt + 0.43)), 'white_cab')
    # books standing on the desk, a mug
    kp.books('dbooks', W - 0.22, y0 + 0.08, zt, 7, rng, along='y', depth=0.18, h=(0.18, 0.24))
    add('mug', lathe([(0, zt), (0.04, zt), (0.042, zt + 0.095), (0.036, zt + 0.095), (0.034, zt + 0.01), (0, zt + 0.01)], 20, (3.05, y0 + 0.70)), 'pillow_b')
    # chair (oak legs, upholstered seat)
    cx, cy = 2.42, 2.08
    c = 'chair'
    add(c, rbox((cx, cy, 0.46), (0.44, 0.44, 0.06), 0.03, 4), 'chair_seat')
    for dx in (-0.18, 0.18):
        for dy in (-0.18, 0.18):
            add(c, tube([(cx + dx, cy + dy, 0.0), (cx + dx * 0.95, cy + dy * 0.95, 0.43)], 0.016, 8), 'oak_z')
    add(c, rbox((cx - 0.22, cy, 0.78), (0.04, 0.42, 0.26), 0.02, 3), 'oak_y')
    for dy in (-0.17, 0.17):
        add(c, tube([(cx - 0.21, cy + dy, 0.46), (cx - 0.22, cy + dy, 0.70)], 0.013, 8), 'oak_z')
def build_bookcase(rng):
    x0, y0, y1, zt = BOOK
    b = 'bookc'
    wood(b, x0, y0, 0.0, W - 0.01, y0 + 0.022, zt, 'oak')
    wood(b, x0, y1 - 0.022, 0.0, W - 0.01, y1, zt, 'oak')
    wood(b, x0, y0, zt - 0.022, W - 0.01, y1, zt, 'oak')
    wood(b, x0, y0, 0.0, W - 0.01, y1, 0.06, 'oak')
    add(b, box(W - 0.02, y0 + 0.022, 0.06, W - 0.008, y1 - 0.022, zt - 0.022), 'white_in')
    SH = [0.06, 0.48, 0.88, 1.28, 1.70]
    for z in SH[1:]:
        wood(b, x0, y0 + 0.022, z - 0.02, W - 0.02, y1 - 0.022, z, 'oak')
    pal = [(226, 92, 80), (80, 150, 220), (250, 204, 70), (110, 190, 120), (240, 150, 180), (246, 244, 240), (60, 72, 110), (150, 120, 200)]
    for j, z in enumerate(SH):
        nm = f'bk{j}'
        if j in (0, 2):
            kp.books(nm, x0 + 0.04, y0 + 0.04, z, 14, rng, along='y', depth=0.24, h=(0.24, 0.32))
            kp.boxed(nm, (x0 + 0.20, y1 - 0.20, z), (0.30, 0.28, 0.26), print_=('geo', 'check')[j // 2], palette=('pastel', 'fresh')[j // 2], seed=60 + j)
        elif j in (1, 3):
            e = kp.books(nm, x0 + 0.04, y0 + 0.04, z, 13, rng, along='y', depth=0.22, h=(0.22, 0.32))
            for q in range(3):
                kp.boxed(nm, (x0 + 0.20, e + 0.12 + 0.05, z + 0.08 * q), (0.26, 0.30 - 0.03 * q, 0.08), print_=('dots', 'stripes', 'waves')[q],
                         palette=('kids', 'berry', 'pastel')[q], seed=64 + 3 * j + q)
        else:
            kp.books(nm, x0 + 0.04, y0 + 0.30, z, 22, rng, along='y', depth=0.20, h=(0.20, 0.28))
            kp.jar(nm, (x0 + 0.20, y0 + 0.14, z), 0.05, 0.16, 'candy')
def build_room_things(rng):
    # rug (dusty-blue stripes) in the middle of the room
    add('rug', rbox((1.72, 2.25, 0.006), (2.0, 1.45, 0.012), 0.005, 3), 'rug')
    # pendant
    px, py = 1.70, 2.15
    add('pendant', tube([(px, py, H), (px, py, 2.30)], 0.004, 6), 'wire')
    add('pendant', lathe([(0.0, 2.30), (0.05, 2.30), (0.20, 2.13), (0.22, 2.10), (0.0, 2.10)], 28, (px, py)), 'shade')
    add('pendant_on', ellipsoid((px, py, 2.16), (0.06, 0.06, 0.05), 10), 'bulb')
    # abstract art above the bed (south wall)
    add('art', box(0.55, 0.0, 1.30, 1.75, 0.03, 2.10), 'oak_y')
    add('art', box(0.58, 0.03, 1.33, 1.72, 0.034, 2.07), 'art_a')
    # bedroom door leaf (hinged at the west jamb, swings into the room)
    dx0, dx1, dzt = DOOR
    add('bdoor', box(dx0 + 0.004, D - 0.05, 0.004, dx1 - 0.004, D - 0.012, dzt - 0.004), 'white_cab')
    add('bdoor', box(dx1 - 0.11, D - 0.07, 1.00, dx1 - 0.05, D - 0.05, 1.02), 'alu')
    # nightstand by the bed head (north side), a lamp
    n = 'night'
    wood(n, 0.04, 1.36, 0.0, 0.46, 1.74, 0.02, 'oak')
    wood(n, 0.04, 1.36, 0.46, 0.46, 1.74, 0.50, 'oak')
    for b in (box(0.04, 1.36, 0.02, 0.06, 1.74, 0.46), box(0.44, 1.36, 0.02, 0.46, 1.74, 0.46)):
        add(n, b, 'white_cab')
    add(n, box(0.06, 1.37, 0.24, 0.44, 1.73, 0.26), 'white_cab')
    kp.books('nbooks', 0.08, 1.40, 0.26, 6, rng, along='y', depth=0.17, h=(0.16, 0.19), lean_last=False)
    add('nlamp', lathe([(0, 0.50), (0.06, 0.50), (0.05, 0.53), (0.02, 0.56), (0.015, 0.74), (0.0, 0.74)], 18, (0.25, 1.55)), 'ceramic')
    add('nlamp', lathe([(0.0, 0.88), (0.06, 0.88), (0.12, 0.72), (0.0, 0.72)], 22, (0.25, 1.55)), 'shade')
def build_blinds():
    ya, yb = WIN[0] + 0.012, WIN[1] - 0.012
    xb = W + 0.045
    add('bl_head', rbox((xb, (ya + yb) / 2, WIN[3] - 0.03), (0.05, yb - ya, 0.045), 0.006, 3), 'slat')
    for i in range(NSL):
        z = SL_TOP - i * SL_P
        add(f'bl_s{i}', box(xb - 0.022, ya + 0.004, z - 0.0015, xb + 0.022, yb - 0.004, z + 0.0015), 'slat')
    add('bl_bot', rbox((xb, (ya + yb) / 2, SL_BOT - 0.03), (0.050, yb - ya - 0.006, 0.014), 0.005, 3), 'slat')
# ------------------------------------------------------------------------------------------- the den
DDESK = (0.36, 1.46, 1.54, DY1 - 0.02, DZ0 + 0.44)    # x0, x1, y0, y1, top
BEAN = (0.92, 0.88)
FRIDGE = (1.86, 2.36, 1.44, 1.96, DZ0 + 0.64)         # x0, x1, y0, y1, top
SHELF = (0.014, 0.33, 0.12, 1.42)                     # x0, x1, y0, y1 (west wall)
SHZ = [DZ0 + 0.06, DZ0 + 0.46, DZ0 + 0.86, DZ0 + 1.26, DZ0 + 1.66]
GAMES = []
def build_den(rng):
    # LED cove strips round the top of the den walls (off and on versions)
    zc = SLAB - 0.10
    for nm, b_off, b_on in (('n', box(0.06, DY1 - 0.030, zc - 0.012, DX1 - 0.06, DY1 - 0.014, zc + 0.012),
                             box(0.06, DY1 - 0.0304, zc - 0.010, DX1 - 0.06, DY1 - 0.030, zc + 0.010)),
                            ('w', box(0.014, 0.0, zc - 0.012, 0.030, DY1 - 0.04, zc + 0.012),
                             box(0.030, 0.0, zc - 0.010, 0.0304, DY1 - 0.04, zc + 0.010)),
                            ('e', box(DX1 - 0.030, 0.0, zc - 0.012, DX1 - 0.014, DY1 - 0.04, zc + 0.012),
                             box(DX1 - 0.0304, 0.0, zc - 0.010, DX1 - 0.030, DY1 - 0.04, zc + 0.010))):
        add('led_off', b_off, 'led_off')
        add('led_on', b_on, 'led_on')
    # rug and beanbag
    add('rug_den', rbox((1.00, 0.98, DZ0 + 0.006), (1.30, 1.10, 0.012), 0.005, 3), 'rug_den')
    bx, by = BEAN
    prof = [(0.0, 0.012), (0.27, 0.02), (0.35, 0.09), (0.36, 0.18), (0.32, 0.26), (0.20, 0.31), (0.09, 0.30), (0.0, 0.28)]
    pr = np.array(prof)
    V = np.zeros((40, 24, 3))
    for i, th in enumerate(np.linspace(0, 2 * math.pi, 40)):
        for j, z in enumerate(np.linspace(0.012, 0.31, 24)):
            r = float(np.interp(z, pr[:, 1][:6], pr[:, 0][:6])) if z < 0.305 else 0.12
            r *= 1 + 0.035 * math.sin(7 * th + z * 9) * math.sin(math.pi * min(1, z / 0.31)) + 0.02 * math.sin(3 * th + 1)
            V[i, j] = (bx + r * math.cos(th), by + r * math.sin(th), DZ0 + z)
    add('bean', grid_tris(V, closed_u=True), 'blue_fab')
    add('bean', ellipsoid((bx, by, DZ0 + 0.29), (0.22, 0.22, 0.04), 14), 'blue_fab')
    add('bean', ellipsoid((bx, by - 0.22, DZ0 + 0.40), (0.30, 0.15, 0.24), 18), 'blue_fab')    # the raised back (south): he leans on it
    # floor cushions
    pillow('cushA', (0.55, 0.30, DZ0 + 0.09), (0.44, 0.13, 0.40), math.pi / 2, 'cush_a', yaw=0.3)
    pillow('cushB', (1.30, 0.26, DZ0 + 0.08), (0.40, 0.12, 0.38), math.pi / 2 - 0.12, 'cush_b', yaw=-0.5)
    # low desk on the north wall, a drawer of snacks
    x0, x1, y0, y1, zt = DDESK
    dk = 'ddk'
    wood(dk, x0, y0, zt - 0.03, x1, y1, zt, 'oak')
    for xx in (x0, x1 - 0.022):
        add(dk, box(xx, y0 + 0.01, DZ0, xx + 0.022, y1, zt - 0.03), 'white_cab')
    dr = 'ddr'
    xa, xb_ = x1 - 0.60, x1 - 0.06
    add(dr, box(xa, y0 - 0.002, zt - 0.15, xb_, y0 + 0.018, zt - 0.034), 'oak_x')
    add(dr, box((xa + xb_) / 2 - 0.08, y0 - 0.010, zt - 0.075, (xa + xb_) / 2 + 0.08, y0 - 0.002, zt - 0.063), 'alu')
    add(dr, box(xa + 0.01, y0 + 0.018, zt - 0.148, xb_ - 0.01, y1 - 0.04, zt - 0.136), 'white_in')
    for b in (box(xa + 0.01, y0 + 0.018, zt - 0.136, xa + 0.022, y1 - 0.04, zt - 0.06), box(xb_ - 0.022, y0 + 0.018, zt - 0.136, xb_ - 0.01, y1 - 0.04, zt - 0.06),
              box(xa + 0.022, y1 - 0.052, zt - 0.136, xb_ - 0.022, y1 - 0.04, zt - 0.06)):
        add(dr, b, 'white_in')
    pal = ['snack', 'berry', 'fresh', 'kids']
    for i in range(6):
        nm = f'ddr_p{i}'
        M = T(xa + 0.08 + 0.075 * i, y0 + 0.16 + 0.10 * (i % 2), zt - 0.136) @ R('z', math.radians(rng.uniform(-8, 8))) @ R('x', math.radians(-74))
        placed(kp.packet, nm, M, (0.13, 0.045, 0.17), print_=('confetti', 'waves', 'dots')[i % 3], palette=pal[i % 4], seed=60 + i)
    # monitor: the screen faces south (the room)
    mc, mw, mz0, mz1 = (x0 + x1) / 2 + 0.02, 0.66, zt + 0.10, zt + 0.48
    mn = 'mon'
    yb = DY1 - 0.12
    add(mn, box(mc - mw / 2, yb - 0.025, mz0, mc + mw / 2, yb, mz1), 'blackm')
    add(mn, box(mc - mw / 2 + 0.012, yb - 0.027, mz0 + 0.012, mc + mw / 2 - 0.012, yb - 0.025, mz1 - 0.012), 'screen_off')
    add(mn, box(mc - 0.03, yb, zt, mc + 0.03, yb + 0.04, mz0 + 0.12), 'blackm')
    add(mn, rbox((mc, yb + 0.01, zt + 0.006), (0.22, 0.16, 0.012), 0.004, 3), 'blackm')
    sc = 'mon_scr'
    xa_, xb2, za_, zb_ = mc - mw / 2 + 0.014, mc + mw / 2 - 0.014, mz0 + 0.014, mz1 - 0.014
    ys = yb - 0.0275
    def quad(pts, m, dy):
        P = np.array([[x, ys - dy, z] for x, z in pts], float)
        tris, N = [], []
        for i in range(1, len(P) - 1):
            tris.append([P[0], P[i + 1], P[i]]); N.append([[0, -1, 0]] * 3)
        add(sc, (np.array(tris), np.array(N, float)), m)
    quad([(xa_, za_), (xb2, za_), (xb2, zb_), (xa_, zb_)], 'scr_sky', 0.0)
    quad([(xa_, za_), (xb2, za_), (xb2, za_ + 0.07), (xa_, za_ + 0.07)], 'scr_lake', 0.0012)
    hill = [(xa_, za_ + 0.06), (xa_ + 0.12, za_ + 0.18), (xa_ + 0.27, za_ + 0.10), (xa_ + 0.43, za_ + 0.22), (xb2, za_ + 0.08)]
    for i in range(len(hill) - 1):
        quad([(hill[i][0], za_ + 0.05), (hill[i + 1][0], za_ + 0.05), hill[i + 1], hill[i]], 'scr_hill' if i % 2 == 0 else 'scr_hill2', 0.0016)
    sx_, sz_ = xa_ + 0.47, za_ + 0.27
    quad([(sx_ + 0.045 * math.cos(a), sz_ + 0.045 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 18, endpoint=False)], 'scr_sun', 0.0018)
    quad([(xa_ + 0.10, za_ + 0.28), (xa_ + 0.24, za_ + 0.28), (xa_ + 0.24, za_ + 0.30), (xa_ + 0.10, za_ + 0.30)], 'scr_pink', 0.0018)
    # bias light behind the monitor (a soft violet glow on the wall)
    add('led_bias', box(mc - mw / 2 + 0.04, yb + 0.002, mz1 - 0.03, mc + mw / 2 - 0.04, yb + 0.006, mz1 - 0.02), 'led_bias')
    # a controller and a cup on the desk
    add('desk_things', rbox((x1 - 0.12, y0 + 0.14, zt + 0.018), (0.15, 0.09, 0.035), 0.016, 4), 'toy_wht')
    add('desk_things', lathe([(0, zt), (0.036, zt), (0.04, zt + 0.10), (0.034, zt + 0.10), (0.032, zt + 0.01), (0, zt + 0.01)], 18, (x0 + 0.14, y0 + 0.16)), 'toy_red')
    for sg in (-1, 1):                                   # two small speakers beside the monitor
        add(f'spk{(sg + 1) // 2}', rbox((mc + sg * 0.44, yb - 0.02, zt + 0.085), (0.09, 0.09, 0.17), 0.02, 4), 'toy_wht')
        add(f'spk{(sg + 1) // 2}', lathe(rprof(0.028, 0, 0.004, 0.002, 2), 18, (0, 0)) if False else ellipsoid((mc + sg * 0.44, yb - 0.066, zt + 0.10), (0.03, 0.004, 0.03), 10), 'pillow_b')
    add('console', rbox((1.06, y0 + 0.10, zt + 0.025), (0.20, 0.13, 0.05), 0.012, 4), 'toy_wht')
    add('console', box(0.98, y0 + 0.0335, zt + 0.018, 1.14, y0 + 0.0345, zt + 0.022), 'led_bias')
    # posters on the north wall
    for nm, (pa, pb, pz0, pz1, m) in (('post_a', (0.30, 0.78, DZ0 + 1.10, DZ0 + 1.74, 'post_a')), ('post_b', (1.26, 1.68, DZ0 + 1.16, DZ0 + 1.74, 'post_b'))):
        add(nm, box(pa, DY1 - 0.026, pz0, pb, DY1 - 0.014, pz1), 'white_cab')
        add(nm, box(pa + 0.015, DY1 - 0.028, pz0 + 0.015, pb - 0.015, DY1 - 0.026, pz1 - 0.015), m)
    add('post_c', box(DX1 - 0.026, 1.30, DZ0 + 1.00, DX1 - 0.014, 1.80, DZ0 + 1.62), 'white_cab')        # a poster on the east wall, behind the ladder
    add('post_c', box(DX1 - 0.028, 1.315, DZ0 + 1.015, DX1 - 0.026, 1.785, DZ0 + 1.605), 'post_c')
    wood('wshelf', 1.76, DY1 - 0.20, DZ0 + 1.28, 2.30, DY1 - 0.014, DZ0 + 1.30, 'oak')
    for i, (w_, h_, pr, pal) in enumerate(((0.12, 0.16, 'geo', 'kids'), (0.10, 0.12, 'dots', 'berry'))):
        kp.boxed(f'wsh{i}', (1.86 + 0.14 * i, DY1 - 0.11, DZ0 + 1.30), (w_, 0.12, h_), print_=pr, palette=pal, seed=90 + i)
    add('wsh2', lathe([(0, DZ0 + 1.30), (0.035, DZ0 + 1.30), (0.04, DZ0 + 1.40), (0, DZ0 + 1.40)], 18, (2.20, DY1 - 0.10)), 'ceramic')
    add('wsh2', ellipsoid((2.20, DY1 - 0.10, DZ0 + 1.47), (0.06, 0.06, 0.08), 12), 'cush_c')
    # headphones on a hook (east lining)
    hx_, hy, hz = DX1 - 0.014, 1.12, DZ0 + 1.30
    hp = 'phones'
    add(hp, tube([(hx_, hy, hz + 0.04), (hx_ - 0.05, hy, hz + 0.04)], 0.006, 8), 'oak_x')
    arc = [(hx_ - 0.06, hy + 0.09 * math.cos(a), hz + 0.02 + 0.10 * math.sin(a)) for a in np.linspace(0.15, math.pi - 0.15, 12)]
    add(hp, tube(arc, 0.012, 10), 'toy_wht')
    for sg in (-1, 1):
        add(hp, xform(lathe(rprof(0.045, -0.018, 0.018, 0.012, 3), 20, (0, 0)), T(hx_ - 0.06, hy + sg * 0.09, hz - 0.03) @ R('x', math.pi / 2)), 'pillow_b')
    # open shelves on the west wall, packed with games
    x0, x1, y0, y1 = SHELF
    su = 'shelf'
    wood(su, x0, y0, DZ0, x1, y0 + 0.022, DZ0 + 1.90, 'oak')
    wood(su, x0, y1 - 0.022, DZ0, x1, y1, DZ0 + 1.90, 'oak')
    for z in SHZ + [DZ0 + 1.88]:
        wood(su, x0, y0 + 0.022, z - 0.022 if z > DZ0 + 0.1 else DZ0, x1, y1 - 0.022, z, 'oak')
    for j, z in enumerate(SHZ):
        nm = f'games{j}'
        GAMES.append(nm)
        pos = y0 + 0.03
        if j % 2 == 0:                                   # rows of slim game cases, spines out (facing +x)
            nrow = 44 if j != 0 else 30
            for i in range(nrow):
                c = GPAL[int(rng.integers(len(GPAL)))]
                mm = kp.print_mat(f'gc_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 250, 248)], i % 3, tile=(0.2, 0.19), rough=0.35)
                th = 0.016
                add(nm, box(x0 + 0.06, pos, z, x1 - 0.02, pos + th, z + 0.178), mm)
                pos += th + 0.0015
            if j == 0:
                kp.boxed(nm, (x0 + 0.16, y1 - 0.22, z), (0.26, 0.34, 0.30), print_='check', palette='kids', seed=71)
        else:                                            # board-game boxes stacked flat, then cases, and a jar of sweets
            hs = ((0.30, 0.07), (0.27, 0.06), (0.30, 0.08), (0.26, 0.06))
            for i, (w_, h_) in enumerate(hs):
                kp.boxed(nm, (x0 + 0.16, y0 + 0.20, z + sum(hh for _, hh in hs[:i])), (0.28, w_, h_),
                         print_=('geo', 'dots', 'check', 'waves')[i], palette=('kids', 'berry', 'fresh', 'pastel')[(i + j) % 4], seed=70 + 4 * j + i, yaw=90)
            pos = y0 + 0.38
            for i in range(26 if j == 1 else 30):
                c = GPAL[int(rng.integers(len(GPAL)))]
                mm = kp.print_mat(f'gc_{c[0]}_{c[1]}_{c[2]}', 'spine', [c, (250, 250, 248)], i % 3, tile=(0.2, 0.19), rough=0.35)
                add(nm, box(x0 + 0.06, pos, z, x1 - 0.02, pos + 0.016, z + 0.178), mm)
                pos += 0.0175
            if j == 1:
                kp.jar(nm, (x0 + 0.17, y1 - 0.08, z), 0.045, 0.16, 'candy')
    # mini fridge (dusty blue; door hinged on its east edge, opening toward the camera)
    f0, f1, g0, g1, fz = FRIDGE
    fr = 'fridge'
    for b in (box(f0, g0 + 0.006, DZ0, f1, g1, DZ0 + 0.04), box(f0, g0 + 0.006, fz - 0.04, f1, g1, fz), box(f0, g0 + 0.006, DZ0 + 0.04, f0 + 0.03, g1, fz - 0.04),
              box(f1 - 0.03, g0 + 0.006, DZ0 + 0.04, f1, g1, fz - 0.04), box(f0 + 0.03, g1 - 0.03, DZ0 + 0.04, f1 - 0.03, g1, fz - 0.04)):
        add(fr, b, 'fridge')
    add('fridge_in', box(f0 + 0.03, g1 - 0.032, DZ0 + 0.04, f1 - 0.03, g1 - 0.03, fz - 0.04), 'fridge_in')
    add('fridge_in', box(f0 + 0.03, g0 + 0.03, DZ0 + 0.04, f1 - 0.03, g1 - 0.03, DZ0 + 0.05), 'fridge_in')
    add('fridge_in', box(f0 + 0.03, g0 + 0.03, DZ0 + 0.32, f1 - 0.03, g1 - 0.03, DZ0 + 0.33), 'fridge_in')
    for row, zz in enumerate((DZ0 + 0.05, DZ0 + 0.33)):
        for i in range(5):
            for j in range(3):
                kp.can(f'cans{row}', (f0 + 0.075 + 0.085 * i, g0 + 0.09 + 0.11 * j, zz), 0.032, 0.115,
                       print_=('waves', 'dots', 'stripes', 'geo')[(i + j + row) % 4], palette=('berry', 'fresh', 'snack', 'kids')[(i + 2 * j + row) % 4],
                       seed=80 + 8 * row + 2 * i + j)
    fd = 'fdr'
    add(fd, box(f0 + 0.005, g0 - 0.025, DZ0 + 0.01, f1 - 0.005, g0 + 0.004, fz - 0.01), 'fridge')
    add(fd, box(f0 + 0.03, g0 - 0.035, fz - 0.24, f0 + 0.05, g0 - 0.025, fz - 0.06), 'alu')
    # fairy lights along the north wall, above the posters
    xs = np.arange(0.12, DX1 - 0.10, 0.09)
    pts = [(x, DY1 - 0.04, SLAB - 0.20 - 0.045 * abs(math.sin((x - 0.12) / 0.55 * math.pi))) for x in xs]
    add('fl_wire', tube(pts, 0.0025, 5, caps=False), 'wire')
    for (x_, y_, z_) in pts:
        add('fl_off', ellipsoid((x_, y_ - 0.008, z_ - 0.012), (0.011, 0.011, 0.014), 6), 'fl_off')
        add('fl_on', ellipsoid((x_, y_ - 0.008, z_ - 0.012), (0.012, 0.012, 0.015), 6), 'fl_on')
    # a snack bowl on a little stool by the beanbag
    sx, sy = 0.50, 1.32
    wood('stool', sx - 0.15, sy - 0.15, DZ0 + 0.28, sx + 0.15, sy + 0.15, DZ0 + 0.31, 'oak')
    for dx in (-0.11, 0.11):
        for dy in (-0.11, 0.11):
            add('stool', tube([(sx + dx, sy + dy, DZ0), (sx + dx * 0.9, sy + dy * 0.9, DZ0 + 0.28)], 0.013, 8), 'oak_z')
    z0 = DZ0 + 0.31
    add('bowl', lathe([(0, z0), (0.05, z0), (0.085, z0 + 0.04), (0.09, z0 + 0.07), (0.086, z0 + 0.07), (0.08, z0 + 0.042), (0.0, z0 + 0.015)], 24, (sx, sy)), 'ceramic')
    for i in range(7):
        a = i * 0.9
        add('bowl', ellipsoid((sx + 0.04 * math.cos(a), sy + 0.04 * math.sin(a), z0 + 0.055 + 0.008 * (i % 2)), (0.022, 0.022, 0.018), 6),
            ('toy_red', 'toy_yel', 'toy_grn')[i % 3])
# ------------------------------------------------------------------------------------------- people
fg.PROPS['ub_teen'] = fg._scaled('adult', 0.90, 0.84, head=0.99)          # about 1.51 m: a 13-year-old
class Teen(fg.Person):
    """The kit's person, at teen size (the kit's 'boy' is a seven-year-old). Same look keys and API."""
    def __init__(self, inst, look=None):
        self.look = dict(fg.LOOKS['boy'], **(look or {}))
        self.mats = {r: f'{inst}_{r}' for r in fg.ROLES}
        for r in fg.ROLES:
            if self.mats[r] not in rk.MATIDX:
                rough = dict(skin=0.5, hair=0.42, sole=0.6, shoes=0.45).get(r, 0.85)
                rk.mat(self.mats[r], col=rk.srgb(*self.look[r]), rough=rough, f0=0.04 if r in ('skin', 'hair', 'shoes') else 0.0)
        self._kit(inst)
        fg.Figure.__init__(self, inst, 'ub_teen', mat=self.mats['skin'])
BOY = MUM = None
BOY_LOOK = dict(top=(74, 132, 196), bottom=(56, 64, 86), shoes=(246, 246, 244), hair=(70, 48, 34), hair_style='short',
                sleeves='long', print=None)
MUM_LOOK = dict(top=(206, 150, 170), bottom=(150, 172, 204), shoes=(240, 238, 234), hair=(58, 40, 30), hair_style='bun',
                sleeves='long')
BOY_START = (2.15, 1.55, 207.0)       # at the hatch, looking down at it
def build():
    global BOY, MUM
    materials()
    rng = np.random.default_rng(11)
    build_shell()
    build_den_shell()
    build_bed()
    build_wardrobe(rng)
    build_ward_contents(rng)
    build_desk(rng)
    build_bookcase(rng)
    build_room_things(rng)
    build_blinds()
    build_den(rng)
    add('_t', (np.array([[[0, 0, -5.0], [0.001, 0, -5.0], [0, 0.001, -5.0]]]), np.array([[[0, 0, 1.0]] * 3])), 'wall')
    BOY = Teen('boy', look=BOY_LOOK).build('stand', at=BOY_START)
    MUM = fg.Person('mum', 'woman', look=MUM_LOOK).build('stand', at=(2.85, 4.4, 180.0))
    Mh = BOY.bind['farm_r']
    hz = -BOY.p['fore'] - 0.03
    add('ctrl', xform(rbox((-0.045, 0.02, hz), (0.15, 0.05, 0.035), 0.016, 4), Mh), 'toy_wht')
    for dx, m in ((-0.085, 'toy_red'), (-0.005, 'toy_blue')):
        add('ctrl', xform(ellipsoid((dx, 0.046, hz), (0.008, 0.006, 0.008), 6), Mh), m)
    if ph is not None and KIT:
        kit_looks()
        ph.model('plant', 'potted_plant_04', at=(0.25, 2.05, 0.0), height=1.05, yaw=30)          # the one alpha-leaf plant
        ph.model('vase', 'ceramic_vase_01', at=(W - 0.03, 2.38, WIN[2] - 0.002), height=0.22, yaw=10)
        ph.model('bk_bask', 'wicker_basket_01', at=(BOOK[0] + 0.21, BOOK[2] - 0.22, 0.06), height=0.22, yaw=90)
        ph.model('duck', 'rubber_duck_toy', at=(SHELF[1] - 0.12, SHELF[3] - 0.30, SHZ[3] + 0.0), height=0.10, yaw=100)
        ph.model('apple', 'food_apple_01', at=(DESK[0] + 0.20, DESK[1] + 1.05, DESK[3]), height=0.08, yaw=0)
        ph.credits(HERE)
    else:
        add('plant', lathe([(0, 0), (0.16, 0), (0.18, 0.30), (0, 0.30)], 20, (0.25, 2.05)), 'ceramic')
        add('plant', ellipsoid((0.25, 2.05, 0.72), (0.28, 0.28, 0.42), 14), 'cush_c')
        add('vase', lathe([(0, WIN[2]), (0.06, WIN[2]), (0.07, WIN[2] + 0.12), (0.03, WIN[2] + 0.22), (0, WIN[2] + 0.22)], 18, (W - 0.03, 2.38)), 'ceramic')
        add('bk_bask', rbox((BOOK[0] + 0.21, BOOK[2] - 0.22, 0.17), (0.30, 0.30, 0.22), 0.02, 3), 'cush_b')
        add('duck', ellipsoid((SHELF[1] - 0.12, SHELF[3] - 0.30, SHZ[3] + 0.05), (0.05, 0.06, 0.05), 10), 'toy_yel')
        add('apple', ellipsoid((DESK[0] + 0.20, DESK[1] + 1.05, DESK[3] + 0.04), (0.04, 0.04, 0.04), 10), 'toy_red')
# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=84.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)
def look(x, y, z, tx, ty, tz, vf=84.0):
    dx, dy, dz = tx - x, ty - y, tz - z
    return P(x, y, z, math.degrees(math.atan2(dx, dy)), math.degrees(math.atan2(dz, math.hypot(dx, dy))), vf)
ZD = DZ0                       # den floor, for den camera targets
# (t0, t1, (start, end)); the gap between two stations is a fast swing (or a hard cut when it is zero)
ST = [
    (0.00, 1.30, (look(0.75, 2.95, 1.85, 1.70, 0.85, 0.10, 78), look(0.80, 2.70, 1.70, 1.60, 0.75, 0.15, 76))),     # H1 hook
    (1.50, 3.00, (look(0.80, 2.30, 1.30, 1.95, 0.60, 0.40, 76), look(1.05, 2.05, 1.40, 2.05, 0.55, 0.45, 76))),     # H2 along the bed
    (3.20, 4.60, (look(1.60, 0.95, 1.35, 0.95, 3.50, 1.20, 82), look(1.85, 1.35, 1.40, 0.95, 3.50, 1.25, 80))),     # B1 wardrobe wide
    (4.80, 6.10, (look(0.95, 2.05, 1.85, 1.15, 3.45, 0.65, 76), look(1.30, 2.15, 1.75, 1.35, 3.45, 0.55, 74))),     # B2 wardrobe tight
    (6.30, 7.60, (look(1.25, 1.35, 1.45, 3.20, 2.10, 0.70, 78), look(1.45, 1.70, 1.50, 3.20, 2.10, 0.75, 76))),     # B3 desk
    (7.80, 9.20, (look(1.05, 2.25, 1.75, 3.10, 0.70, 0.60, 82), look(1.20, 2.45, 1.85, 3.10, 0.65, 0.55, 84))),     # B4 bookcase, rug
    (9.40, 10.90, (look(0.60, 3.10, 1.55, 2.45, 2.70, 1.05, 76), look(0.70, 2.95, 1.60, 2.40, 2.20, 0.90, 78))),   # L1 he checks the door over his shoulder
    (11.10, 13.40, (look(1.60, 3.15, 1.45, 1.45, 0.30, 1.10, 86), look(1.45, 3.12, 1.60, 1.30, 0.30, 1.30, 88))),  # L2 side-on lift
    (13.60, 14.85, (look(1.05, 2.55, 2.20, 1.75, 0.70, 0.10, 70), look(1.15, 2.40, 2.15, 1.78, 0.70, 0.05, 68))), # L3 the hatch opens
    (14.85, 16.90, (look(2.45, -1.45, 0.45, 1.68, 0.60, 0.25, 66), look(2.25, -1.15, -1.35, 1.66, 0.60, -1.55, 64))),  # D0 crane down the ladder with him, the lit hatch above
    (17.20, 18.90, (look(0.55, -1.10, -0.85, 1.30, 1.60, -1.25, 80), look(1.05, -0.70, -1.10, 1.10, 1.60, -1.40, 78))),  # D1 LEDs, rug, beanbag
    (19.10, 20.70, (look(2.05, -1.35, -0.45, 0.95, 1.90, ZD + 0.45, 56), look(1.80, -1.10, -0.55, 0.90, 1.90, ZD + 0.50, 54))),  # D2 behind him, mid-distance: desk, monitor
    (20.90, 22.30, (look(0.80, -1.60, -0.55, 1.45, DY1, ZD + 1.00, 56), look(1.15, -1.40, -0.60, 1.50, DY1, ZD + 1.05, 54))),  # D3 posters, fairy lights, wall shelf, headphones
    (22.50, 24.10, (look(1.30, 0.05, -1.05, 0.10, 0.75, ZD + 0.90, 76), look(1.25, 0.20, -1.15, 0.10, 0.72, ZD + 0.85, 74))),  # D4 game shelves
    (24.30, 25.90, (look(1.30, 0.60, -1.45, 2.10, 1.70, ZD + 0.35, 74), look(1.60, 0.85, -1.70, 2.10, 1.70, ZD + 0.30, 70))),  # D5 fridge
    (26.10, 27.60, (look(1.78, 0.92, -1.55, 1.14, 1.45, ZD + 0.32, 62), look(1.72, 1.08, -1.60, 1.14, 1.45, ZD + 0.30, 58))),  # D6 snack drawer, level
    (27.80, 29.40, (look(2.40, -1.45, -0.90, 1.00, 1.30, ZD + 0.55, 76), look(1.50, -0.90, -1.30, 0.95, 1.20, ZD + 0.50, 72))),  # D7 he games
    (29.60, 31.00, (look(2.95, -2.80, 1.00, 2.40, 2.60, 0.25, 72), look(2.05, -2.25, 0.65, 2.40, 2.60, 0.10, 72))),  # F1a dollhouse: mum opens the door, walks in
    (31.20, 32.50, (look(1.95, -1.85, 1.20, 2.45, 2.55, 0.95, 52), look(2.45, -1.65, 1.15, 2.45, 2.55, 0.95, 50))),  # F1b punch in: she looks round
    (32.70, 34.10, (look(2.95, -1.70, 1.05, 2.45, 2.55, 0.95, 50), look(2.60, -1.40, 1.10, 2.45, 2.55, 0.95, 48))),  # F1c the shrug
    (34.40, 35.70, (look(1.95, -1.95, -0.25, 1.50, 1.70, -0.75, 70), look(1.55, -1.75, -0.55, 1.40, 1.60, -0.90, 70))),  # F1c she leaves; easing down to him
    (35.90, 37.40, (look(1.55, -1.60, -0.85, 0.94, 0.90, -1.55, 60), look(1.30, -1.35, -1.00, 0.94, 0.90, -1.60, 58))),  # F1d he turns side-on and waves
    (37.60, DUR, (look(1.15, -2.55, -0.65, 1.65, 1.70, -0.10, 76), look(2.15, -3.45, 0.25, 1.70, 1.90, 0.05, 76))),  # F2 final drifting pull-back: bedroom above, den below
]
HOOK_T = 0.34
HOOK_P = look(1.30, 2.85, 2.25, 1.85, 0.95, 0.30, 66)     # frame 1: high, looking down at the glowing hatch, the teen at one third     # frame 1: close on the teen at the glowing hatch, whips back as the bed lands
SEC_ON = 14.85                  # from here on the section (cut-away) is on, except the bedroom-only funny shots
def section(t):
    if REST:
        return REST_CUT == 1
    return t >= SEC_ON
def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c
def camera(t):
    if REST and REST_CAM:
        q = [float(v) for v in REST_CAM.split(';')[min(int(t), REST_CAM.count(';'))].split(',')]
        c = look(*q[:6], q[6] if len(q) > 6 else 84); c['vfov'] = c.pop('vf')
        return c
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    if t < HOOK_T:
        A, Bc = HOOK_P, _pose(*ST[0][2], c01(t / (ST[0][1] - ST[0][0])))
        e = smooth(c01((t - 0.06) / (HOOK_T - 0.06)))
        c = lerp_cam(A, Bc, e, lift=0.0)
        c['vfov'] = A['vf'] + (Bc['vfov'] - A['vf']) * e
        return c
    for i, (t0, t1, (a, b)) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            s = u
            return _pose(a, b, s)
        n0 = ST[i + 1][0]
        if t < n0:
            u = smooth((t - t1) / (n0 - t1))
            A, Bc = _pose(a, b, 1.0), _pose(*ST[i + 1][2], 0.0)
            c = lerp_cam(A, Bc, u, lift=2.0)
            c['vfov'] = A['vfov'] + (Bc['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)
# ------------------------------------------------------------------------------------------- lights (fixed slots)
LSKY = (11.5, 12.2, 13.3)
LSUN = (240000.0, 210000.0, 165000.0)
LFILL = (2.35, 2.33, 2.30)
LDEN = (3.8, 4.0, 4.3)
LLED = (3.6, 6.4, 7.0)
LBULB = (60.0, 52.0, 40.0)
SPANS = dict(led=1e9, fridge=(0, 0), pend=1e9, mon=1e9, fairy=1e9, lamp=1e9)
def k(L, f):
    return tuple(v * f for v in L)
def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))
def facing(center, normal, w, h, L):
    """Rectangle light of size w x h centred at `center`, shining along `normal`."""
    n = np.array(normal, float); n /= np.linalg.norm(n)
    ref = np.array([0, 0, 1.0]) if abs(n[2]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(ref, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    eu, ev = u * w, v * h
    if np.dot(np.cross(eu, ev), n) < 0:
        eu, ev = ev, eu
    c = np.array(center, float) - eu / 2 - ev / 2
    return rect_light(tuple(c), tuple(eu), tuple(ev), L)
def led_level(t):
    if REST:
        return 1.0
    on = SPANS['led']
    if t < on:
        return 0.0
    for a, b in ((on + 0.08, on + 0.15), (on + 0.20, on + 0.26)):      # a quick flicker, then on
        if a <= t < b:
            return 0.15
    return 1.0
def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else (0.0 if not REST else -1.0)
    cut = section(t)
    led = led_level(t)
    den = 1.0 if REST else 0.55 + 0.45 * led
    Ls = []
    wy0, wy1, wz0, wz1 = WIN
    Ls.append(rect_light((W + 0.24, wy1, wz0), (0, wy0 - wy1, 0), (0, 0, wz1 - wz0), LSKY, always=1))           # 0 sky (faces -x)
    sc = np.array([W + 0.15, (wy0 + wy1) / 2, (wz0 + wz1) / 2 + 0.1]) - SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(SUN_DIR), 0.07, LSUN, 0.0))                                           # 1 sun
    Ls.append(facing((0.02, 1.9, 1.5), (1, 0, 0), 3.0, 2.0, LFILL))                                            # 2 fill from the west wall
    Ls.append(facing((1.7, 1.9, H - 0.02), (0, 0, -1), 2.8, 3.2, k(LFILL, 0.6)))                               # 3 ceiling fill
    Ls.append(facing((1.7, D - 0.62, 1.4), (0, -1, 0.1), 2.6, 1.8, k(LFILL, 0.7)))                             # 4 north fill (in front of the wardrobe)
    Ls.append(facing((1.7, -0.10 if cut else 0.03, 1.4), (0, 1, 0), 3.0, 2.2, k(LFILL, 1.6 if cut else 0.8)))  # 5 south fill (the section's light into the room)
    Ls.append(facing((1.2, 1.0, SLAB - 0.03), (0, 0, -1), 2.0, 1.6, k(LDEN, 0.5 * den)))                       # 6 den ceiling fill
    Ls.append(facing((1.2, -0.08, -1.25), (0, 1, 0.12), 2.2, 1.8, k(LDEN, (0.85 if cut else 0.0) * den)))      # 7 den: the section's light
    Ls.append(facing((1.2, DY1 - 0.10, SLAB - 0.06), (0, -0.5, -1), 2.2, 0.10, k(LLED, 2.2 * led)))           # 8 LED cove north
    Ls.append(facing((0.10, 1.0, SLAB - 0.06), (0.5, 0, -1), 0.10, 1.9, k(LLED, 1.6 * led)))                  # 9 LED cove west
    Ls.append(facing((DX1 - 0.10, 1.0, SLAB - 0.06), (-0.5, 0, -1), 0.10, 1.9, k(LLED, 1.6 * led)))           # 10 LED cove east
    m0 = SPANS['mon']
    Ls.append(facing(((DDESK[0] + DDESK[1]) / 2, DY1 - 0.16, DDESK[4] + 0.30), (0, -1, 0.1), 0.56, 0.32,
                     k((2.4, 3.2, 4.2), ramp(t, m0, 1e9, 0.05))))                                                 # 11 monitor glow
    a0, a1 = SPANS['fridge']
    Ls.append(sphere_light(((FRIDGE[0] + FRIDGE[1]) / 2, FRIDGE[2] + 0.25, FRIDGE[4] - 0.10), 0.02, k(LBULB, 0.25 * ramp(t, a0, a1, 0.1))))  # 12 fridge light
    Ls.append(sphere_light((1.70, 2.15, 2.16), 0.05, k(LBULB, ramp(t, SPANS['pend'], 1e9, 0.1))))             # 13 pendant bulb
    Ls.append(facing((2.9, D + 0.9, 2.58), (0, 0, -1), 2.6, 1.0, k(LFILL, 1.4)))                               # 14 corridor
    Ls.append(sphere_light((DESK[0] + 0.23, DESK[2] - 0.27, DESK[3] + 0.38), 0.03, k(LBULB, 0.35 * ramp(t, SPANS['lamp'], 1e9, 0.1))))  # 15 desk lamp
    hx = (HAT[0] + HAT[1]) / 2
    Ls.append(facing((hx, (HAT[2] + HAT[3]) / 2, SLAB - 0.30), (0, 0, 1), 0.4, 0.4, k(LDEN, 0.9 * (1.0 if not cut else 0.3))))  # 16 glow up through the hatch
    Ls.append(facing((1.05, 2.55, 1.30), (0, 1, 0.05), 2.0, 1.8, k(LFILL, 0.9)))                             # 17 fill into the wardrobe
    Ls.append(facing((1.75, 0.75, 1.95), (0, 0, -1), 0.9, 0.8, k(LFILL, 1.4 * ramp(t, 13.2, 15.0, 0.2))))       # 18 fill into the bed box for the hatch
    return Ls
BLENDER = dict(
    exposure=-1.15,
    persistent=False,
    look='AgX - Medium High Contrast',
    separate=['backdrop'],
    fill_lights=[2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 16, 17, 18],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-3.0, 8.0, -2.0, 7.0)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015, 'floor_den': 0.0015},
    shutter=0.3,
    geo_bevel=0.004,
    geo_bevel_skip=('boy_', 'mum_', 'room', 'studio', 'backdrop', 'bl_', 'ceil', 'ceil_s', 'corr', 'slab', 'earth', 'den', 'wall_s', 'led_', 'fl_',
                    'mon_scr', 'seam', 'tA', 'tC', 'duv'),
    transparent_bounces=2,
)
if os.environ.get('SD_NOBEVEL') == '1':
    BLENDER.pop('geo_bevel', None)
if os.environ.get('UB_WARD_NOBEVEL') == '1':   # the geometry bevel breaks the wardrobe's top cubbies (black): frames 76-157 re-rendered without it
    BLENDER['geo_bevel_skip'] = BLENDER['geo_bevel_skip'] + ('ward',)
# ------------------------------------------------------------------------------------------- timeline
I4 = np.eye(4)
# beat sheet (seconds)
BOX_T = (0.04, 0.28)
HEAD_T = 0.62
BASE_T, MATT_T, DUV_T = 0.95, 1.55, 1.95
PIL_T = (2.20, 2.34, 2.48)
THROW_T = 2.70
WARD_T = 3.32
WDOOR_POP = 3.40
TA_T = 3.62
FB_T = 4.95
WDR_T = ((5.15, 5.80), (5.30, 5.92))
WTOP_T = 5.55
WSHUT_T = (6.00, 6.08, 6.16)
DESK_T = 6.45
DDESK_T = (6.80, 7.45)
LAMP_T = 7.05
CHAIR_T = (7.20, 7.55)
BOOK_T = 7.95
BKROW_T = [8.10 + 0.13 * j for j in range(5)]
RUG_T = (8.65, 8.95)
PEND_T = 9.05
ART_T = 4.40
# the story
WALK1 = [(0.40, (2.15, 1.55, 207.0)), (1.40, (2.55, 3.05, 170.0))]          # steps back as the bed lands
LOOK1 = (9.45, 10.45)           # looks round, checks the door over his shoulder
WALK2 = [(10.55, (2.55, 3.05, 170.0)), (11.00, (2.05, 1.95, 190.0)), (11.55, (2.50, 0.66, 270.0))]        # to the foot of the bed
LIFT_T = (11.80, 13.20)         # the bed rises
HATCH_T = (13.55, 14.15, 16.55, 16.95)   # opens, open, closes from below, shut
BED_DOWN = (16.95, 17.75)
STEP_IN = (14.10, 14.85)        # steps over the foot rail onto the strip, turns to face east
CLIMB = (15.05, 16.85)          # down the ladder
OFF_T = (16.85, 17.20)          # steps off the ladder
LED_T = 17.30
LOOKUP = (17.25, 18.30)
DEN_T = 17.85                   # rug, beanbag, cushions
DDK_T = 19.25
MON_T = (19.60, 19.95)          # lands, screen on
POST_T = (20.15, 20.40)
FAIRY_T = 20.60
PHONES_T = 21.40
SHELF_T = 22.65
GROW_T = [22.85 + 0.17 * j for j in range(5)]
FRIDGE_T = (24.45, 24.80, 25.65)
DDR_T = (26.25, 27.15)
WALK3 = [(18.35, (1.66, 0.60, 30.0)), (19.25, (BEAN[0] + 0.05, BEAN[1] - 0.30, 0.0))]
SIT_T = (19.30, 19.70)
STOOL_T = 28.65
MUM_IN = (30.05, 31.55)
LOOK_T = (31.60, 32.95)
SHRUG_T = (33.00, 34.00)
MUM_OUT = (34.40, 35.45)
BDOOR_T = (29.90, 35.60)
WAVE_T = (35.95, 37.35)
def lift_angle(t):
    if REST:
        return math.radians(LIFT_A) if REST_LIFT else 0.0
    a = 0.0
    if t >= LIFT_T[0]:
        u = c01((t - LIFT_T[0]) / (LIFT_T[1] - LIFT_T[0]))
        a = LIFT_A * (0.5 - 0.5 * math.cos(math.pi * u))
        tau = t - LIFT_T[1]
        if tau > 0:
            a = LIFT_A + 1.2 * math.exp(-tau / 0.08) * math.sin(2 * math.pi * tau / 0.16)
    if t >= BED_DOWN[0]:
        u = c01((t - BED_DOWN[0]) / (BED_DOWN[1] - BED_DOWN[0]))
        a = LIFT_A * (1 - u) ** 1.6 * (1 - 0.0 * u)
        tau = t - BED_DOWN[1]
        if tau > 0:
            a = 0.6 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.10))
    return math.radians(a)
def lift_M(t):
    return about((0.0, 0.0, 0.0), I4) @ T(HX, 0, HZ) @ R('y', -lift_angle(t)) @ T(-HX, 0, -HZ)
def hatch_angle(t):
    if REST:
        return math.radians(100) if REST_LIFT else 0.0
    o, op, c, sh = HATCH_T
    a = 0.0
    if t >= o:
        a = 100 * eob(c01((t - o) / (op - o)), 0.5)
    if t >= c:
        u = c01((t - c) / (sh - c))
        a = 100 * (1 - u * u)
        tau = t - sh
        if tau > 0:
            a = -1.0 * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
    return math.radians(a)
def strut_M(i, t, which):
    """Rigid transform for a strut half: the cylinder pivots at the lower anchor, the rod at the upper (riding the base)."""
    lo = np.array([STRUT_LO[0], STRUT_LO[1]])
    hi0 = np.array([STRUT_HI[0], STRUT_HI[1]])
    Mb = lift_M(t)
    hi = (Mb @ np.array([hi0[0], 0, hi0[1], 1.0]))[[0, 2]]
    a0 = math.atan2(hi0[1] - lo[1], hi0[0] - lo[0])          # rest direction lo->hi
    a1 = math.atan2(hi[1] - lo[1], hi[0] - lo[0])
    if which == 'cyl':
        # built along +x from lo; rotate to point at hi
        return about((lo[0], 0, lo[1]), R('y', -a1))
    # rod built along -x from hi0 (pointing at lo); move to hi and rotate to point at lo
    return T(hi[0] - hi0[0], 0, hi[1] - hi0[1]) @ about((hi0[0], 0, hi0[1]), R('y', -a1))
def ladder_x(z):
    return LADX - 0.035
def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    cen, ev = tl.cen, tl.ev
    drop, fly, slide, from_camera = tl.drop, tl.fly, tl.slide, tl.from_camera
    xb = W + 0.045
    def appear(name, t_on, t_off=None):
        return tl.custom(name, lambda t: (I4, t >= t_on and (t_off is None or t < t_off)))
    def ride(name, base, rider):
        return tl.custom(name, lambda t: (rider(t) @ base(t)[0], base(t)[1]))
    def drawer_fn(t_open, t_close, off, out=0.30, shut=0.22):
        off = np.array(off, float)
        def f(t):
            if t < t_open:
                return I4
            if t < t_close:
                return T(*(off * eob(c01((t - t_open) / out), 1.2)))
            k_ = 1 - smooth(c01((t - t_close) / shut))
            tau = t - t_close - shut
            wob = 0.004 * math.exp(-tau / 0.05) * math.sin(2 * math.pi * tau / 0.12) if tau > 0 else 0.0
            return T(*(off * k_ + off / (np.linalg.norm(off) + 1e-9) * wob))
        return f
    def hide_in_section(name):
        f = tl.anims.get(name)
        if f is None:
            tl.custom(name, lambda t: (I4, not section(t)))
            return
        tl.custom(name, lambda t, f=f: (f(t)[0], f(t)[1] and not section(t)))
    if REST:
        for nm in ('wall_s', 'art', 'ceil_s'):
            hide_in_section(nm)
        b = lambda t: (lift_M(t), True)
        for nm in ('base', 'matt', 'duv', 'pil0', 'pil1', 'pil2', 'throw'):
            tl.custom(nm, b)
        tl.custom('hatch', lambda t: (about((0, HAT[3], -0.02), R('x', -hatch_angle(t))), True))
        tl.custom('seam', lambda t: (I4, not REST_LIFT))
        for i in range(2):
            tl.custom(f'scyl{i}', lambda t, i=i: (strut_M(i, t, 'cyl'), True))
            tl.custom(f'srod{i}', lambda t, i=i: (strut_M(i, t, 'rod'), True))
        for nm in ('led_off', 'fl_off'):
            tl.custom(nm, lambda t: (I4, False))
        BOY.animate(tl, visible=False)
        MUM.animate(tl, visible=False)
        return tl
    cam_pos = lambda t: np.array(camera(t)['pos'])
    # ================= H1/H2 (0-3.0): the bed builds over the glowing hatch
    slide('bedbox', BOX_T[0], BOX_T[1], (0, 0, 1.05), 0.6, 1.0, 'deep')
    slide('headb', HEAD_T - 0.20, HEAD_T, (0, 1.6, 0), 0.8, 0.8, 'thud')
    def seam(t):
        return I4, (t < BOX_T[1] + 0.05) or (LIFT_T[0] + 0.3 <= t < HATCH_T[0] + 0.1)
    tl.custom('seam', seam)
    def onbase(nm, t1, h, kind, strength=0.6, bounce=0.06):
        f_ = drop(nm, t1 - 0.16, t1, h, bounce, strength, kind)
        tl.custom(nm, lambda t, f_=f_: (lift_M(t) @ f_(t)[0], f_(t)[1]))
    onbase('base', BASE_T, 0.55, 'thud', 0.8, 0.03)
    onbase('matt', MATT_T, 0.60, 'bwomp', 0.7, 0.10)
    onbase('duv', DUV_T, 0.45, 'swish', 0.5, 0.04)
    for kk, t1 in enumerate(PIL_T):
        onbase(f'pil{kk}', t1, 0.40, 'boing' if kk == 2 else 'tick', 0.45, 0.12)
    onbase('throw', THROW_T, 0.35, 'swish', 0.4, 0.05)
    for i in range(2):
        def cyl(t, i=i):
            return strut_M(i, t, 'cyl'), t >= BASE_T
        def rod(t, i=i):
            return strut_M(i, t, 'rod'), t >= BASE_T
        tl.custom(f'scyl{i}', cyl); tl.custom(f'srod{i}', rod)
    from_camera('art', ART_T - 0.22, ART_T, cam_pos(ART_T), 0.35, 0.6, 'clack')
    # ================= B1/B2 (3.2-6.1): the wardrobe wall
    slide('ward', WARD_T - 0.24, WARD_T, (-1.4, 0, 0), 0.8, 1.0, 'thud')
    def wdoor(i, t_pop, t_shut):
        hx_ = (0.003, 0.703, 2.097)[i]
        sgn = (-1, -1, 1)[i]
        def f(t):
            if t < t_pop:
                return I4, False
            a = math.radians(94)
            if t >= t_shut:
                u = c01((t - t_shut) / 0.20)
                a = math.radians(94) * (1 - u * u)
                tau = t - t_shut - 0.20
                if tau > 0:
                    a = math.radians(1.5) * math.exp(-tau / 0.05) * abs(math.sin(math.pi * tau / 0.09))
            return about((hx_, WARD[2] - 0.022, 0.0), R('z', sgn * a)), True
        tl.custom(f'wdoor{i}', f)
        ev(t_shut + 0.20, f'wdoor{i}_shut', 0.75, 'thud')
    for i in range(3):
        wdoor(i, WDOOR_POP + 0.06 * i, WSHUT_T[i])
    ev(WDOOR_POP, 'wdoor_pop', 0.4, 'swish')
    for i in range(8):
        slide(f'tA{i}', TA_T + 0.06 * i - 0.16, TA_T + 0.06 * i, (0.9, 0, 0), 0.8, 0.35, 'zip' if i == 0 else 'tick')
    for i in range(6):
        slide(f'tC{i}', TA_T + 0.40 + 0.06 * i - 0.16, TA_T + 0.40 + 0.06 * i, (-0.9, 0, 0), 0.8, 0.3, 'zip' if i == 0 else 'tick')
    for kk in range(10):
        t1 = FB_T - 0.12 + 0.065 * kk
        drop(f'fB{kk}', t1 - 0.13, t1, 0.30, 0.08, 0.32, ('tick', 'pip')[kk % 2])
    for i in range(2):
        o, c = WDR_T[i]
        f_ = drawer_fn(o, c, (0, -0.42, 0), out=0.24)
        tl.custom(f'wdr{i}', lambda t, f_=f_: (f_(t), True))
        ev(o + 0.08, f'wdr{i}_open', 0.5, 'swish'); ev(c + 0.22, f'wdr{i}_shut', 0.7, 'clack')
        for j in range(4):
            t1 = o + 0.24 + 0.06 * j
            g_ = drop(f'wdr{i}_f{j}', t1 - 0.12, t1, 0.25, 0.06, 0.3, 'pip', parent=lambda t, f_=f_: (f_(t), True))
    for i in range(4):
        drop(f'wtop{i}', WTOP_T + 0.07 * i - 0.14, WTOP_T + 0.07 * i, 0.30, 0.05, 0.35, 'tick')
    # ================= B3 (6.3-7.6): the desk under the window
    slide('desk', DESK_T - 0.22, DESK_T, (0, 0.9, 0), 0.8, 0.9, 'thud')
    ddf = drawer_fn(*DDESK_T, (-0.36, 0, 0), out=0.24)
    tl.custom('ddesk', lambda t: (ddf(t), t >= DESK_T - 0.22))
    tl.custom('ddesk', lambda t, g=tl.anims['desk']: (ddf(t) @ g(t)[0], g(t)[1]))
    ev(DDESK_T[0] + 0.08, 'dd_open', 0.5, 'swish'); ev(DDESK_T[1] + 0.22, 'dd_shut', 0.7, 'clack')
    for i in range(4):
        t1 = DDESK_T[0] + 0.24 + 0.07 * i
        drop(f'dd_p{i}', t1 - 0.12, t1, 0.25, 0.05, 0.3, 'pip', parent=lambda t: (ddf(t), True))
    drop('dd_pens', DDESK_T[0] + 0.56, DDESK_T[0] + 0.66, 0.2, 0.05, 0.3, 'tink', parent=lambda t: (ddf(t), True))
    drop('lamp', LAMP_T - 0.15, LAMP_T, 0.35, 0.05, 0.4, 'clack')
    SPANS['lamp'] = LAMP_T + 0.25
    ev(LAMP_T + 0.25, 'lamp_on', 0.35, 'click')
    drop('dbooks', LAMP_T + 0.12, LAMP_T + 0.26, 0.30, 0.04, 0.4, 'riffle')
    drop('mug', LAMP_T + 0.30, LAMP_T + 0.42, 0.25, 0.06, 0.3, 'clink')
    drop('apple', LAMP_T + 0.40, LAMP_T + 0.52, 0.25, 0.10, 0.3, 'pip')
    drop('vase', DESK_T + 0.25, DESK_T + 0.38, 0.25, 0.06, 0.3, 'clink')
    def chair(t):
        if t < CHAIR_T[0]:
            return I4, False
        u = eoc(c01((t - CHAIR_T[0]) / (CHAIR_T[1] - CHAIR_T[0])))
        return T(0, 1.2 * (1 - u), 0) @ about((2.42, 2.08, 0), R('z', 0.8 * (1 - u))), True
    tl.custom('chair', chair)
    ev(CHAIR_T[1], 'chair', 0.5, 'roll')
    # ================= B4 (7.8-9.2): the bookcase, the rug, the pendant
    slide('bookc', BOOK_T - 0.22, BOOK_T, (-0.75, 0, 0), 0.8, 0.85, 'thud')
    for j, t1 in enumerate(BKROW_T):
        slide(f'bk{j}', t1 - 0.14, t1, (-0.6, 0, 0), 0.7, 0.45, 'riffle')
    drop('bk_bask', BKROW_T[-1] + 0.10, BKROW_T[-1] + 0.22, 0.3, 0.06, 0.35, 'tick')
    drop('plant', 8.55 - 0.14, 8.55, 0.35, 0.04, 0.45, 'thud')
    def rug(t):
        if t < RUG_T[0]:
            return I4, False
        u = eoc(c01((t - RUG_T[0]) / (RUG_T[1] - RUG_T[0])))
        return about((0.72, 2.25, 0.0), S(0.02 + 0.98 * u, 1.0, 1.0)), True
    tl.custom('rug', rug)
    ev(RUG_T[1], 'rug', 0.5, 'swish')
    f_ = slide('pendant', PEND_T - 0.30, PEND_T, (0, 0, 1.2), 0.9, 0.55, 'tink')
    tl.custom('pendant_on', lambda t: (f_(t)[0], t >= PEND_T + 0.15))
    SPANS['pend'] = PEND_T + 0.15
    ev(PEND_T + 0.15, 'pend_on', 0.4, 'chime')
    drop('night', 2.95 - 0.15, 2.95, 0.4, 0.04, 0.6, 'thud')
    drop('nbooks', 3.05, 3.17, 0.25, 0.04, 0.3, 'riffle')
    drop('nlamp', 3.08, 3.22, 0.30, 0.06, 0.35, 'clack')
    # ================= the bed lifts, the hatch opens (11.6-14.85)
    def base_ride(nm):
        g = tl.anims[nm]
        return g
    ev(LIFT_T[0] + 0.05, 'lift_hiss', 0.5, 'creak'); tl.events[-1]['dur'] = LIFT_T[1] - LIFT_T[0] - 0.1
    ev(LIFT_T[1], 'lift_stop', 0.6, 'clunk')
    def hatch(t):
        return about((0, HAT[3], -0.02), R('x', -hatch_angle(t))), True
    tl.custom('hatch', hatch)
    ev(HATCH_T[0] + 0.02, 'hatch_click', 0.5, 'click')
    ev(HATCH_T[0] + 0.10, 'hatch_creak', 0.45, 'creak'); tl.events[-1]['dur'] = 0.45
    ev(HATCH_T[3], 'hatch_shut', 0.6, 'clack')
    ev(BED_DOWN[1], 'bed_down', 0.9, 'thud')
    # ================= section on: hide the south wall and the art on it
    for nm in ('wall_s', 'art', 'ceil_s'):
        hide_in_section(nm)
    # ================= the den (18.8-31)
    SPANS['led'] = LED_T
    tl.custom('led_off', lambda t: (I4, True))
    tl.custom('led_on', lambda t: (I4, led_level(t) > 0.5))
    tl.custom('led_bias', lambda t: (I4, led_level(t) > 0.5))
    ev(LED_T, 'led_click', 0.6, 'click'); ev(LED_T + 0.27, 'led_on', 0.6, 'chime')
    drop('rug_den', DEN_T - 0.16, DEN_T, 0.30, 0.02, 0.5, 'swish', tilt=0.3)
    drop('bean', DEN_T + 0.40 - 0.20, DEN_T + 0.40, 0.55, 0.12, 0.8, 'bwomp')
    drop('cushA', DEN_T + 0.70 - 0.15, DEN_T + 0.70, 0.40, 0.10, 0.45, 'boing')
    drop('cushB', DEN_T + 0.84 - 0.15, DEN_T + 0.84, 0.40, 0.10, 0.45, 'tick')
    dk = drop('ddk', DDK_T - 0.18, DDK_T, 0.45, 0.03, 0.85, 'thud')
    ddf2 = drawer_fn(*DDR_T, (0, -0.26, 0), out=0.26)
    ride('ddr', dk, ddf2)
    for i in range(6):
        t1 = DDR_T[0] + 0.28 + 0.07 * i
        f_ = drop(f'ddr_p{i}', t1 - 0.12, t1, 0.25, 0.08, 0.3, ('pip', 'tick')[i % 2])
        ride(f'ddr_p{i}', f_, lambda t: ddf2(t) @ dk(t)[0])
    ev(DDR_T[0] + 0.10, 'ddr_open', 0.5, 'swish'); ev(DDR_T[1] + 0.22, 'ddr_shut', 0.7, 'thud')
    drop('mon', MON_T[0] - 0.16, MON_T[0], 0.35, 0.03, 0.6, 'clack')
    f_m = tl.anims['mon']
    tl.custom('mon_scr', lambda t: (f_m(t)[0], t >= MON_T[1]))
    SPANS['mon'] = MON_T[1]
    ev(MON_T[1], 'mon_on', 0.5, 'chime2')
    drop('desk_things', MON_T[1] + 0.25, MON_T[1] + 0.37, 0.25, 0.06, 0.3, 'pip')
    drop('spk0', MON_T[1] + 0.45, MON_T[1] + 0.58, 0.30, 0.06, 0.4, 'clack')
    drop('spk1', MON_T[1] + 0.60, MON_T[1] + 0.73, 0.30, 0.06, 0.4, 'clack')
    drop('console', MON_T[1] + 0.80, MON_T[1] + 0.94, 0.30, 0.05, 0.45, 'clunk')
    from_camera('post_a', POST_T[0] - 0.20, POST_T[0], cam_pos(POST_T[0]), 0.35, 0.6, 'clack')
    from_camera('post_b', POST_T[1] - 0.20, POST_T[1], cam_pos(POST_T[1]), 0.35, 0.6, 'clack')
    from_camera('post_c', POST_T[1] + 0.05, POST_T[1] + 0.25, cam_pos(POST_T[1] + 0.25), 0.35, 0.5, 'clack')
    drop('fl_wire', FAIRY_T - 0.16, FAIRY_T, 0.25, 0.08, 0.3, 'zip')
    drop('fl_off', FAIRY_T - 0.16, FAIRY_T, 0.25, 0.08, 0.0, 'none')
    tl.custom('fl_on', lambda t: (I4, t >= FAIRY_T + 0.30))
    SPANS['fairy'] = FAIRY_T + 0.30
    ev(FAIRY_T + 0.30, 'fairy_on', 0.5, 'chime')
    fly('phones', PHONES_T - 0.20, PHONES_T, (-0.7, -0.5, 0.0), 0.05, 0.4, 'tink')
    from_camera('wshelf', 21.05 - 0.18, 21.05, cam_pos(21.05), 0.35, 0.5, 'clack')
    drop('wsh0', 21.30 - 0.13, 21.30, 0.30, 0.06, 0.35, 'tick')
    drop('wsh1', 21.48 - 0.13, 21.48, 0.30, 0.06, 0.35, 'pip')
    drop('wsh2', 21.66 - 0.13, 21.66, 0.30, 0.06, 0.4, 'boing')
    slide('shelf', SHELF_T - 0.22, SHELF_T, (0, -0.9, 0), 0.8, 0.85, 'thud')
    for j, t1 in enumerate(GROW_T):
        slide(f'games{j}', t1 - 0.14, t1, (0.6, 0, 0), 0.7, 0.45, 'riffle')
    drop('duck', GROW_T[-1] + 0.22, GROW_T[-1] + 0.34, 0.3, 0.12, 0.35, 'boing')
    drop('fridge', FRIDGE_T[0] - 0.18, FRIDGE_T[0], 0.40, 0.04, 0.8, 'thud')
    drop('fridge_in', FRIDGE_T[0] - 0.18, FRIDGE_T[0], 0.40, 0.04, 0.0, 'none')
    fo, fop, fc = FRIDGE_T
    gfr = tl.anims['fridge']
    def fdoor(t):
        a = 0.0
        if t >= fop:
            a = math.radians(105) * eob(c01((t - fop) / 0.30), 0.6)
        if t >= fc:
            u = c01((t - fc) / 0.22)
            a = math.radians(105) * (1 - u * u)
        M0, v = gfr(t)
        return M0 @ about((FRIDGE[1] - 0.005, FRIDGE[2] - 0.01, 0.0), R('z', a)), v
    tl.custom('fdr', fdoor)
    SPANS['fridge'] = (fop, fc + 0.2)
    ev(fop + 0.05, 'fr_open', 0.5, 'swish'); ev(fc + 0.22, 'fr_shut', 0.75, 'thud')
    for row in range(2):
        t1 = fop + 0.30 + 0.18 * row
        f_ = drop(f'cans{row}', t1 - 0.14, t1, 0.18, 0.05, 0.4, 'clink')
        tl.custom(f'cans{row}', lambda t, f_=f_: (gfr(t)[0] @ f_(t)[0], f_(t)[1]))
    drop('stool', STOOL_T - 0.15, STOOL_T, 0.35, 0.05, 0.45, 'clack')
    drop('bowl', STOOL_T + 0.15, STOOL_T + 0.27, 0.25, 0.06, 0.35, 'clink')
    # ================= people
    def boy_pose_at():
        stand = fg.POSES['stand']
        look_down = dict(stand, neck=36, spine=10, sh_r=14, elbow_r=86, sh_l=14, elbow_l=86, sh_l_out=0, sh_r_out=0, neck_turn=8)
        hold = dict(stand, sh_r=14, elbow_r=84, sh_l=8, elbow_l=24)
        w1p, w1a = fg.walk(WALK1, BOY)
        w2p, w2a = fg.walk(WALK2, BOY)
        w3p, w3a = fg.walk(WALK3, BOY)
        look_round = fg.track([(LOOK1[0], hold), (LOOK1[0] + 0.30, dict(hold, neck_turn=62, spine_twist=24, neck=-4)),
                               (LOOK1[0] + 0.70, dict(hold, neck_turn=62, spine_twist=24, neck=-4)),
                               (LOOK1[0] + 1.00, dict(hold, neck_turn=-30, spine_twist=-8)), (LOOK1[1], hold)])
        grip = dict(stand, spine=42, neck=14, hip_l=38, hip_r=38, knee_l=40, knee_r=40, ankle_l=10, ankle_r=10,
                    sh_l=48, sh_r=48, sh_l_out=10, sh_r_out=10, elbow_l=12, elbow_r=12)          # hands on the base's foot edge
        mid = dict(stand, spine=20, neck=-4, hip_l=14, hip_r=14, knee_l=16, knee_r=16, sh_l=92, sh_r=92, sh_l_out=10, sh_r_out=10,
                   elbow_l=14, elbow_r=14)
        top = dict(stand, spine=4, neck=-16, sh_l=126, sh_r=126, sh_l_out=12, sh_r_out=12, elbow_l=14, elbow_r=14)
        watch = dict(stand, neck=-22, sh_r=16, elbow_r=80, sh_l=10, elbow_l=24)
        lift_track = fg.track([(LIFT_T[0] - 0.30, hold), (LIFT_T[0] - 0.05, grip), (LIFT_T[0] + 0.35, mid), (LIFT_T[0] + 0.60, top),
                               (LIFT_T[0] + 0.95, watch), (STEP_IN[0], watch)])
        over = fg.track([(STEP_IN[0], watch), (STEP_IN[0] + 0.22, dict(fg.walk_pose(0.25), spine=16, sh_r=34, elbow_r=6, sh_l=10, elbow_l=22)),
                         (STEP_IN[0] + 0.45, dict(fg.walk_pose(0.75), spine=14, sh_r=30, elbow_r=6, sh_l=12, elbow_l=24)),
                         (STEP_IN[1], dict(stand, spine=14, sh_l=70, sh_r=70, elbow_l=60, elbow_r=60, sh_l_out=6, sh_r_out=6))])
        def climb_pose(t):
            u = (t - CLIMB[0]) / (CLIMB[1] - CLIMB[0])
            ph_ = u * 5.0 * math.pi
            s = math.sin(ph_)
            a = max(0.0, s); b = max(0.0, -s)
            return dict(stand, spine=10, neck=-6, neck_turn=-20, sh_l=72 + 32 * b, sh_r=72 + 32 * a, sh_l_out=6, sh_r_out=6,
                        elbow_l=96 - 24 * b, elbow_r=96 - 24 * a,
                        hip_l=8 + 44 * a, knee_l=12 + 66 * a, hip_r=8 + 44 * b, knee_r=12 + 66 * b, ankle_l=8, ankle_r=8)
        lookup = fg.track([(LOOKUP[0], hold), (LOOKUP[0] + 0.5, dict(hold, neck=-28, spine=-6, neck_turn=-18)),
                           (LOOKUP[1] - 0.3, dict(hold, neck=-22, spine=-4, neck_turn=26, spine_twist=12)), (LOOKUP[1], hold)])
        sit_p = dict(BOY.sit_pose(0.30), spine=-18, neck=10, sh_r=28, elbow_r=60, sh_l=26, elbow_l=62, sh_l_out=8, sh_r_out=8)
        wave_p = dict(sit_p, sh_r=148, sh_r_out=22, sh_r_rot=0, elbow_r=28, neck_turn=-45, spine_twist=-16)
        sit_tr = fg.track([(SIT_T[0], hold), (SIT_T[1], sit_p), (WAVE_T[0], sit_p), (WAVE_T[0] + 0.3, wave_p),
                           (WAVE_T[0] + 0.55, dict(wave_p, sh_r_out=38, elbow_r=40)), (WAVE_T[0] + 0.8, wave_p),
                           (WAVE_T[0] + 1.05, dict(wave_p, sh_r_out=38, elbow_r=40)), (WAVE_T[1], sit_p)])
        def pose(t):
            if t < 0.32:
                return look_down
            if t < WALK1[-1][0] + 0.1:
                return fg.lerp_pose(w1p(t), hold, c01((t - WALK1[-1][0] + 0.25) / 0.3))
            if t < LOOK1[1]:
                return look_round(t) if t >= LOOK1[0] else hold
            if t < WALK2[-1][0]:
                return w2p(t)
            if t < STEP_IN[0]:
                return lift_track(t)
            if t < CLIMB[0]:
                return over(t)
            if t < CLIMB[1]:
                return climb_pose(t)
            if t < OFF_T[1]:
                return fg.lerp_pose(climb_pose(CLIMB[1] - 1e-3), hold, c01((t - OFF_T[0]) / (OFF_T[1] - OFF_T[0])))
            if t < WALK3[0][0]:
                return lookup(t) if t < LOOKUP[1] else hold
            if t < WALK3[-1][0]:
                return w3p(t)
            return sit_tr(t)
        def at(t):
            if t < WALK1[0][0]:
                return WALK1[0][1]
            if t < WALK2[0][0]:
                return w1a(t)
            if t < WALK2[-1][0]:
                return w2a(t)
            if t < STEP_IN[0]:
                return WALK2[-1][1]
            if t < STEP_IN[1]:
                u = smooth(c01((t - STEP_IN[0]) / (STEP_IN[1] - STEP_IN[0])))
                yaw = 270 + (90 - 270 + 360) * smooth(c01((t - STEP_IN[0] - 0.4) / 0.35)) if False else 270 - 180 * smooth(c01((t - STEP_IN[0] - 0.4) / 0.35))
                return (2.50 - 0.45 * u, 0.66 - 0.06 * u, yaw)
            if t < OFF_T[1]:
                return (LADX - 0.28, 0.60, 90.0)
            if t < WALK3[0][0]:
                return (WALK3[0][1][0], WALK3[0][1][1], 90.0 - 60.0 * smooth(c01((t - OFF_T[1]) / 0.5)))
            if t < WALK3[-1][0]:
                return w3a(t)
            turn = smooth(c01((t - WAVE_T[0] + 0.35) / 0.40)) * (1 - smooth(c01((t - WAVE_T[1] - 0.05) / 0.40)))
            return (BEAN[0] + 0.02, BEAN[1] + 0.02, 70.0 * turn)
        def floor(t):
            if t < STEP_IN[0]:
                return 0.0
            if t < STEP_IN[1]:
                u = c01((t - STEP_IN[0]) / (STEP_IN[1] - STEP_IN[0]))
                return BH * math.sin(math.pi * min(1.0, u / 0.8))
            if t < CLIMB[0]:
                return 0.0
            if t < CLIMB[1]:
                u = (t - CLIMB[0]) / (CLIMB[1] - CLIMB[0])
                z0, z1 = 0.0, DZ0
                n = 6
                k_ = min(n - 1, int(u * n)); f = u * n - k_
                za = z0 + (z1 - z0) * k_ / n; zb = z0 + (z1 - z0) * (k_ + 1) / n
                return za + (zb - za) * smooth(c01(f / 0.7))
            return DZ0
        def seat(t):
            if t >= SIT_T[0] + 0.05:
                return DZ0 + 0.30 * smooth(c01((t - SIT_T[0]) / (SIT_T[1] - SIT_T[0]))) + (DZ0 + 0.0) * 0
            return None
        return pose, at, floor, seat
    bpose, bat, bfloor, bseat = boy_pose_at()
    def bseat2(t):
        if t >= SIT_T[1]:
            return DZ0 + 0.30
        return None
    def bfloor2(t):
        return bfloor(t)
    BOY.animate(tl, pose=bpose, at=bat, floor=bfloor2, seat=bseat2, visible=True)
    def bM(t):
        s = bseat2(t)
        return BOY.root(bpose(t), bat(t), floor=bfloor2(t), seat=s)
    def ctrl(t):
        if CLIMB[0] - 0.2 <= t < SIT_T[1] + 0.05:
            return I4, False
        rel = BOY.transforms(bpose(t), bM(t))
        return rel['boy_farm_r'], True
    tl.custom('ctrl', ctrl)
    ev(0.30, 'boy_flinch', 0.3, 'pip')
    ev(LOOK1[0] + 0.35, 'peek', 0.35, 'bip')
    ev(STEP_IN[0] + 0.30, 'step_in', 0.3, 'tick')
    for kk in range(6):
        ev(CLIMB[0] + (kk + 0.7) * (CLIMB[1] - CLIMB[0]) / 6, f'rung{kk}', 0.32, 'pluck_step'); tl.events[-1]['note'] = 6 - kk
    ev(OFF_T[1] - 0.1, 'step_off', 0.35, 'tick')
    ev(SIT_T[1] - 0.05, 'boy_sit', 0.6, 'bwomp')
    # mum: opens the bedroom door, looks round, shrugs, leaves
    o, c = BDOOR_T
    def bdoor(t):
        a = 0.0
        if t >= o:
            a = math.radians(88) * smooth(c01((t - o) / 0.45))
        if t >= c:
            u = c01((t - c) / 0.30)
            a = math.radians(88) * (1 - u * u)
        return about((DOOR[0] + 0.004, D - 0.03, 0.0), R('z', -a)), True
    tl.custom('bdoor', bdoor)
    ev(o + 0.05, 'bdoor_open', 0.4, 'click'); ev(c + 0.30, 'bdoor_shut', 0.85, 'thud')
    mw_in_p, mw_in_a = fg.walk([(MUM_IN[0], (2.95, 4.45, 180.0)), (MUM_IN[1] - 0.45, (2.70, 3.15, 195.0)), (MUM_IN[1], (2.45, 2.55, 235.0))], MUM)
    mw_out_p, mw_out_a = fg.walk([(MUM_OUT[0], (2.45, 2.55, 55.0)), (MUM_OUT[1] - 0.4, (2.75, 3.30, 10.0)), (MUM_OUT[1], (2.95, 4.45, 0.0))], MUM)
    mstand = fg.POSES['stand']
    hip = dict(mstand, sh_r=12, sh_r_out=30, elbow_r=95, sh_l_out=6, elbow_l=10)
    shrug = dict(mstand, sh_l=10, sh_r=10, sh_l_out=16, sh_r_out=16, elbow_l=90, elbow_r=90, sh_l_rot=45, sh_r_rot=45, neck=-4, spine=-2)
    mlook = fg.track([(LOOK_T[0], hip), (LOOK_T[0] + 0.40, dict(hip, neck_turn=48, spine_twist=14)),
                      (LOOK_T[0] + 0.85, dict(hip, neck_turn=48, spine_twist=14, neck=18)),
                      (LOOK_T[1] - 0.20, dict(hip, neck_turn=-44, spine_twist=-12)), (LOOK_T[1], hip),
                      (SHRUG_T[0] + 0.25, shrug), (SHRUG_T[0] + 0.55, dict(shrug, neck_turn=-36, neck=6)), (SHRUG_T[1] - 0.1, dict(shrug, neck_turn=-36, neck=6)), (SHRUG_T[1] + 0.1, mstand)])
    def mpose(t):
        if t < MUM_IN[1]:
            return mw_in_p(t)
        if t < LOOK_T[0]:
            return fg.lerp_pose(mw_in_p(MUM_IN[1]), hip, c01((t - MUM_IN[1]) / (LOOK_T[0] - MUM_IN[1])))
        if t < MUM_OUT[0]:
            return mlook(t)
        return mw_out_p(t)
    def mat_(t):
        if t < MUM_IN[1]:
            return mw_in_a(t)
        if t < MUM_OUT[0] - 0.25:
            return (2.45, 2.55, 235.0)
        if t < MUM_OUT[0]:
            u = smooth(c01((t - MUM_OUT[0] + 0.25) / 0.25))
            return (2.45, 2.55, 235.0 - 180.0 * u)
        return mw_out_a(t)
    MUM.animate(tl, pose=mpose, at=mat_, visible=lambda t: MUM_IN[0] - 0.05 <= t < MUM_OUT[1] + 0.05)
    ev(MUM_IN[0] + 0.1, 'mum_in', 0.3, 'tick')
    ev(LOOK_T[0] + 0.3, 'mum_look', 0.35, 'tick')
    ev(SHRUG_T[0] + 0.25, 'mum_shrug', 0.6, 'bwomp')
    ev(SHRUG_T[0] + 0.70, 'mum_shrug2', 0.35, 'boing')
    ev(WAVE_T[0] + 0.25, 'boy_wave', 0.45, 'bip')
    return tl
def music_cfg():
    return dict(bpm=BPM, MUSIC=dict(drop_at=0, chords=[[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                                    roots=[45, 41, 43, 40], pluck_bars=[0, 1], riser=False,
                                    hush=[[29.9, 34.3]]))
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    timeline().export(DUR, camera, lights, out)
    json.dump(music_cfg(), open(os.path.join(out, 'music.json'), 'w'))