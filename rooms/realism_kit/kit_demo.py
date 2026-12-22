"""Realism kit demo: the four people, the props and a few Poly Haven assets in a small white room (look development).

    /root/bpyenv/bin/python pipeline/blender_render.py rooms/realism_kit/kit_demo.py .render/realkit/demo \
        --size 540x960 --samples 16 --adaptive 0.04 --bounces 4,2,2 --nobevel --test 0.0,0.7,1.2
Time 0: the people; 0.5: close on two heads; 1: the props shelves. No animation.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
import roomkit as rk
from roomkit import T, rect_light
from animkit import Timeline
import figure as fg
import kitprops as kp
import polyhaven as ph

FPS = 25
DUR = 2.0
W, D, H = 4.0, 4.0, 2.7


def build():
    rk.mat('wall', col=rk.srgb(244, 244, 242), rough=0.9)
    rk.mat('floor', col=rk.srgb(214, 190, 158), rough=0.5)
    rk.mat('shelf', col=rk.srgb(214, 184, 146), rough=0.5)
    rk.mat('stool', col=rk.srgb(214, 184, 146), rough=0.5)
    ph.texture('floor', 'laminate_floor_02', tint=rk.srgb(214, 190, 158), tint_amount=0.6)
    ph.texture('shelf', 'oak_veneer_01', tile=0.8, tint=rk.srgb(214, 184, 146), tint_amount=0.7)
    ph.texture('wall', 'white_plaster_02', tile=1.5, tint=rk.srgb(244, 244, 242), normal=0.3, detail=0.25)
    rk.add('room', rk.box(0, 0, -0.05, W, D, 0.0), 'floor')
    rk.add('room', rk.box(-0.1, D, 0, W, D + 0.1, H), 'wall')
    rk.add('room', rk.box(-0.1, 0, 0, 0.0, D, H), 'wall')
    # people
    fg.figure('woman', 'woman', pose='stand', at=(1.2, 2.6, 170))
    fg.figure('man', 'man', pose=fg.walk_pose(0.2), at=(1.75, 2.75, 195))
    rk.add('stool', rk.box(2.25, 2.55, 0.0, 2.65, 2.95, 0.45), 'stool')
    fg.figure('girl', 'girl', pose='sit', at=(2.45, 2.75, 190), seat=0.45)
    fg.figure('boy', 'boy', pose='wave', at=(3.0, 2.6, 195))
    # props on two shelves against the west wall at y 0.6..2.0 (seen at t = 1)
    for z in (0.9, 1.3):
        rk.add('shelf', rk.box(0.0, 0.5, z - 0.025, 0.32, 2.1, z), 'shelf')
    rng = np.random.default_rng(4)
    kp.books('books', 0.02, 0.55, 1.3, 16, rng, along='y', depth=0.22)
    for k, (pr, pal) in enumerate((('confetti', 'snack'), ('waves', 'berry'), ('geo', 'fresh'))):
        kp.packet('snacks', (0.16, 1.15 + 0.17 * k, 1.3), (0.15, 0.06, 0.22), pr, pal, k, yaw=90)
    kp.boxed('goods', (0.14, 0.6, 0.9), (0.09, 0.12, 0.18), 'stripes', 'navy', 1, yaw=90)
    kp.boxed('goods', (0.14, 0.74, 0.9), (0.07, 0.12, 0.16), 'dots', 'kids', 2, yaw=90)
    kp.can('goods', (0.14, 0.9, 0.9), print_='waves', palette='fresh', seed=4)
    for k, fill in enumerate(('pasta', 'beans', 'candy')):
        kp.jar('jars', (0.15, 1.05 + 0.11 * k, 0.9), 0.042, 0.15, fill)
    kp.folded('clothes', 0.16, 1.62, 0.9, (0.26, 0.30, 0.035), [(222, 104, 84), (60, 90, 140), (240, 238, 232), (124, 92, 158)], 6, rng, axis='y')
    kp.folded('clothes', 0.16, 1.92, 0.9, (0.26, 0.24, 0.03), [(250, 206, 96), (110, 136, 176)], 5, rng, axis='y', prints=['stripes', None])
    rk.mat('rail', col=rk.srgb(200, 202, 206), rough=0.3, f0=0.04)
    rk.add('rail', rk.tube([(0.25, 0.4, 2.0), (0.25, 2.2, 2.0)], 0.012, 10), 'rail')
    for k, (col, pr) in enumerate((((124, 92, 158), None), ((240, 238, 232), 'motif'), ((90, 140, 140), 'stripes'))):
        kp.tee(f'tee{k}', 0.20, 0.75 + 0.55 * k, 2.0, col, axis='y', print_=pr, seed=k)
    ph.model('plant', 'potted_plant_04', at=(3.4, 3.5, 0.0), height=0.9)
    ph.model('fruit', 'food_apple_01', at=(0.16, 0.62, 1.3), height=0.07)
    rk.add('clock', rk.box(-2, -2, -2, -1.99, -1.99, -1.99), 'wall')
    ph.credits(HERE)


def timeline():
    tl = Timeline(rk, FPS)
    tl.custom('clock', lambda t: (T(t, 0, 0), False))
    return tl


def camera(t):
    if t < 0.5:
        return dict(pos=(2.1, -0.9, 1.1), yaw=0.0, pitch=-2.0, vfov=62.0)        # the four people
    if t < 1.0:
        return dict(pos=(1.45, 1.35, 1.45), yaw=0.0, pitch=-4.0, vfov=45.0)       # close on the adults' heads
    return dict(pos=(2.2, 1.3, 1.25), yaw=-90.0, pitch=-4.0, vfov=62.0)          # the props shelves


def lights(m4, vis):
    return [rect_light((0.5, 0.2, H - 0.01), (3.0, 0, 0), (0, 3.0, 0), (3.0, 3.0, 3.0)),          # ceiling panel (-z)
            rect_light((0.2, 0.05, 0.3), (3.6, 0, 0), (0, 0, 2.2), (2.2, 2.2, 2.2))]               # front fill (+y)


BLENDER = dict(exposure=-0.2, sun=dict(strength=3.0, color=(1.0, 0.96, 0.9), dir=(0.5, 0.7, -0.5), angle=2.0), world=0.6)
