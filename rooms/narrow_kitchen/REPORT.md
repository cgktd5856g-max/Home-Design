# N8 "Only 1.6 m Wide, But Look at This Kitchen": report

## Delivered (branch `claude/video-kitchen`)
- `out/narrow_kitchen_long.mp4`: 40.0 s, 1080x1920, 25 fps, original music and sound effects, crf 19, 37.9 MB.
- `out/narrow_kitchen_long_sfx_only.mp4`: the same cut with sound effects only, for a platform sound.
- `out/narrow_kitchen_still.jpg`: the still at 39.2 s.
- `rooms/narrow_kitchen/`:
  - `project.py`: the room.
  - `PLAN.md`: the plan, the as-built layout and the changes after review.
  - `final_metrics.txt`.
  - `CREDITS.md`: Poly Haven CC0 assets.
  - `progress/`: the animatic, the contact sheet and the Blender test stills.

## What was built
A galley kitchen 1.60 m wide and 4.00 m long, filmed from the doorway down its length to a north window.

**Left run**
- Sage lower fronts and an oak worktop.
- Sink, tap and a dark-glass hob.
- A white tile splashback.
- Wall cabinets with lift-up flaps.

**North run**
- A corner carousel and an appliance garage (kettle and toaster; the toast pops) under a window with a blind.

**Right wall** (0.35 m deep)
- A pull-out oak pegboard.
- Oak shelves.
- A fold-down table with a swing bracket.
- Two folding stools that hop off a hook.

**Storage reveals (10)**
1. The flaps over the sink.
2. The pull-out pantry tower.
3. The corner carousel.
4. Two toe-kick drawers.
5. The pegboard.
6. The appliance garage.
7. The spice pull-out.
8. The fold-down table and stools.
9. The packed shelves.
10. The closing cascade.

**The woman** (rear and 3/4 views, mid-distance) stretches her arms toward both walls in the hook, walks, cooks, folds the table down with her hands on its edge, and sits with a cup when the lights come on.

## Shot list (40.0 s)
| Time (s) | Station / move | What happens |
|---|---|---|
| 0.00-2.30 | Hook: doorway, push-in down the length | Frame 1: bare corridor, she stands mid-room, arms out, elbows bent, hands near both walls (rear view). 0.24 sink base slams in near the lens; drawer, hob, spice and filler bases, north run; she lowers her arms and walks to the window end |
| 2.50-4.40 | Left run from the south-east, glide | Oak worktop, sink, tap, hob, sage tiles ripple up |
| 4.60-6.60 | Right wall from the south-west, glide | Oak shelves, folded table panel, dishes, jars, books, plant, stools on hooks |
| 6.80-8.80 | Down the aisle to the window, tighter lens | Blind runs down (striped sun), sill plant, appliance garage housing, fruit bowl |
| 9.00-10.20 | High from the door | Wall cabinets slide in; tall units slide in from the doorway; the flaps over the sink lift on packed plates and glasses and drop |
| 10.40-13.20 | 1 Pantry tower, two angles | Click, rumble: the tower rolls out into the aisle, six packed shelves both sides; rolls back |
| 13.40-16.20 | 2 Corner carousel, high near-overhead | Door swings, two trays slide out of the blind corner and swing round, packed pots and jars |
| 16.40-18.80 | 3 Toe-kick drawers, floor level | Click-click: two plinth drawers slide out with baking trays and boards |
| 19.00-21.20 | 4 Pegboard, from the north | The pegboard pulls out of its slot: utensils, pans, mitts |
| 21.40-23.60 | 5 Appliance garage | The lift-up door rises (hiss) on a kettle and toaster |
| 23.80-26.60 | 6 Hob + spice pull-out, two angles | She cooks; she pulls the spice rack out beside the hob (three packed tiers) |
| 26.80-30.80 | 7 Fold-down table, two angles | She folds the table down from the wall, its leg swings down; the stools hop off the hooks, unfold, land |
| 31.00-33.60 | She sits with a cup, from the north, 3/4 at mid-distance | Mug lands; lights on (under-cabinet strip, pendant) |
| 33.80-37.20 | Cascade, high down the aisle | Carousel, garage and spice rack close |
| 37.40-40.00 | Final wide from the window end, looking south (hard cut) | The whole tidy kitchen, her small and complete at the table (coordinator note; the loop back to frame 1 is dropped) |

## Final metrics (`final_metrics.txt`)
```
grade 1.40,0.02,1.0
out/narrow_kitchen_long.mp4
  ok  dmed     8.2  target 7.5-       motion: median change per 0.2 s (hits 8.4, flops 5.1)
  ok  s10     0.41  target 0.39-      share of 0.2 s steps with a clear change (hits 0.43, flops 0.35)
  OFF calm     2.4  target -1.8       longest near-still stretch in seconds (hits 1.4, flops 2.6)
  ok  camera   8.24  target 1.8-       camera movement: change in the quietest tiles per 0.4 s (hits 2.9, flops 1.0)
  OFF fb       0.8  target -0.4       first clear movement in seconds
  ok  lum      161  target 138-178    mean brightness 0-255 (hits 10th-90th percentile)
  ok  sat     0.23  target 0.17-0.38  mean saturation (hits 10th-90th percentile; flops run warmer and more saturated)
  ok  warm    36.1  target 22-57      mean red minus blue (hits 10th-90th percentile; above 60: cream or orange cast)
  ok  len     40.0  target 34-46      seconds, for the long cut (hits 25th-75th percentile; the 15 s cut is a separate test)
brightness per second: 0:189 1:184 2:185 3:180 4:180 5:176 6:169 7:168 8:168 9:166 10:170 11:159 12:152 13:153 14:148 15:138 16:146 17:166 18:167 19:163 20:165 21:157 22:152 23:155 24:156 25:153 26:156 27:153 28:153 29:149 30:148 31:148 32:149 33:155 34:174 35:176 36:169 37:158 38:152 39:153
min 137.8 at 15 s; seconds under 140: [15]
black-patch check: max share of luma<12 pixels 0.87 % at frame 541 ; frames over 0.5%: 23
cup           31.25   31.244       -6 ms
lights        32.55   32.541       -9 ms
w_sip         32.70   32.541     -159 ms
c_spice       34.45   34.442       -8 ms
c_trays       35.10   35.055      -45 ms
c_ccd         35.42   35.415       -5 ms
c_gar         36.05   36.043       -7 ms
final         37.50   37.495       -5 ms
-rw-r--r-- 1 root root 37878708 Dec 28 10:56 out/narrow_kitchen_long.mp4
-rw-r--r-- 1 root root 37812783 Dec 28 10:57 out/narrow_kitchen_long_sfx_only.mp4
```
**Render**
- Blender Cycles at 720x1280: 16 samples, adaptive 0.04, bounces 4/2/2, encoded at 1080x1920.
- 1,000 frames in 10 h 07 min (about 36 s a frame), from 00:39 to 10:46 UTC; the encode and metrics finished at 10:59.
- No frame was flagged for a re-render; the grade gamma was 1.0.

## Honest notes
- **Two metrics miss their target.**
  - fb is 0.8 s against 0.4. The camera push-in starts at frame 1, and the sink base lands near the lens at 0.24 s. However, the base comes in at the edge of a pale frame, so the grey-luma grid scores the first clear change at 0.8 s. A louder first landing, for example a dark object across the centre, would fix this next time.
  - calm is 2.4 s against 1.8: one near-still stretch, likely the seated cup shot or the final wide drift.
- **Brightness.** Second 15 (the overhead carousel shot) averages 137.8, just under the 140 floor. Every other second is 146-189, and the mean is 161.
- **Dark-patch check.** The worst frame has 0.87% near-black pixels (frame 541, the toe-kick shot at floor level); 23 frames are above 0.5%. These are the shadows under the plinth, not crushed blacks.
- **Review gates.**
  - Gate 1 (preview): 6, then 7, out of 10.
  - Gate 2 (Blender stills): 6 out of 10.
  - All the main fixes were applied, and the coordinator's last list (hook arms, hands on the table edge, cameras pulled back, landings 0.2-0.3 s apart) is in the final. Nobody re-scored the final render.
- **No loop.** As the coordinator asked, the final wide is shot from the window end, so the loop back to frame 1 was dropped.
- **Preview fb is misleading.** The washed-out preview reported fb 4.6 s while Blender showed movement at 0.2 s. Judge fb from a low-res Blender window, not from the preview.

## Lessons for next time
- Calibrated code previews hide the hook's first movement. Render 0-2 s in Blender at 270x480 (about 4 s a frame) to check fb before the final.
- For fb at 0.4 s or earlier, the first landing must contrast strongly with the centre of the frame, not sit at its edge. Pale-on-pale at the edge scores late.
- Overhead shots into a blind corner lose about 15 luma. Give that shot its own fill light or a higher camera exposure from the start.
- A 2-hour background waiter needs about 5 re-arms over a 10-hour render. Check the frame count on each wake to keep the ETA honest.
