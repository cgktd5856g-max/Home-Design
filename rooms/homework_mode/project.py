"""Homework Mode (L3): a 3.5 x 3.8 m teen bedroom whose desk wall stands on a 2.2 m oak floor turntable. A tidy study on
one face, a gaming den on the other. The teen spins it to the den, whips it back when the parent comes down the hall, is
caught "studying" with the headphones on, and the parent pulls a second controller out of the laundry. 45 s, no text.

    ROOM_REST=1 python3 ../../pipeline/run.py project.py <workdir> probe 0.5,1.5,...   # finished room, station start poses
    ROOM_REST=1 ROOM_END=1 ...                                                         # station end poses
    python3 ../../pipeline/run.py project.py <workdir> preview                         # code-renderer preview with music
    /root/bpyenv/bin/python ../../pipeline/blender_render.py project.py <outdir> --size 720x1280 ...

Geometry: hw_geom.py. Motion (turntable, figures, props): hw_story.py. This file: camera, lights, landing schedule.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
sys.path.insert(0, HERE)
import roomkit as rk
from roomkit import T, S, R, about, rect_light, sphere_light, spot_rect
from animkit import Timeline, c01, eoc, eob, smooth
from camkit import lerp_cam
import figure as fg
import hw_geom as G
import hw_story as HS
from hw_story import tt, I4

REST = os.environ.get('ROOM_REST') == '1'
REST_END = os.environ.get('ROOM_END') == '1'
FPS = 25
DUR = 20.0 if REST else 45.0
CAPTIONS = []


def build():
    G.build()
    HS.define_poses(G.TEEN, G.PARENT)


# ------------------------------------------------------------------------------------------- camera
def P(x, y, z, yaw, pitch, vf=80.0):
    return dict(pos=(x, y, z), yaw=yaw, pitch=pitch, vf=vf)


F1 = P(3.92, 0.24, 2.36, -54.3, -28.1, 84)
ST = [
    (0.00, 2.80, (F1, P(3.45, 0.70, 1.98, -66.0, -22.0, 74))),                                       # S1 hook
    (3.00, 5.80, (P(2.30, 0.85, 1.60, 30.0, -26.0), P(1.62, 2.25, 1.45, 88.0, -26.0))),              # S2 bed
    (5.80, 8.30, (P(2.85, 0.95, 1.40, -55.0, -4.9), P(3.45, 2.85, 1.65, -112.0, -12.0, 82))),        # S3 study + tease
    (8.50, 11.00, (P(2.80, 0.90, 1.35, -62.0, -22.0, 74), P(2.55, 0.42, 1.40, -92.0, -12.0, 74))),   # S4 drawer + south unit
    (11.20, 13.40, (P(3.60, 2.95, 1.55, -85.0, -9.5), P(3.30, 2.25, 1.62, -48.0, -10.5))),           # S5 wardrobe -> window
    (13.40, 16.30, (P(1.95, 3.05, 1.90, -195.0, -22.0, 80), P(3.15, 2.80, 1.55, -145.0, -12.5, 72))),  # S6 door + walk in
    (16.30, 17.45, (P(2.10, 2.98, 1.30, -168.0, -18.7, 68), P(1.98, 2.66, 1.12, -176.0, -24.0, 58))),  # S7 slump + press
    (17.45, 19.25, (P(3.24, 1.00, 5.40, -68.0, -65.8, 64), P(2.58, 0.25, 5.40, -38.0, -65.8, 64))),  # S8 overhead spin 1
    (19.25, 21.90, (P(2.95, 2.65, 1.55, -122.0, -4.6, 72), P(2.95, 1.55, 1.45, -65.0, -6.0, 70))),           # S9 den mode
    (22.10, 24.80, (P(2.40, 2.40, 2.15, -100.0, -8.0, 56), P(2.00, 3.05, 2.18, -150.0, -9.0, 56))),  # S10 figurines
    (24.80, 27.50, (P(2.80, 1.15, 1.10, -64.0, -10.0, 62), P(2.35, 0.65, 1.15, -12.0, -12.0, 62))),   # S11 controller
    (27.50, 28.45, (P(2.85, -1.12, 1.45, -72.0, -10.0, 74), P(2.85, -1.12, 1.45, -50.0, -10.0, 74))),  # S12 hall
    (28.45, 29.15, (P(2.75, 1.05, 1.20, -50.0, -18.0, 62), P(2.60, 0.98, 1.15, -38.0, -17.0, 62))),  # S13a panic, close
    (29.15, 30.80, (P(3.70, 3.45, 2.30, -127.0, -23.0, 66), P(3.50, 3.28, 2.22, -129.0, -22.0, 62))),  # S13b the whip
    (30.80, 32.50, (P(1.72, -0.60, 2.02, 9.5, -19.5, 46), P(1.74, -0.38, 1.98, 11.0, -20.5, 46))),   # S14 parent's view
    (32.50, 36.30, (P(3.55, 0.80, 2.30, -68.0, -26.1, 88), P(3.20, 0.32, 2.25, -45.0, -25.4, 88))),  # S15 spin 3
    (36.30, 39.10, (P(3.75, 2.45, 1.60, -112.0, -12.0, 80), P(3.45, 3.05, 1.80, -135.0, -16.0, 80))),  # S16 lights on
    (39.10, 42.00, (P(1.66, 0.50, 1.25, 16.0, -12.0, 72), P(1.82, 0.40, 1.32, 30.0, -13.0, 72))),   # S17 side: teen wins
    (42.00, 45.00, (P(2.95, 1.30, 1.55, -80.0, -15.0, 72), F1)),                                     # S18 back to frame 1
]


def _pose(a, b, s):
    c = lerp_cam(a, b, s, lift=0.0)
    c['vfov'] = a['vf'] + (b['vf'] - a['vf']) * s
    return c


def camera(t):
    if REST:
        st = ST[min(len(ST) - 1, int(t))][2]
        c = dict(st[1] if REST_END else st[0])
        c['vfov'] = c.pop('vf')
        return c
    for i, (t0, t1, (a, b)) in enumerate(ST):
        if t < t1 or i == len(ST) - 1:
            u = c01((t - t0) / (t1 - t0))
            s = math.sin(math.pi * u / 2) if i == len(ST) - 1 else u
            return _pose(a, b, s)
        n0 = ST[i + 1][0]
        if t < n0:
            u = smooth((t - t1) / (n0 - t1))
            A, B = _pose(a, b, 1.0), _pose(*ST[i + 1][2], 0.0)
            c = lerp_cam(A, B, u, lift=2.0)
            c['vfov'] = A['vfov'] + (B['vfov'] - A['vfov']) * u
            return c
    return _pose(*ST[-1][2], 1.0)


def overhead(t):
    return camera(t)['pos'][2] > G.H


# ------------------------------------------------------------------------------------------- lights (16 fixed slots)
LSKY = (10.0, 10.6, 11.6)
LSUN = (78000.0, 70000.0, 56000.0)
LFILL = (1.9, 1.86, 1.80)
LLAMP = (150.0, 118.0, 76.0)
LSHELF = (48.0, 41.0, 30.0)
LLED = (72.0, 66.0, 60.0)
LTOP = (2.4, 2.35, 2.3)
LALC = (2.6, 2.55, 2.5)
LSCR = (9.0, 10.0, 10.0)
LBOX = (6.0, 5.6, 5.0)
LPANEL = (22.0, 21.0, 19.0)
LCOVE = (40.0, 36.0, 30.0)
LHALL = (5.0, 4.9, 4.7)
BOX_SPOTS = [(5.05, 5.60, 'bed'), (8.85, 9.30, 'st'), (10.00, 10.35, 'su'), (11.40, 12.90, 'wr'),
             (25.20, 25.60, 'dn'), (29.05, 29.20, 'dn'), (36.00, 36.28, 'dn')]


def ramp(t, on, off=1e9, r=0.08):
    return c01((t - on) / r) * (1 - c01((t - off) / r))


def rect_xf(M, corner, eu, ev, L, always=0):
    c = (M @ np.array([*corner, 1.0]))[:3]
    return rect_light(tuple(c), tuple(M[:3, :3] @ np.array(eu)), tuple(M[:3, :3] @ np.array(ev)), L, always=always)


def k(L, f):
    return tuple(v * f for v in L)


def lights(mats4, vis):
    t = mats4['_t'][0, 3] if '_t' in mats4 else 0.0
    Mt = mats4.get('tt_core', I4)
    wx0, wx1, wz0, wz1 = G.WIN
    Ls = []
    Ls.append(rect_light((wx0, G.D + 0.16, wz0), (wx1 - wx0, 0, 0), (0, 0, wz1 - wz0), LSKY, always=1))           # 0 sky
    sc = np.array([(wx0 + wx1) / 2, G.D, (wz0 + wz1) / 2]) - G.SUN_DIR * 3.0
    Ls.append(spot_rect(tuple(sc), tuple(G.SUN_DIR), 0.06, LSUN, 0.0))                                           # 1 sun
    Ls.append(rect_light((0.7, 0.005, 0.4), (0, 0, 2.0), (3.3, 0, 0), LFILL, always=1))                            # 2 fill +y
    Ls.append(rect_light((G.X1 - 0.005, 0.4, 0.4), (0, 0, 2.0), (0, 3.0, 0), LFILL))                              # 3 fill -x
    Ls.append(rect_light((0.1, 0.4, 3.40), (0, 3.0, 0), (3.0, 0, 0), k(LTOP, 1.0 if vis.get('over_cap') else 0.0)))  # 4 overhead
    Ls.append(rect_light((0.10, 0.90, 2.55), (0, 2.0, 0), (0.9, 0, 0), LALC))                                      # 5 alcove
    f6 = ramp(t, 19.85, 29.50, 0.04) + ramp(t, 35.50, 1e9, 0.04)
    f7 = ramp(t, 20.05, 29.54, 0.04) + ramp(t, 35.55, 1e9, 0.04)
    Ls.append(rect_xf(Mt, (*G.L(-0.29, -0.93), 1.753), (0, 1.86, 0), (0.02, 0, 0), k(LLED, f6)))                 # 6 den LED (cubby)
    Ls.append(rect_xf(Mt, (*G.L(-0.29, -0.93), 1.955), (0, 1.86, 0), (0.02, 0, 0), k(LLED, f7)))                 # 7 den LED (cases)
    f8 = ramp(t, 19.60, 29.22, 0.04) + ramp(t, 35.40, 1e9, 0.04)
    Ls.append(rect_xf(Mt, (*G.L(-0.113, -0.55), 1.02), (0, 0, 0.62), (0, 1.10, 0), k(LSCR, f8)))                 # 8 screen spill
    lp = (Mt @ np.array([*G.LAMP_HEAD, 1.0]))[:3]
    Ls.append(sphere_light(tuple(lp), 0.03, k(LLAMP, ramp(t, 6.95, 1e9, 0.05))))                                  # 9 desk lamp
    Ls.append(box_light(t, Mt))                                                                                    # 10 enclosure fill
    Ls.append(rect_light((2.80, 2.10, G.H - 0.014), (0, 0.6, 0), (0.6, 0, 0), k(LPANEL, ramp(t, 37.50, 1e9, 0.15))))  # 11 panel
    Ls.append(rect_light((G.X1 - 0.07, 0.42, G.H - 0.062), (0, 3.16, 0), (0.06, 0, 0), k(LCOVE, ramp(t, 37.50, 1e9, 0.1))))  # 12 cove
    Ls.append(sphere_light((3.94, 3.45, 1.205), 0.02, k(LLAMP, ramp(t, 37.55, 1e9, 0.08))))                       # 13 reading
    Ls.append(rect_light((3.95, 2.08, 1.2955), (0, 1.24, 0), (0.02, 0, 0), k(LSHELF, ramp(t, 37.60, 1e9, 0.08))))  # 14 shelf strip
    fh = ramp(t, 10.50, 11.30) + ramp(t, 14.10, 15.60) + ramp(t, 17.40, 19.30) + ramp(t, 27.45, 33.80)
    Ls.append(rect_light((0.3, -1.15, 2.58), (0, 0.8, 0), (2.4, 0, 0), k(LHALL, fh)))                              # 15 hall
    return Ls


def box_light(t, Mt):
    for t0, t1, w in BOX_SPOTS:
        if t0 - 0.05 <= t < t1 + 0.20:
            f = ramp(t, t0 - 0.05, t1 + 0.12, 0.06)
            if w == 'bed':
                return rect_light((2.75, 1.85, 0.95), (0, 1.80, 0), (0.45, 0, 0), k(LBOX, f * 0.8))
            if w == 'st':
                return rect_light((1.75, 1.20, 1.00), (0, 0.45, 0), (0.45, 0, 0), k(LBOX, f * 0.6))
            if w == 'su':
                return rect_light((1.25, 0.10, 1.15), (0, 0.60, 0), (0.45, 0, 0), k(LBOX, f))
            if w == 'wr':
                return rect_light((1.32, 3.06, 0.50), (0, 0, 1.60), (0, 0.70, 0), k(LBOX, f * 1.7))
            if w == 'dn':
                return rect_light((1.80, 1.28, 1.00), (0, 0.45, 0), (0.40, 0, 0), k(LBOX, f * 0.6))
    return rect_xf(Mt, (*G.L(-0.70, -0.25), 0.50), (0, 0.5, 0), (0.4, 0, 0), k(LBOX, 0.6))                         # parked under the den desk


BLENDER = dict(
    exposure=-0.75,
    persistent=False,
    look='AgX - Medium High Contrast',
    translucent={'blind': 0.45},
    separate=['backdrop', 'cap'],
    fill_lights=[2, 3, 4, 5, 10, 15],
    wood_scale=(55.0, 1.6),
    bake_rect={'backdrop': (-2.1, 6.2, -0.3, 7.9)},
    bake_px={'backdrop': 0.006, 'floor': 0.0015},
    shutter=0.5,
)


# ------------------------------------------------------------------------------------------- timeline
def timeline():
    tl = Timeline(rk, FPS)
    ta = HS.make_teen(G.TEEN)
    pa = HS.make_parent(G.PARENT)
    pr = HS.Props(ta, pa)
    if REST:
        rest_timeline(tl, ta, pa, pr)
    else:
        main_timeline(tl, ta, pa, pr)
    tl.custom('_t', lambda t: (T(t, 0, 0), False))
    return tl


def ev(tl, t, name, s=0.5, kind='tick', **kw):
    e = dict(t=round(t, 3), name=name, strength=s, kind=kind)
    e.update(kw)
    tl.events.append(e)


def ride(tl, name, f):
    """Compose a landing animation (registered by tl.drop/fly/slide) with the turntable."""
    tl.custom(name, lambda t, f=f: (tt(t) @ f(t)[0], f(t)[1]))


def on_tt(tl, name, t_on=-1.0, t_off=1e9, base=None):
    tl.custom(name, lambda t: ((base or tt)(t), t_on <= t < t_off))


def common(tl, ta, pa, pr):
    """Pieces whose motion is the same in every mode: props, figures, drawers on the turntable, cap/ceiling."""
    ta.register(tl)
    pa.register(tl)
    tl.custom('ceiling', lambda t: (I4, not overhead(t)))
    tl.custom('ceiling_panel', lambda t: (I4, not overhead(t)))
    tl.custom('cove', lambda t: (I4, not overhead(t)))
    tl.custom('over_cap', lambda t: (I4, overhead(t)))
    tl.custom('bd_day', lambda t: (I4, camera(t)['pos'][2] < 4.0))


def rest_timeline(tl, ta, pa, pr):
    common(tl, ta, pa, pr)
    for nm in G.TT:
        on_tt(tl, nm)
    hide = lambda t: (I4, False)
    for nm in ('ring_led', 'ring_hot', 'st_btn_glow', 'dn_btn_glow', 'dn_screen_split', 'dn_screen_off', 'panel_lit', 'cove_lit',
               'reading_on', 'ctrl_par', 'laundry', 'hw_bk_a', 'hw_bk_b', 'door_leaf'):
        tl.custom(nm, hide)
    tl.custom('ctrl_teen', lambda t: (pr.ctrl_teen(0.0) @ np.linalg.inv(G.REF['ctrl_teen']), True))
    tl.custom('dn_phones', lambda t: (pr.phones(0.0) @ np.linalg.inv(T(*G.PHONES_C)), True))
    tl.custom('chair', lambda t: (T(2.16 - G.CHAIR0[0], 0, 0), True))


def main_timeline(tl, ta, pa, pr):
    drop, fly, slide = tl.drop, tl.fly, tl.slide
    E = lambda *a, **kw: ev(tl, *a, **kw)
    common(tl, ta, pa, pr)
    # ================================================================ S1 (0-2.8): the disc, planks, partition, desk, shelves
    def disc(t):
        if t < 0.02:
            return I4, False
        if t < 0.30:
            u = (t - 0.02) / 0.28
            z = 1.40 * (1 - u * u)
        else:
            tau = t - 0.30
            z = 0.06 * math.exp(-tau / 0.07) * abs(math.sin(math.pi * tau / 0.11))
        return T(0, 0, z) @ tt(t), True
    tl.custom('tt_disc', disc)
    tl.custom('ring_led', lambda t: (I4, t < 1.50))
    hot = [(7.75, 8.50), (17.10, 19.25), (29.45, 30.75), (33.55, 35.75)]
    tl.custom('ring_hot', lambda t: (I4, any(a <= t < b for a, b in hot)))
    tl.custom('ring_off', lambda t: (I4, t >= 1.50 and not any(a <= t < b for a, b in hot)))
    E(0.30, 'disc', 1.0, 'deep')
    for k_, tk in enumerate((0.40, 0.55, 0.70, 0.85)):
        E(tk, f'disc_tick{k_}', 0.3, 'tick')
    E(0.88, 'disc_roll', 0.4, 'roll'); E(0.90, 'disc_stop', 0.5, 'click')
    planks = [n for n in rk.ORDER if n.startswith('plank_')]
    for n in planks:
        lo, hi = rk.bounds(n)
        cx, cy = np.clip(G.C[0], lo[0], hi[0]), np.clip(G.C[1], lo[1], hi[1])
        d = max(0.0, math.hypot(cx - G.C[0], cy - G.C[1]) - G.R_BAND)
        t1 = 0.40 + 0.50 * min(1.0, d / 2.4)
        drop(n, t1 - 0.10, t1, 0.10, 0.04, 0.0, 'none')
    # partition slides in from the east along y 1.90 and lands at 1.00
    core_in = slide('tt_core', 0.55, 1.00, (2.6, 0, 0), 0.6, 0.0, 'none')
    ride(tl, 'tt_core', core_in)
    E(0.62, 'core_swish', 0.5, 'swish'); E(1.00, 'core_land', 0.8, 'deep'); E(1.03, 'core_clunk', 0.6, 'clunk')
    E(1.05, 'rock', 0.4, 'creak', dur=0.4)
    wr = slide('wardrobe', 1.10, 1.50, (2.4, 0, 0), 0.8, 0.8, 'thud')
    ride(tl, 'st_desk', fly('st_desk', 1.75, 2.00, (0.6, 0, 0.25), 0.05, 0.0, 'none')); E(2.00, 'st_desk', 0.6, 'clack')
    for k_, tk in enumerate((2.10, 2.20, 2.30)):
        ride(tl, f'st_shelf{k_ + 1}', fly(f'st_shelf{k_ + 1}', tk - 0.12, tk, (0.45, 0, 0.0), 0.04, 0.0, 'none'))
        E(tk, f'shelf{k_}', 0.4, 'clack')
    ride(tl, 'st_books2', fly('st_books2', 2.35, 2.70, (0.40, 0, 0.06), 0.04, 0.0, 'none')); E(2.50, 'books2', 0.4, 'riffle')
    # den furniture appears hidden behind the wall at 1.60
    for nm in ('dn_desk', 'dn_drawer', 'dn_panel', 'dn_screen', 'dn_peg', 'dn_cubby', 'dn_cases', 'dn_crate', 'dn_player', 'dn_stand',
               'dn_btn', 'dn_btn_cap', 'dn_arm', 'dn_lid'):
        pass
    for nm in ('dn_desk', 'dn_panel', 'dn_screen', 'dn_peg', 'dn_cubby', 'dn_cases', 'dn_crate', 'dn_player', 'dn_stand', 'dn_btn'):
        on_tt(tl, nm, 1.60)
    tl.custom('dn_drawer', lambda t: (HS.dn_drawer(t), t >= 1.60))
    # ================================================================ S2 (3.0-5.8): bed, drawers, mattress, bedding, shelf
    drop('bed', 3.05, 3.25, 0.9, 0.03, 0.9, 'thud')
    drawer_opens = [(5.05, 5.45), (5.15, 5.52), (5.25, 5.60)]
    for k_ in range(3):
        nm = f'bed_dr{k_ + 1}'
        tland = 3.35 + 0.10 * k_
        fin = fly(nm, tland - 0.12, tland, (-0.35, 0, 0.0), 0.04, 0.0, 'none')
        to, tc = drawer_opens[k_]

        def fdr(t, fin=fin, to=to, tc=tc):
            M, v = fin(t)
            return M @ T(-0.42 * HS.travel(t, [(to, tc, False)]), 0, 0), v
        tl.custom(nm, fdr)
        E(tland, nm, 0.5, 'pluck_step', note=k_)
        E(to, nm + '_open', 0.3, 'swish')
        roll_t = 5.15 + 0.08 * k_
        drop(f'bed_rolls{k_ + 1}', roll_t, roll_t + 0.12, 0.30, 0.04, 0.3, 'none', parent=fdr)
    E(5.25, 'rolls', 0.35, 'riffle'); E(5.55, 'bed_dr_shut', 0.6, 'clack')
    drop('mattress', 3.55, 3.70, 0.5, 0.05, 0.5, 'bwomp')
    drop('duvet', 3.75, 3.90, 0.35, 0.03, 0.4, 'swish')
    drop('pillow_1', 3.93, 4.05, 0.35, 0.08, 0.3, 'bonk')
    drop('pillow_2', 4.03, 4.15, 0.35, 0.08, 0.3, 'bonk')
    drop('throw', 4.18, 4.30, 0.30, 0.03, 0.3, 'swish')
    slide('bed_shelf', 4.30, 4.45, (0.25, 0, 0), 0.8, 0.5, 'clack')
    tl.custom('bed_shelf_led', lambda t: (tl.anims['bed_shelf'](t)[0], t >= 37.60))
    drop('bs_comics', 4.45, 4.55, 0.25, 0.04, 0.4, 'pip')
    drop('bs_plant', 4.55, 4.65, 0.25, 0.06, 0.4, 'pip')
    drop('bs_speaker', 4.65, 4.75, 0.25, 0.04, 0.4, 'tick')
    drop('bs_mug', 4.75, 4.85, 0.25, 0.05, 0.4, 'clink')
    fly('reading_light', 4.83, 4.95, (-0.25, 0, 0), 0.03, 0.4, 'tink')
    tl.custom('reading_on', lambda t: (I4, t >= 37.55))
    # ================================================================ S3 (5.8-8.3): study face dressing, the tease
    ride(tl, 'st_pinboard', fly('st_pinboard', 5.78, 5.90, (0.35, 0, 0.0), 0.03, 0.0, 'none')); E(5.90, 'pinboard', 0.5, 'clack')
    ride(tl, 'st_books1', fly('st_books1', 6.05, 6.40, (0.40, 0, 0.06), 0.04, 0.0, 'none')); E(6.15, 'books1', 0.4, 'riffle')
    ride(tl, 'st_books3', fly('st_books3', 6.50, 6.85, (0.40, 0, 0.06), 0.04, 0.0, 'none')); E(6.60, 'books3', 0.4, 'riffle')
    ride(tl, 'st_lamp', drop('st_lamp', 6.83, 6.95, 0.30, 0.05, 0.4, 'tink'))
    on_tt(tl, 'st_lamp_on', 6.95)
    ride(tl, 'st_plant', drop('st_plant', 7.00, 7.10, 0.25, 0.06, 0.3, 'bonk'))
    ride(tl, 'st_cards', fly('st_cards', 7.15, 7.25, (0.25, 0, 0), 0.03, 0.3, 'pip'))
    ride(tl, 'st_cards2', fly('st_cards2', 7.25, 7.35, (0.25, 0, 0), 0.03, 0.3, 'pip'))
    bk_in = drop('hw_bk_a', 7.33, 7.45, 0.25, 0.04, 0.4, 'pip')
    tl.custom('hw_bk_a', lambda t: ((pr.book(t) @ np.linalg.inv(pr.B0)) @ (bk_in(t)[0] if t < 7.60 else I4), t >= 7.33))
    piv = np.array([0, G.C[1], 0.752])

    def bk_b(t):
        M = pr.book(t) @ np.linalg.inv(pr.B0)
        if t < 7.60:
            M = M @ bk_in(t)[0]
        return M @ about(piv, R('x', -pr.flap(t))), t >= 7.33
    tl.custom('hw_bk_b', bk_b)
    ride(tl, 'st_penpot', drop('st_penpot', 7.50, 7.60, 0.25, 0.05, 0.3, 'clink'))
    cap_in = drop('st_btn', 7.65, 7.75, 0.20, 0.05, 0.4, 'bip')
    st_press = [(7.75, 8.05), (17.10, 17.40), (33.55, 33.85)]
    ride(tl, 'st_btn', cap_in)
    tl.custom('st_btn_cap', lambda t: (tt(t) @ cap_in(t)[0], t >= 7.65 and not any(a <= t < b for a, b in st_press)))
    tl.custom('st_btn_glow', lambda t: (tt(t) @ cap_in(t)[0], any(a <= t < b for a, b in st_press)))
    E(7.80, 'tease', 0.4, 'creak', dur=0.5); E(8.30, 'tease_clunk', 0.5, 'clunk')
    # ================================================================ S4 (8.5-11.0): chair, south unit, drawer, cubbies, laundry
    tl.custom('chair', lambda t: (T(HS.chair_xy(t)[0] - G.CHAIR0[0], HS.chair_xy(t)[1] - G.CHAIR0[1], 0), t >= 8.35))
    E(8.65, 'chair', 0.3, 'roll')
    su = slide('south_unit', 8.50, 8.70, (2.6, 0, 0), 0.8, 0.8, 'thud')
    tl.custom('st_drawer', lambda t: (HS.st_drawer(t), t >= 1.75))
    E(8.85, 'st_open', 0.3, 'swish')
    for nm, tk, kd in (('st_pens', 8.95, 'tick'),):
        f = drop(nm, tk, tk + 0.10, 0.20, 0.04, 0.0, 'none')
        tl.custom(nm, lambda t, f=f: (HS.st_drawer(t) @ f(t)[0], f(t)[1]))
    E(8.95, 'pens', 0.3, 'tick'); E(9.05, 'pens2', 0.3, 'tick'); E(9.15, 'sticky', 0.3, 'pip'); E(9.30, 'st_shut', 0.5, 'clack')
    for k_ in range(4):
        tk = 9.45 + 0.13 * k_
        fly(f'su_box_{k_ + 1}', tk - 0.14, tk, (0.45, 0, 0.12), 0.08, 0.0, 'none')
        E(tk, f'su_box{k_}', 0.4, 'pluck_step', note=k_)
    su_l = lambda t: (T(0.45 * HS.travel(t, [(10.00, 10.35, False)]), 0, 0) @ su(t)[0], su(t)[1])
    tl.custom('su_laundry', su_l)
    E(10.00, 'su_open', 0.3, 'swish')
    drop('su_hamper', 10.05, 10.15, 0.35, 0.04, 0.0, 'none', parent=su_l)
    drop('su_hoodie', 10.10, 10.20, 0.30, 0.04, 0.0, 'none', parent=su_l)
    E(10.15, 'hamper', 0.5, 'bwomp'); E(10.35, 'su_shut', 0.5, 'clack')
    fb = fly('su_ball', 10.35, 10.55, (0.5, 0, 0.3), 0.25, 0.0, 'none'); E(10.55, 'ball', 0.5, 'boing')
    drop('su_blanket', 10.62, 10.75, 0.25, 0.04, 0.4, 'pip')
    # ================================================================ S5 (11.2-13.4): wardrobe, blind, sill
    def wdoor(name, hinge_y, sign):
        hz = np.array([1.21, hinge_y, 0.0])

        def f(t):
            if t < 11.13:
                return I4, False
            if t < 11.25:
                u = (t - 11.13) / 0.12
                return T(0.30 * (1 - eoc(u)), 0, 0), True
            if t < 11.28:
                a = 0.0
            elif t < 12.75:
                a = 95.0 * eob(c01((t - 11.28) / 0.25), 0.8)
            else:
                a = 95.0 * (1 - smooth((t - 12.75) / 0.15))
            return about(hz, R('z', math.radians(sign * a))), True
        tl.custom(name, f)
    wdoor('wr_door_s', 3.03, -1)
    wdoor('wr_door_n', 3.79, 1)
    E(11.25, 'wr_doors', 0.5, 'clack'); E(11.30, 'wr_open', 0.3, 'swish'); E(12.90, 'wr_shut', 0.6, 'clack')
    rail = lambda t: (T(0.35 * HS.travel(t, [(11.50, 12.60, False)]), 0, 0), t >= 1.50)
    tl.custom('wr_rail', rail)
    E(11.50, 'rail_out', 0.4, 'zip', len=0.3); E(12.60, 'rail_in', 0.4, 'zip', len=0.25)
    drop('wr_garments', 11.60, 12.00, 0.40, 0.03, 0.0, 'none', parent=rail)
    for tk in (11.60, 11.75, 11.90):
        E(tk, 'gm', 0.3, 'tick')
    E(12.00, 'gm_swish', 0.3, 'swish')
    for k_, tk in enumerate((12.10, 12.22, 12.35)):
        drop(f'wr_sweaters{k_}', tk - 0.10, tk, 0.25, 0.04, 0.3, 'pip')
    drop('wr_shoes', 12.35, 12.45, 0.25, 0.03, 0.4, 'clack')
    tl.custom('wr_door_s', tl.anims['wr_door_s'])

    def blind(t):
        if t < 12.70:
            return I4, False
        u = smooth((t - 12.70) / 0.20)
        return about((0, 0, G.WIN[3] + 0.07), S(1, 1, max(0.02, u))), True
    tl.custom('blind', blind)
    E(12.90, 'blind', 0.4, 'swish')
    drop('sill_plant', 12.95, 13.05, 0.25, 0.05, 0.3, 'bonk')
    drop('sill_jar', 13.10, 13.20, 0.25, 0.05, 0.3, 'clink')
    # ================================================================ S6 (13.4-16.3): door, bench, hall, the teen walks in
    hinge = np.array([2.35, 0.0, 0.0])

    def door_ang(t):
        if t < 13.40:
            return 85.0
        if t < 13.55:
            return 85.0 * (1 - ((t - 13.40) / 0.15) ** 2)
        if t < 14.15:
            return 0.0
        if t < 15.20:
            return 85.0 * smooth((t - 14.15) / 0.30)
        if t < 15.50:
            return 85.0 * (1 - smooth((t - 15.20) / 0.30))
        if t < 30.72:
            return 0.0
        if t < 33.50:
            return 85.0 * smooth((t - 30.72) / 0.25)
        if t < 33.80:
            return 85.0 * (1 - smooth((t - 33.50) / 0.30))
        return 0.0

    def leaf(t):
        return about(hinge, R('z', -math.radians(door_ang(t)))), t >= 13.40
    tl.custom('door_leaf', leaf)
    E(13.55, 'door_shut', 0.7, 'thud')
    tl.custom('sidelight', lambda t: (T(0, 0, 0.15 * (1 - eoc(c01((t - 13.50) / 0.10)))), t >= 13.50))
    E(13.60, 'sidelight', 0.4, 'tink')
    slide('bench', 13.58, 13.75, (0, 0.5, 0), 0.8, 0.0, 'none')
    slide('batten', 13.60, 13.75, (0, 0.3, 0), 0.8, 0.0, 'none'); E(13.75, 'bench', 0.7, 'thud')
    drop('bench_shoes', 13.75, 13.85, 0.25, 0.04, 0.3, 'pip'); E(13.95, 'shoes2', 0.3, 'pip'); E(14.05, 'shoes3', 0.3, 'pip')
    fly('pegs_items', 14.00, 14.10, (0, 0.30, 0.10), 0.04, 0.3, 'tick'); E(14.17, 'tote', 0.3, 'tick'); E(14.24, 'cap', 0.3, 'tick')
    E(14.15, 'door_open', 0.4, 'creak', dur=0.3); E(15.50, 'door_click', 0.5, 'click')
    E(16.05, 'sit', 0.2, 'bwomp'); E(16.30, 'roll_in', 0.4, 'roll')
    for tk in (14.55, 14.90, 15.25):
        E(tk, 'step', 0.15, 'tick')
    # door levers ride the leaf
    for nm in ('door_lever_in', 'door_lever_out'):
        pass
    # ================================================================ S7 (16.3-17.45): slump and the press
    E(16.32, 'book_open', 0.3, 'riffle'); E(16.60, 'sigh', 0.5, 'bwomp'); E(17.10, 'press', 0.4, 'bip'); E(17.50, 'rollback', 0.4, 'roll')
    # ================================================================ S8 (17.45-19.25): spin 1
    ev(tl, 17.50, 'spin1', 0.0, 'hum', dur=1.5)
    E(19.00, 'lock1', 0.8, 'clunk'); E(19.00, 'lock1p', 0.5, 'pluck', note=79); E(19.08, 'lock1q', 0.5, 'pluck', note=84); E(19.00, 'lock1c', 0.4, 'click')
    # ================================================================ S9 (19.25-21.9): den mode
    E(19.55, 'roll_in2', 0.4, 'roll')
    pic = lambda t: (19.60 <= t < 29.22)
    tl.custom('dn_screen_pic', lambda t: (tt(t), pic(t)))
    tl.custom('dn_screen_split', lambda t: (tt(t), t >= 35.40))
    tl.custom('dn_screen_off', lambda t: (tt(t), t >= 1.60 and not pic(t) and t < 35.40))
    E(19.60, 'screen', 0.4, 'chime2')
    tl.custom('dn_led6', lambda t: (tt(t), (19.85 <= t < 29.50) or t >= 35.50))
    tl.custom('dn_led7', lambda t: (tt(t), (20.05 <= t < 29.54) or t >= 35.55))
    E(19.85, 'led6', 0.4, 'click'); E(20.05, 'led7', 0.4, 'click')
    lh = np.array(G.LID_HINGE)

    def lid_a(t):
        if t < 20.20:
            return 0.0
        if t < 20.70:
            return 75.0 * eob(c01((t - 20.20) / 0.20), 0.6)
        return 75.0 * (1 - smooth((t - 20.70) / 0.12))
    tl.custom('dn_lid', lambda t: (tt(t) @ about(lh, R('y', math.radians(lid_a(t)))), t >= 1.60))
    E(20.20, 'lid_up', 0.3, 'tick'); E(20.82, 'lid_down', 0.3, 'tick')
    rec_in = drop('dn_record', 20.35, 20.45, 0.18, 0.03, 0.4, 'pip')
    pc = np.array([*G.PLATTER, 0.0])

    def spin_ang(t):
        if t < 25.00:
            return 0.0
        w = 2 * math.pi * 0.55
        if t < 29.30:
            return w * (t - 25.00)
        if t < 29.60:
            tau = t - 29.30
            return w * 4.30 + w * (tau - tau * tau / 0.6)
        return w * 4.30 + w * 0.15 + (w * (t - 35.50) if t >= 35.50 else 0.0)
    tl.custom('dn_record', lambda t: (tt(t) @ about(pc, R('z', spin_ang(t))) @ rec_in(t)[0], rec_in(t)[1]))
    ap = np.array([*G.ARM_PIV, 0.0])
    tl.custom('dn_arm', lambda t: (tt(t) @ about(ap, R('z', math.radians(-32 * (1 - smooth((t - 24.80) / 0.20))))), t >= 1.60))
    E(25.00, 'arm', 0.3, 'tick')
    ride(tl, 'dn_hooks', fly('dn_hooks', 20.88, 21.00, (-0.25, 0, 0), 0.02, 0.3, 'click'))
    hp_in = drop('dn_phones', 21.28, 21.40, 0.25, 0.04, 0.4, 'tick')
    tl.custom('dn_phones', lambda t: (pr.phones(t) @ np.linalg.inv(T(*G.PHONES_C)) @ (hp_in(t)[0] if t < 21.6 else I4), t >= 21.28))
    ride(tl, 'dn_peg_plant', drop('dn_peg_plant', 21.55, 21.65, 0.20, 0.05, 0.3, 'pip'))
    # ================================================================ S10 (22.1-24.8): figurines, pegboard, trailing plant
    for i in range(12):
        tk = 22.25 + 0.125 * i
        ride(tl, f'dn_fig_{i + 1:02d}', drop(f'dn_fig_{i + 1:02d}', tk - 0.10, tk, 0.07, 0.10, 0.0, 'none'))
        E(tk, f'fig{i}', 0.35, 'pluck_step', note=i)
    ride(tl, 'dn_peg_coil', fly('dn_peg_coil', 23.78, 23.90, (-0.25, 0, 0.05), 0.03, 0.3, 'tick'))
    ride(tl, 'dn_peg_tray', fly('dn_peg_tray', 23.93, 24.05, (-0.25, 0, 0.05), 0.03, 0.3, 'tick'))
    ride(tl, 'dn_peg_pens', drop('dn_peg_pens', 24.10, 24.20, 0.15, 0.04, 0.3, 'tick'))
    ride(tl, 'dn_trail', drop('dn_trail', 24.23, 24.35, 0.20, 0.04, 0.4, 'pip'))
    # ================================================================ S11 (24.8-27.5): controller, headphones
    E(25.20, 'dn_open', 0.3, 'swish'); E(25.45, 'ctrl_hands', 0.5, 'boing'); E(25.60, 'dn_shut', 0.4, 'clack'); E(25.80, 'phones_on', 0.4, 'pip')
    tl.custom('ctrl_teen', lambda t: (pr.ctrl_teen(t) @ np.linalg.inv(G.REF['ctrl_teen']), t >= 1.60))
    # ================================================================ S12 (27.5-28.45): the hall
    for tk, s in ((27.65, 0.25), (28.00, 0.35), (28.35, 0.45), (28.70, 0.50)):
        E(tk, 'footstep', s, 'thud')
    tl.custom('laundry', lambda t: (pr.laundry(t) @ np.linalg.inv(G.REF['laundry']), t >= 27.50))
    tl.custom('ctrl_par', lambda t: (pr.ctrl_par(t) @ np.linalg.inv(G.REF['ctrl_par']), t >= 27.50))
    # ================================================================ S13 (28.45-30.8): panic and the whip
    E(28.55, 'jolt', 0.4, 'bonk'); E(29.05, 'dn_pop', 0.3, 'swish'); E(29.20, 'slam', 0.9, 'clack'); E(29.22, 'press2', 0.4, 'bip')
    dn_press = [(29.22, 29.52)]
    tl.custom('dn_btn_cap', lambda t: (tt(t), t >= 1.60 and not any(a <= t < b for a, b in dn_press)))
    tl.custom('dn_btn_glow', lambda t: (tt(t), any(a <= t < b for a, b in dn_press)))
    E(29.48, 'rollback2', 0.4, 'roll'); E(29.50, 'windup', 0.3, 'creak', dur=0.2)
    E(29.72, 'whip', 0.0, 'swish'); ev(tl, 30.40, 'whip_rumble', 0.6, 'rumble', len=0.68)
    E(30.40, 'impact', 1.0, 'clunk'); E(30.40, 'impact_c', 0.6, 'click'); E(30.40, 'impact_p', 0.5, 'pluck', note=79); E(30.48, 'impact_q', 0.5, 'pluck', note=84)
    E(30.80, 'roll_in3', 0.4, 'roll')
    # ================================================================ S14 (30.8-32.5): caught studying
    E(30.80, 'lever', 0.4, 'click'); E(30.80, 'door_creak', 0.3, 'creak', dur=0.25); E(30.95, 'book_up', 0.3, 'riffle')
    E(31.55, 'page', 0.25, 'riffle'); E(32.00, 'twist', 0.4, 'chime2'); E(32.30, 'book_drop', 0.3, 'bonk'); E(32.45, 'yay', 0.4, 'boing')
    # ================================================================ S15 (32.5-36.3): spin 3
    E(33.25, 'toss', 0.3, 'bwomp'); E(33.55, 'press3', 0.4, 'bip'); E(33.80, 'door_shut2', 0.4, 'click'); E(33.90, 'rollback3', 0.4, 'roll')
    ev(tl, 34.00, 'spin3', 0.0, 'hum', dur=1.5)
    E(35.40, 'split', 0.3, 'chime2'); E(35.50, 'lock3', 0.8, 'clunk'); E(35.50, 'lock3p', 0.5, 'pluck', note=79); E(35.58, 'lock3q', 0.5, 'pluck', note=84)
    E(35.50, 'lock3c', 0.4, 'click')
    E(36.00, 'roll_in4', 0.4, 'roll'); E(36.00, 'dn_open3', 0.3, 'swish'); E(36.22, 'ctrl_hands2', 0.5, 'boing'); E(36.28, 'dn_shut3', 0.5, 'clack')
    # ================================================================ S16 (36.3-39.1): pouf, lights on
    def pouf(t):
        if t < 36.70:
            return I4, False
        u = eoc((t - 36.70) / 0.25)
        return T(1.12 * (1 - u), 0, 0), True
    tl.custom('pouf', pouf)
    E(36.95, 'pouf', 0.4, 'roll'); E(37.20, 'plonk', 0.4, 'bwomp'); E(37.50, 'lights', 0.6, 'chime')
    tl.custom('panel_lit', lambda t: (I4, t >= 37.50 and not overhead(t)))
    tl.custom('cove_lit', lambda t: (I4, t >= 37.50 and not overhead(t)))
    # ================================================================ S17-S18
    E(40.50, 'win', 0.3, 'chime2'); E(40.55, 'drop', 0.25, 'bwomp'); E(44.00, 'cheer', 0.5, 'chime2')
    for tk in LEAN_T:
        pass
    check(tl)


LEAN_T = []


def check(tl):
    """Asserts from the plan: drawers shut whenever the disc turns; the chair parked at x 2.80 while it turns after 8.5 s."""
    for f in range(int(DUR * FPS)):
        t = f / FPS
        if HS.turning(t):
            assert abs(HS.travel(t, HS.ST_OPENS)) < 0.01 and abs(HS.travel(t, HS.DN_OPENS)) < 0.01, f'drawer open while turning at {t}'
            if t > 8.5:
                assert HS.chair_xy(t)[0] > 2.70, f'chair not parked while turning at {t:.2f}: {HS.chair_xy(t)}'


# ------------------------------------------------------------------------------------------- music
MUSIC = {"bpm": 120,
         "MUSIC": {"drop_at": 0,
                   "chords": [[57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65], [52, 55, 59, 62]],
                   "roots": [45, 41, 43, 40],
                   "pluck_bars": [0, 1],
                   "riser": False,
                   "mute": [[27.50, 32.00]]}}


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    build()
    rk.write_scene(os.path.join(out, 'scene.bin'))
    json.dump(MUSIC, open(os.path.join(out, 'music.json'), 'w'))
    tl = timeline()
    # the lights need the time: pass it through a hidden piece transform
    tl.export(DUR, camera, lights, out, subframes=int(os.environ.get('ROOM_SUB', '3')))
