"""Realism-kit look for the loft (REALKIT=1). Same room, same layout and timeline; only the look changes:
Poly Haven floor, oak, plaster and fabric textures, Poly Haven plants, the kit's props, spines without letters and
the kit's people. Without REALKIT=1 nothing here runs, so the delivered video is untouched.

    REALKIT=1 /root/bpyenv/bin/python pipeline/blender_render.py rooms/loft_hidden_closet/project.py <out> --test 5.1,32.6,45.3 ...
"""
import os

import numpy as np

import roomkit as rk
import figure as fg
import kitprops as kp
import polyhaven as ph
import textures

HERE = os.path.dirname(os.path.abspath(__file__))


PRINTED = {'cl_white': 'clp_white', 'cl_blue': 'clp_blue', 'cl_cream': 'clp_cream', 'cl_grey': 'clp_grey', 'cl_teal': 'clp_teal'}
PRINT_KIND = {'cl_white': 'stripes', 'cl_blue': 'dots', 'cl_cream': 'leaves', 'cl_grey': 'stripes', 'cl_teal': 'geo'}


def patch_geo(G):
    """Before G.build_all: folded stacks get a soft fold roll on their front edge (same random draws as before, so
    the rest of the room is unchanged)."""
    orig = G.stack
    for base, pm in PRINTED.items():                  # printed-tee materials (plain colour in the preview)
        if pm not in rk.MATIDX:
            rk.mat(pm, col=(0.6, 0.6, 0.6), rough=0.9)

    def stack(inst, cx, cy, z0, size, mats_, n, rng):
        z = z0
        sx, sy, sz = size
        for i in range(n):
            jx, jy = rng.uniform(-0.006, 0.006, 2)
            kx, ky = rng.uniform(0.95, 1.0), rng.uniform(0.95, 1.0)
            m = mats_[i % len(mats_)]
            if m in PRINTED and (i + len(inst)) % 3 == 0:
                m = PRINTED[m]                       # every third layer of some colours is a printed tee
            c = (cx + jx, cy + jy, z + sz / 2)
            sag = 0.004 * (i % 2)
            rk.add(inst, rk.rbox((c[0], c[1] + 0.006, c[2] - sag / 2), (sx * kx, sy * ky - 0.012, sz * 0.86 - sag), sz * 0.18, 3), m)
            yf = c[1] - sy * ky / 2 + sz * 0.42          # the fold faces the room (-y): a crisp rounded edge
            rk.add(inst, rk.tube([(c[0] - sx * kx / 2 + 0.004, yf, c[2]), (c[0] + sx * kx / 2 - 0.004, yf, c[2])], sz * 0.43, 12), m)
            z += sz * 0.97
        return z
    G.stack = stack
    G._kit_printed = PRINTED
    G._orig_stack = orig


def looks(G):
    """After G.build_all: Poly Haven textures on the room's own materials, real plants, a few kit props."""
    oak = rk.srgb(214, 184, 146)
    ph.texture('floor', 'laminate_floor_02', rot=90, tint=rk.srgb(222, 200, 168), tint_amount=0.75, rough=0.9)
    for i, ax in enumerate('xyz'):
        ph.texture(f'oak_{ax}', 'oak_veneer_01', tile=0.9, tint=oak, tint_amount=0.85, grain=i, rough=0.85, normal=0.6)
    for w in ('wall', 'wall_cl'):
        ph.texture(w, 'white_plaster_02', tile=1.6, tint=rk.MATS[rk.MATIDX[w]][1:4], detail=0.3, normal=0.35)
    for m, tex, tile in (('duvet', 'rough_linen', 0.22), ('mattress', 'cotton_jersey', 0.15), ('throw', 'knitted_fleece', 0.2),
                         ('pil_white', 'rough_linen', 0.2), ('pil_grey', 'rough_linen', 0.2), ('pil_blue', 'rough_linen', 0.2),
                         ('pil_terra', 'rough_linen', 0.2), ('box_linen', 'rough_linen', 0.25), ('box_grey', 'rough_linen', 0.25),
                         ('ott_top', 'rough_linen', 0.25)):
        ph.texture(m, tex, tile=tile, tint=rk.MATS[rk.MATIDX[m]][1:4], detail=0.5, normal=0.8)
        ph.shade(m, sheen=0.35)
    for nm in [n for n in rk.MATIDX if n.startswith('cl_')]:
        tex = 'denim_fabric' if nm in ('cl_denim', 'cl_navy') else 'cotton_jersey'
        ph.texture(nm, tex, tile=0.07, tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.8, normal=1.4, rough=1.1)
        ph.shade(nm, sheen=0.4)
    for nm in [n for n in rk.MATIDX if n.startswith('bin_')]:
        ph.texture(nm, 'hessian_230', tile=0.12, tint=rk.MATS[rk.MATIDX[nm]][1:4], detail=0.9, normal=1.3)
    # printed fabric storage boxes (an abstract check, no text) and the printed tees in the stacks
    ph.image('box_linen', textures.make_print('check', 2, [(226, 218, 204), (150, 160, 176), (196, 140, 120)]), tile=(0.25, 0.25),
             rough=0.85, normal_from='rough_linen')
    for base, pm in PRINTED.items():
        rk.MATS[rk.MATIDX[pm]][1:4] = rk.MATS[rk.MATIDX[base]][1:4]     # preview colour = the plain tee
        lin = np.array(rk.MATS[rk.MATIDX[base]][1:4], float)
        srgb = tuple(int(v) for v in 255 * np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055))
        ph.image(pm, textures.make_print(PRINT_KIND[base], 5, [srgb, (250, 250, 248), (60, 100, 160), (250, 205, 90)]),
                 tile=(0.14, 0.14), rough=0.9, sheen=0.4, normal_from='cotton_jersey')
    ph.texture('leather', 'brown_leather', tile=0.3, tint=rk.MATS[rk.MATIDX['leather']][1:4], detail=0.6)
    # book spines: one or two plain bands, never letters (bk_* also covers notebooks, which is fine)
    for k, nm in enumerate(sorted(n for n in rk.MATIDX if n.startswith('bk_'))):
        lin = np.array(rk.MATS[rk.MATIDX[nm]][1:4], float)
        srgb = tuple(int(v) for v in 255 * np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055))
        band = (250, 246, 236) if sum(srgb) < 450 else (70, 72, 80)
        ph.image(nm, textures.make_print('spine', k, [srgb, band]), tile=(0.3, 0.25), rough=0.7)
    # real plants instead of the procedural ones (the preview keeps the old ones)
    ph.model('dplant', 'potted_plant_04', at=(0.12, 2.92, 1.06), height=0.24, yaw=20, mode='replace')
    ph.model('bc_plant', 'potted_plant_01', at=(0.82, G.SW_ + 0.22, 1.24), height=0.30, yaw=-30, mode='replace')
    ph.model('nplant', 'potted_plant_04', at=(3.70, G.NY0 + 0.16, 1.90), height=0.24, yaw=70, mode='replace')
    # a few kit props riding existing pieces (they animate with them)
    y0 = G.SW_ + 0.02
    kp.jar('bc_toys', (0.46, y0 + 0.20, 1.24), 0.042, 0.15, 'candy')
    ph.model('mug', 'food_apple_01', at=(0.45, 2.56, 0.75), height=0.075, mode='ride')
    kp.boxed('dbox1', (0.12, 2.30, 1.38), (0.16, 0.06, 0.20), 'geo', 'pastel', 3, yaw=90)
    ph.credits(HERE)


def people():
    """The woman (dark hair, purple top) and the boy, as kit people on the same segments and timelines."""
    mom = fg.Person('mom', 'woman', look=dict(top=(124, 92, 158), bottom=(234, 232, 228), hair_style='long'))
    boy = fg.Person('boy', 'boy', look=dict(top=(96, 150, 196), bottom=(70, 80, 104), print='stripes'))
    return mom.build('stand', at=(2.0, 2.5, 0)), boy.build('stand', at=(2.6, 1.0, 0))
