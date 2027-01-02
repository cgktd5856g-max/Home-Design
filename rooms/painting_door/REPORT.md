# REPORT: How a Painting Becomes a Secret Door (painting_door, long)

## What was built
A narrated 40 s vertical explainer (1080x1920, 25 fps), rendered in Blender Cycles from `project.py`. A landing with an original abstract landscape painting (`paint_art.py`) that is really a door: x-ray views show the wall pocket, the two hinges and the push latch; she half-kneels and presses it open; a top-down section shows it closing flush; the stair behind drops in tread by tread; then the attic builds (floor, pale insulation, plaster, roof window) and fills with storage (a west drawer bank, east and north cubby units, a window seat with drawers, a desk). The ridge lights come on, she reads on the window seat, and the camera pulls back out as the painting swings shut, ending on a wide cutaway that loops to the hook.

Outputs (pushed): `out/painting_door_long.mp4` (voice + music + sfx, 31 MB), `out/painting_door_long_voice_sfx.mp4` (voice + sfx, 31 MB), `out/painting_door_still.jpg` (38.9 s).

## Shot list (seconds; a hard cut with a 'cut' whoosh at every boundary; after 3 gate-1 rounds and gate 2)
| # | Time | Voice | Shot | What happens |
|---|---|---|---|---|
| 0 | 0.00-2.88 | 1 | hook: keyed fly-through | frame 0: the painting big at the lens, swinging open from 40 deg, the lit stair in the gap; push through, up the stair, turn into the finished attic |
| 1 | 2.88-4.50 | 2 | low slide past the rug to the console | rewind: plain landing; rug, plant, console, lamp, vase, apples, print land |
| 2 | 4.50-6.62 | 2 | push in past the plant | an ordinary picture; the picture light lands and clicks on |
| 3 | 6.62-8.00 | 3 | orbit front | the wall's front skin fades: a pocket; the door-leaf outline glows |
| 4 | 8.00-10.83 | 3 | close orbit + crane down the pocket | two blue hinges (plates, knuckles, screws) glow and pulse in turn; a 22 deg test swing |
| 5 | 10.83-12.40 | 4 | mid shot, 3/4 rear | she half-kneels and presses the lower corner (click); latch pocket, pale-blue pulse (ding) |
| 6 | 12.40-13.75 | 4 | high wide | the painting swings open |
| 7 | 13.75-14.68 | 4 | low push at the doorway | the empty shaft behind |
| 8 | 14.68-16.50 | 5 | top-down section at 1.25 m | it closes flush; a blue line traces the hidden gap (click, ding) |
| 9 | 16.50-18.14 | 5 | raking crane up the frame edge | the thick frame stands proud of the wall: no edge |
| 10 | 18.14-20.40 | 6 | elevated side section, push in | money shot: stringers, then 13 treads drop in 0.15 s apart (rising thuds) |
| 11 | 20.40-21.48 | 6 | rear view through the doorway | she climbs, left hand on the rail |
| 12 | 21.48-22.95 | 7 | attic cut-block from the south | floorboards slide in over bare joists (clunk x5) |
| 13 | 22.95-24.25 | 7 | under the east slope | pale insulation batts pop in between the rafters |
| 14 | 24.25-25.15 | 7 | along the ridge | the plaster fades in white |
| 15 | 25.15-26.20 | 7 | up at the east slope | the roof window lands with sun (thud, ding) |
| 16 | 26.20-27.40 | 8 | above the west knee wall | the drawer bank lands; drawers slide out packed with rolls, printed stacks, boxes |
| 17 | 27.40-28.60 | 8 | east, south | cubbies land and fill (pops) |
| 18 | 28.60-30.02 | 8 | east aisle, north | the long cubby unit lands and fills |
| 19 | 30.02-31.20 | 9 | window seat | seat, its two drawers slide out packed, blue cushion, pillows, throw, rug, pouf |
| 20 | 31.20-32.30 | 9 | desk | desk, stool, caddy, plant, lamps |
| 21 | 32.30-33.88 | 9 | wide from the north end | the ridge strips click on (click, ding); music mute 33.63-33.88 |
| 22 | 33.88-35.45 | 10 | 3/4 from the south | hit: she sits reading on the window seat |
| 23 | 35.45-37.45 | 10 | pull back from the stair foot | out through the doorway; the painting swings shut (clunk 37.10) |
| 24 | 37.45-40.00 | - | exterior cutaway, orbit to square-on | the landing with the painting, the attic above |


## Final metrics (`final_metrics.txt`, on `out/painting_door_long.mp4`, after the 35 s fix)
dmed 8.0 ok, **s10 0.34 OFF** (target 0.39), calm 0.8 ok, camera 7.42 ok, fb 0.2 ok, lum 171 ok, sat 0.18 ok, warm 28.9 ok, len 40.0 ok.
Per-second brightness 145-195; **min second 145 at 2 s**. Black frames flagged: 0. Frames with luma<12 over 0.5%: 0. QA: 1080x1920 h264 25 fps, AAC 44.1 kHz, 40.000 s; sound landings mostly within 10 ms.

35 s fix (encode only, no re-render; applied to both cuts): a time-ramped gamma lift, `eq=gamma` with eval=frame and 0.4 s ramps. 1.18 over 33.8-36.2 s (second 35: 135 to 150), 1.08 over 26.8-31.5 s (142-148 to 148-158), and 1.05 over 1.8-3.0 s (second 2: 142 to 145). The expression is in `.render/painting_door/work/lift_expr.txt`.

## Render time
Blender Cycles, 720x1280 then upscaled, 16 samples, adaptive 0.04: 1000 frames from 16:43 UTC 1 Jan to 06:57 UTC 2 Jan (14 h 13 min, about 51 s a frame); encode, metrics and push 14 min more. No re-renders needed.

## Honest notes
- Gate scores: gate 1 was 5, 6, then 6.5 (3 rounds, the cap); gate 2 was 6.5. Both were below the target of 8. Their fixes, and the coordinator's 4 fixes, were applied and checked in Blender stills, but nobody re-scored them.
- s10 is 0.34 against 0.39. The code preview had 0.45; the final has less per-step change, probably from the darker grade and motion blur. dmed, calm and camera all pass.
- The first encode came out at lum 179, so the pipeline's global curves darken ran and pushed second 35 to 135. It was fixed afterwards with the encode-only ramped lift above; every second is now 145 or more.
- Narration lines were added (9: window seat, desk, lights; the last line was pinned at 33.88) so the voice covers the whole build.
- The top-down section (shot 8) is still the hardest shot to read at a glance.

## Lessons for next time
- A ceiling board coplanar with, and overlapping, another board renders fully black in Cycles. Keep one.
- In the rect light record, index 17 is "always". Setting 18 gives probe speckle.
- Overlapping folded stacks inside drawers render as black bars. Use one fill helper that never overlaps.
- Full-height walls cut by a top-down camera render as black slabs. Hide them and cap the cut at the section height.
- A code-preview attic reads darker and more orange than Blender. Judge the attic look in Blender stills.
- A Blender final runs about 0.08 lower on s10 than the code preview. Aim the preview at 0.47 or more.
- The global "curves darken" at lum over 178 can push the darkest second under 140. Check the min second after it runs. To fix it, use a ramped `eq=gamma='<expr in t>':eval=frame` pass on the mp4, which takes about a minute per cut and needs no re-render.
