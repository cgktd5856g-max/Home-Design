# Kitchen, the Wall Breaks Open (long): report

## What was built
A 50.0 s, 1080x1920 replica of the reference channel's #1 Short, following `production/plans/R1_kitchen_wall_break.md`.
It is a white-shelled kitchen, 3.6 x 4.4 x 2.7 m:
- warm-white uppers and tall units, walnut lowers, sage subway tile and a grey and white checker floor;
- a west window and an island with wine cubbies and a fold-out table.

The video opens on the east wall breaking open: Voronoi plaster chunks fall with physics, with cracks and debris. From
there, the camera tours each storage zone as it opens and fills:
- the fridge column (an above-fridge flap and baskets, then the fridge itself);
- the pantry pull-out;
- the appliance garage (a lift-up flap, then two drawers);
- the hob corner (utensil rail and hood light);
- the deep drawers and spice drawer;
- the toe-kick step drawer and an upper cabinet. A soft-pink stand-in woman steps up on the drawer to take a bowl from
  the upper;
- the bottle pull-out and the plate rack;
- the wine cubbies;
- the fold-out table, which the woman sets with a fruit bowl;
- a high final wide that loops.

There is no on-screen text. The music and sounds are original. They come from `pipeline/music.py`, plus one new kind,
`kw_crack`; no existing names were changed.

## Shot list (final times)
Each zone after the fridge gets two angles: an "a" angle (75° lens), then, after a 0.18 s swing, a "b" angle that is
higher, looks down and uses a tighter 62° lens.

| Time (s) | Zone | What happens |
|---|---|---|
| 0.0–4.1 | Hook | The wall cracks from frame 0, five chunks pop at 0.08 s, the rest fall from 0.72 s, push-in, chime at 3.0 |
| 4.15–8.35 | Fridge (FRa, FRb) | Flap 4.30, baskets 4.6–5.6, fridge door 6.35, food from 6.70 |
| 8.7–11.6 | Pantry (a/b) | Pull-out 8.70, fills from 9.00 |
| 12.1–17.3 | Appliance garage (AP1, AP2) | Microwave 12.15, flap 12.50, rice cooker, kettle and toaster, drawers 15.05 and 16.20 |
| 17.5–20.8 | Hob corner (a/b) | Hood light 17.95, utensil rail, pot, pan, jars, plant |
| 21.1–28.0 | Deep drawers and spices (HB, SP) | Three drawers 21.15–26.6, spices from 25.20, all close by 27.9 |
| 28.4–32.3 | Step drawer and upper cabinet (WOW, side-on) | Woman walks in, toe-kick step opens 29.3, steps up 30.0, upper door 30.5, takes the bowl 31.1, steps down 31.7 |
| 33.1–35.7 | Bottle pull-out (a/b) | Pull-out 33.25, bottles from 33.55 |
| 36.2–38.8 | Plate rack (a/b) | Rack 36.30, plates 36.60, cups 37.62 |
| 39.0–42.9 | Wine cubbies (a/b) | Wine from 39.30 |
| 43.0–47.5 | Table (TB) | Table slides out 43.20, legs 43.85, chairs, woman places the fruit bowl 45.70, fruit from 45.95 |
| 47.5–50.0 | Final wide (FW) | A high wide that loops |

## Final metrics (`final_metrics.txt`, on the final mp4)

| Metric | Final | Target | Status |
|---|---|---|---|
| Motion (dmed) | 7.3 | 7.5 or more | Off; the coordinator asked for 7.0 or more |
| Clear changes (s10) | 0.35 | 0.39 or more | Off; the coordinator asked for 0.30 or more |
| Longest still (calm) | 1.2 s | 1.8 s or less | ok |
| Camera movement | 5.31 | 1.8 or more | ok |
| First movement (fb) | 0.2 s | 0.4 s or less | ok |
| Brightness (lum) | 179 | 138–178 | Off by 1 |
| Saturation | 0.17 | 0.17–0.38 | ok |
| Warmth | 24.2 | 22–57 | ok |
| Length | 50.0 s | 34–46 s | Off, but the brief set 48–52 s |

- **Darkest second:** 146, at 41 s. Every second is 140 or above.
- **Black-patch check:** 0 frames flagged (largest share 0.28%), and no frames were re-rendered.
- **Audio sync:** the hits land within 7 ms of their events.
- **Files:**
  - `out/kitchen_wall_break_long.mp4`: 27.9 MB
  - `out/kitchen_wall_break_long_sfx_only.mp4`: 27.8 MB
  - `out/kitchen_wall_break_still.jpg`

## Render
- Blender Cycles at 720x1280, scaled to 1080x1920 at encode:
  - 16 samples, adaptive threshold 0.04, bounces 4,2,2, no bevel;
  - AgX look, exposure -0.42, graded 1.35,0.02.
- About 25.5 s a frame, roughly 9 h for 1,250 frames on CPU.
- A container restart at frame 367 stopped the render. `autopipe.sh` resumed from the finished frames, and no frames
  were lost.
- Encoding both cuts took about 11 min.

## Honest notes
- Motion was the hardest target. It went from 3.6 on the first preview to 6.1 on the last, and lands at 7.3 in Blender.
  That is above the coordinator's 7.0 but below the 7.5 target. Clear changes reach 0.35 against 0.39.
- Review gates 1 and 2 each scored 6/10. One round of fixes was done after each.
- The brightness mean is 179, one point over the 178 ceiling, because of the bright fridge and pantry seconds (198–208).
  The darkest stretch is 146–159, during the wine cubbies.
- The woman is a soft-pink mannequin stand-in. That was the coordinator's ask, so she has no face and no clothing detail.
- `PLAN.md`'s shot list predates the two-angle split and the retimed step-drawer and upper-cabinet beat. The table
  above is the current one.

## Lessons for next time
- A white shell keeps motion low: big white doors that fill the frame barely change frame to frame. Tighter lenses on
  the storage zones, two angles per zone (the second higher, looking down and tighter) and short 0.18 s swings between
  them raised clear changes from 0.17 to 0.28 in preview.
- Blender scores higher on motion than the code preview, by about 1.1 to 1.2 times (6.1 in preview, 7.3 in Blender).
  Budget for that instead of over-tuning the preview.
- A preview calibrated with a per-channel quadratic fit from 5 Blender stills predicts the final brightness within a
  few points. Recalibrate after any exposure change.
- An exterior "skin" box around the room covers window openings and renders them black. Split it around each window.
- The Voronoi wall needs scipy, which isn't in `/root/bpyenv` by default. Install it there before the Blender test.
- A container restart can kill a detached render. Keep the render script resumable: it skips finished frames, so
  restarting it loses only the frame in progress.
