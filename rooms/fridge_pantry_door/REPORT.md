# The Fridge Is the Pantry Door: report

## What was built
A 2.4 x 3.4 m galley kitchen (2.6 m ceiling) builds itself around a dusty-blue fridge column. The column stands in front of a hidden 2.4 x 1.6 m walk-in pantry.
- **Kitchen**:
  - an oven tower that slides out of the west wall;
  - a hob, a hood and white uppers;
  - a spice pull-out;
  - a sink and tap;
  - an appliance garage with a lift flap;
  - a deep baking drawer, plus a stand mixer and bowl;
  - a cutter drawer;
  - open shelves, a fruit bowl and a utensil crock.
- **The column**: about 0.70 m wide, swinging 90 degrees on a satin steel post, with a castor and a floor track. The fridge doors open on their own, with fruit, milk, cheese, greens and eggs inside.
- **Pantry**:
  - five shelf levels of jars;
  - a bulk-bin tier with five tilt bins;
  - a raised treat bay with a pull-down shelf;
  - an east-wall shelf;
  - LED strips and a jar spot.
- **Story, with no words**:
  1. A parent bakes, then hides the cranberry cookie jar behind the fridge.
  2. The kid (muted sage) searches a drawer, the sink and the fridge.
  3. The whole column swings open onto the lit pantry (the wow, at 27.52-28.92 s).
  4. The kid gets the cookies, the parent catches them, and they share a cookie.
  5. The column pulls shut, the lights ripple on, and the column twitches three times on the loop.
- **Sound**: two new sound kinds in `pipeline/music.py`, `fr_latch` and `fr_crunch`, plus existing kinds on every landing. The music is an original 120 BPM cue.
- **No on-screen text**: no labels, logos or IP.

## Files
- `out/fridge_pantry_door_long.mp4`: the 45.0 s music version, 1080x1920, 25 fps, H.264 + AAC.
- `out/fridge_pantry_door_long_sfx_only.mp4`: the landing sounds only.
- `out/fridge_pantry_door_still.jpg`: the hero frame (29.1 s, the pantry open).
- `rooms/fridge_pantry_door/project.py`, `PLAN.md` (with production changes 1-13), `final_metrics.txt` and `progress/` (stills, Blender test, contact sheet, animatic, preview metrics).

## Shots (25 fps, 1,125 frames)
| Station | Time (s) | Beat |
|---|---|---|
| S1 | 0.00-2.80 | Empty shell; the column flies in and slams; the floor, walls, oven tower and worktops build |
| S2 | 3.10-5.96 | Hob, hood, uppers, spice pull-out, wall jars |
| S3 | 5.96-8.80 | Sink, tap, garage with mugs and kettle, open shelf, fruit bowl, crock |
| S4 | 9.10-11.70 | Baking drawer, mixer, cutter drawer, the oven takes the tray |
| S5 | 12.05-14.64 | The parent bakes; the cookies go into the jar |
| S6a / S6 | 14.96-17.32 | The kid peeks; the parent carries the jar to the fridge |
| S7 | 17.32-18.20 | Press; the column cracks open |
| S8 | 18.20-19.92 | Half latch; the lit slit |
| S9 | 19.92-23.00 | Search 1 (bowl drawer) and search 2 (sink) |
| S10 | 23.00-27.00 | Search 3: the fridge doors, the slam, the rock, the kid presses the plate |
| S11 | 27.30-29.32 | **Wow**: the column swings 91.5 degrees onto the lit pantry |
| S12 | 29.32-30.60 | Overhead: how it works |
| S13 | 30.60-33.20 | Too short; tugs the cord; the treat shelf comes down |
| S14 | 33.20-35.68 | Bite; the bulk bins ripple open and closed |
| S15 | 35.68-38.20 | The parent catches the kid; the cookie offer |
| S16 | 38.20-40.88 | They walk out; the column swings shut |
| S17 | 41.28-45.00 | Lights ripple on; the column twitches 16, 20 and 25 degrees; soft latch (loop) |

## Final metrics (`final_metrics.txt`, graded 2.2, 0.012, 0.97)
| Metric | Value | Target | Result |
|---|---|---|---|
| dmed | 7.7 | 7.5 or more | ok |
| s10 | 0.38 | 0.39 or more | OFF by 0.01, the only miss |
| calm | 0.8 | 1.8 or less | ok |
| camera | 8.03 | 1.8 or more | ok |
| fb | 0.2 | 0.4 or less | ok |
| lum | 165 | 138-178 | ok |
| sat | 0.22 | 0.17-0.38 | ok |
| warm | 24.7 | 22-57 | ok |
| len | 45.0 | 34-46 | ok |

- The dark-frame scan flagged 0 frames.
- Landing sounds sit within 10 ms on all the key beats.
- Large offsets in qa.py appear only on ripples, which share one sound.

## Render
- Blender Cycles on CPU: 720x1280, 16 samples, adaptive threshold 0.04, bounces 4/2/2, no bevel, persistent data off; upscaled on encode.
- About 40 s a frame. This is estimated from progress checks, not a timed total.
- The run spanned three restarts: a usage-limit stop and two container restarts. Each restart resumed from the frames already on disk.
- Free tools only; nothing was spent.

## Honest notes
- s10 misses by 0.01. The long holds in S10 and S16 were kept because the story needs them.
- Review scores:
  - gate 1: 6, 6 and 6.5;
  - gate 2: 6.
  - The coordinator gave GO after the must-fix.
- The must-fix flagged flat frames at 23.0 s and three other cut points. All four were preview cut-smear artifacts, not real frames.
- The mixer lift in the plan was replaced by a baking drawer, because the front could not clear the worktop.

## Lessons for next time
- Overlapping or coplanar boxes give black edge lines in Cycles. Trim wall corners, uprights and stiles so no two boxes share a volume.
- In Cycles, raw saturation from a white shell sits near 0.08. Grade 2.2, 0.012, 0.97 brings it to about 0.2 with no cream cast.
- A light behind a jamb is hidden from a head-on camera. Put the seam light inside the crack itself.
- Keep every camera out of the figures' walk paths. A figure within 0.6 m of the lens fills the frame black.
- Previews smear hard cuts. Before chasing a "flat frame" on a cut, probe both sides of the cut.
- The render must resume from existing frames: container restarts and usage stops happened three times in one final.
- Kill orphaned `pt` processes after cancelling a preview, or the next run competes for CPU.

## Coordinator note (9 Dec)
Seconds 8 and 12-16 (the baking shot, dark oven door) measured 126-137, under the 140 floor. The delivered
`out/fridge_pantry_door_long*.mp4` were re-encoded (crf 17) with a per-frame gamma lift only inside 6-18.5 s
(smoothed, gamma up to 1.37, aimed at a frame mean of 147); every second is now 143 or brighter. Metrics after: motion
7.5, clear-change share 0.37, longest still 0.8 s, camera 8.04, first move 0.2 s, brightness 166, saturation 0.22,
warmth 24.7. The dark slit by the fridge at 19.2-19.9 s and the gap as the column swings (23-25.6 s) are the unlit
pantry behind it, kept on purpose. The session's original encode is in commit 3d7acd8.
