# The 8 m² Kids' Room (R5): report

## What was built
A 46.0 s vertical (1080x1920 encode of a 720x1280 Cycles render, 25 fps) replica of the reference's layout, built from
scratch. It is a 2.6 x 3.1 m room with a white shell, light oak and a sage scalloped cornice. The pieces:
- a platform bed with three filled drawers and a drawer step;
- headboard cubbies;
- a floating desk under a window with blinds;
- a bookshelf tower;
- a two-door wardrobe whose second door is a chalkboard;
- a cloud rug that unrolls.

A girl in a purple top, with a ponytail and a fringe, walks in, sits at the desk and draws a sun, a flower and a house
on the chalkboard door. She steps back as it opens and returns to the desk. All sound is synthesised in `music.py`.
One new sound, `kr_chalk`, was added under a new name, and no existing names changed.

Files:
- `out/kids_room_8m2_long.mp4`
- `out/kids_room_8m2_long_sfx_only.mp4`
- `out/kids_room_8m2_still.jpg`
- `rooms/kids_room_8m2/final_metrics.txt`

## Shot list (final 46 s clock)
| Time (s) | Shot |
|---|---|
| 0.0–2.2 | Hook: empty room with the cornice; the bed frame slams down, deck boards, drawer A |
| 2.5–4.4 | Low aisle: the bed builds out, drawers B and C |
| 4.6–7.4 | Mattress and bedding land, pillows |
| 7.6–9.6 | The drawer step slides out and back |
| 9.8–14.8 | Headboard cubbies fill: cubes, duck, elephant, toys |
| 14.9–18.9 | Desk, window, blinds, lamp, plant and desk props; tower and books |
| 19.1–22.7 | The girl walks in and sits at the desk |
| 22.9–25.0 | She gets up and walks to the wardrobe; the doors land shut |
| 25.2–28.5 | She draws a sun, a flower and a house on the chalkboard door |
| 28.6–31.2 | She steps back, hops, and the chalkboard door opens: 13 tees, stacks, bins |
| 31.4–36.9 | Drawers A, B and C open packed edge to edge and close |
| 37.0–40.2 | The white wardrobe door opens on stacked shelves, shoes and a box, then shuts |
| 40.4–43.7 | The rug unrolls, the pouf lands, the lights come on |
| 43.7–46.0 | Eye-level final wide down the room with a slow push-in (loops to the hook) |

## Final metrics (`final_metrics.txt`)
dmed 7.4 (target 7.5), s10 0.34 (0.39), calm 1.0, camera 5.72, fb 0.2, lum 173, sat 0.25, warm 37.4, len 46.0.
Seven of nine pass. Motion is just under target, and the share of clear changes misses by 0.05. The darkest second
has a mean brightness of 151. There are no black frames. Frames 326–365 have up to 1.4% very dark pixels; they are
the thin shadow gaps between cubbies, checked by eye, and not a fault.

## Render time
- Blender Cycles at 720x1280, 16 samples (adaptive 0.04), 1,150 frames.
- Started 22 Dec 09:33 UTC; frames finished 23 Dec 02:59 UTC, about 17.4 hours.
- Frames took about 56 s each. After a container restart at frame 1,045, the new host took about 35 s.
- autopipe resumed from the frames on disk with no loss.
- The scan found 0 black frames; encoding and metrics took 12 minutes.

## Honest notes
- Review gate 1 scored 6, 6.5 and 6 over its three rounds, short of the 8 aim. Gate 2 scored 6. Fixes were applied
  after each.
- The coordinator's five fixes were applied straight into the final without a new preview, as asked:
  - the eye-level final wide;
  - the cornice in the hook;
  - packed storage;
  - the 46 s pace;
  - the ponytail and fringe.

  So `progress/animatic.mp4` shows the older 50 s cut.
- The length is 46.0 s, against the brief's 48–52 s. The coordinator approved the trim.
- autopipe took its still at 49.4 s, past the end of the 46 s cut, so the scripted commit failed. I made the still
  at 45.4 s and committed it by hand.
- The two mp4 files are about 60 MB each, over GitHub's 50 MB recommendation, though under the hard limit.

## Lessons for next time
- Derive autopipe's still time from DUR, not a literal. A time-warp trim broke the still and with it the scripted commit.
- A time warp works: wrap each anim fn with `f(warp(t))` and move event times with `unwarp`. It speeds slow sections
  by 1.1–1.5x with sounds still on their landings and no re-authoring.
- Blender motion measured 1.6–1.8x the code preview on this room, but the final came in at dmed 7.4 from a preview
  of 5.1, so the factor was nearer 1.45 once the shots changed. Aim the preview at 5.5 or more.
- Host speed varies between containers (56 vs 35 s a frame on the same scene), so time a reference scene before
  blaming your own.
