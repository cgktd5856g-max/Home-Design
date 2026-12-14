# The Tree Is the Stair (short): report

**Delivered:** `out/tree_stair_short.mp4` (18.4 s, 460 frames at 25 fps, 720x1280, 22.2 MB), `out/tree_stair_short_sfx_only.mp4`, `out/tree_stair_still.jpg` (12.6 s), `rooms/tree_stair/final_metrics.txt`. No long cut (brief: short only).

## What was built
A white playroom-den. An 11-board Christmas tree sits on a steel pole: the boards land one by one, and the baubles and star ride in with them. Packed storage fills around it: a storage wall with gift drawers and 15 cubbies, a bench with drawers, a rug, and a loft den. A child walks in and reaches for the high loft without getting there. The boards twist 18° apart into a spiral stair, the child climbs it to the loft and sits, the lights come on (star, board bulbs, lamp, LED strip), and the stair untwists back into the tree for the loop. The accent is muted cranberry, and the colour comes from the filled storage.

## Shots (s)
S1 0-1.55 the tree builds · S2 1.75-3.40 rising up the tree, the star lands · S3 3.60-5.60 wide, the storage wall, bench and deck drop in · S4/S4b 5.75-7.60 cubbies, books, gift drawers · S5/S5b 7.75-9.55 the loft den, then the doorway · S6 9.65-10.60 the child reaches · S7 10.68-12.55 the twist into the stair · S8 12.70-15.35 the climb · S9 15.45-16.25 the lights come on · S10 16.35-18.40 the untwist back to the opening frame (loop).

## Final metrics (Blender encode)
dmed 12.6 · s10 0.77 · calm 0.6 · camera 9.04 · fb 0.4 · lum 184 (OFF, target 138-178; it is over the top of the range, not dark) · sat 0.17 · warm 24.7. No black patches.
Per-second brightness: 179 182 182 192 187 172 163 170 189 182 175 173 176 181 178 181 196 194 199 (all ≥163).

## Honest notes
- Gate scores reached their caps without hitting 8: plan critic 6/6, preview reviewer 6.5 ×3, Blender look reviewer 6.
- The preview's s10 was borderline (0.35). The final measured 0.77, as the Blender motion calibration predicted.
- Mean brightness 184 runs about 6 over the target, mostly from the lit ending (16-18 s at 194-199). Lowering the grade or exposure would fix it if wanted.
- qa.py ties the untwist clicks (17.15-17.75) to one detected motion at 17.15, so they read up to 0.6 s late. The sounds follow the per-board stagger, which the detector merges into one change. The lights-on sounds at 16.00-16.05 sit about 0.55 s after the detected change at 15.45 (the star comes on first).
- The child's head sits at the bottom edge in the twist shot (S7). The lights-on moment is subtle in daylight.
- Render time: started 07:08 and died at 215/460 frames when the worker restarted. Resumed 13:31 and finished 16:22 (about 35 s/frame at 16 samples). The encode and push finished at 16:28.

## Lessons for next time
- A worker restart kills a detached render. A resumable autopipe that skips the frames already on disk turns a restart into one command.
- Map preview colour to Blender with a per-channel quadratic fit to 4-5 Blender test stills (calib.npy) before grading. It made the graded preview a reliable stand-in.
- Blender motion metrics run 1.3-1.4x the preview's (s10 0.35 preview → 0.77 final). Don't over-fix a borderline preview s10.
- A radial-tread spiral stair reads best from the south-west at about 2.2 m high. From the east or south the treads fan at the lens.
- Frame the child's reach and wow beats with a pinhole projection search over camera positions (child, tree, loft all in frame) before probing. It is far faster than trial stills.
