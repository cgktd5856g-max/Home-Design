# The Twins Got Two Rooms Out of One: report

Plan N4, the long cut: 38.0 s, 1080x1920, 25 fps, with original music. A boy and a girl share one bare white room. A
storage wall rises down the middle and splits it into two mirrored rooms, sage for him and dusty pink for her. A hatch
in the wall lets them pass a snack one way and a paper plane back.

## Files
- `out/twins_split_room_long.mp4`: music and sounds, 35 MB.
- `out/twins_split_room_long_sfx_only.mp4`: sounds only.
- `out/twins_split_room_still.jpg`: the frame at 37.0 s.
- `rooms/twins_split_room/final_metrics.txt`: QA, hh_metrics, brightness per second and the black-patch check.
- `project.py` (the scene), `PLAN.md` (the plan and what was built), `CREDITS.md` (Poly Haven) and `progress/` (the
  animatic, stills, contact sheet and preview metrics).

## What was built
- A room 4.0 x 3.6 x 2.8 m: a white shell, a door and two windows with blinds and marble sills.
- An oak floor rail with a full-height white divider wall on it, in three modules plus an end cap packed with books,
  bins, a plant, a globe and a bear.
- His face of the wall holds wardrobes: hanging tees, folded stacks, shoe slots and baskets. Her face holds books, ten
  bins in pink, lavender and pale grey-blue, and a reading lamp.
- A hatch through the wall with a sage flap on his side and a pink flap on hers.
- Each half mirrors the other:
  - a bed with two packed drawers and a toy dropped into each;
  - a headboard (scallops for him, an arch for her) and bedding;
  - a desk and chair, two shelves, a lamp and a rug;
  - an LED glow under the bed.
- The people are the realism-kit `boy` and `girl`. Textures and four models come from Poly Haven, credited in
  `CREDITS.md`.
- There is no on-screen text, and the music and sounds are original (`music.py`).

## Shot list (final cut)
| Time | Shot | What happens |
|---|---|---|
| 0.00-1.45 | S0 hook, low from the front | The bare open room, the twins back to back; the oak floor rail flies in from the lens and slams between their feet at 0.28 s; they look round and walk apart |
| 1.65-4.90 | S1 the split, ceiling off, 3/4 slide | The wall rises module by module (1.95, 2.40, 2.85); the end cap fills; both beds and desks land |
| 5.10-7.40 | S2 crane up | Mattresses, headboards, chairs and both rugs land |
| 7.60-19.95 | Mirrored match cuts, his then hers | Bedding; packed bed drawers; his wardrobe face, then her books, bins and lamp |
| 20.10-22.60 | Glide over the end of the wall | Both desks fill, both lamps come on |
| 22.80-25.20 | W1 dollhouse | Both hatch flaps swing up; the twins walk to the hatch |
| 25.40-29.60 | H1a / H1b side-on, mid-distance | The snack goes through; she sends a paper plane back |
| 29.80-32.20 | F2 | The plane lands on his bed; he flops back |
| 32.40-34.60 | F3 | She sits at her desk with the snack |
| 34.80-38.00 | FIN pull-out wide | Both twins in their own rooms; the bed glows come on |

## Final metrics (Blender final, from `final_metrics.txt`)
| Metric | Final | Target | Result |
|---|---|---|---|
| dmed (median motion per 0.2 s) | 8.4 | 7.5 or more | ok |
| s10 (share of steps with a clear change) | 0.41 | 0.39 or more | ok |
| calm (longest near-still stretch) | 0.6 s | 1.8 s or less | ok |
| camera (movement in the quietest tiles) | 7.77 | 1.8 or more | ok |
| fb (first clear movement) | 1.0 s | 0.4 s or less | **missed** |
| lum (mean brightness) | 170 | 138-178 | ok |
| sat (mean saturation) | 0.20 | 0.17-0.38 | ok |
| warm (red minus blue) | 33.0 | 22-57 | ok |
| len | 38.0 s | 34-46 s | ok |

- Brightness: every second is 140 or brighter. The lowest is 143.4 at 16 s, inside the wardrobe.
- QA: all landings line up with a sound. Most are within 10 ms. The fast bin and book runs share a few hits, and the
  sound mix, not the motion, sets those offsets.
- Black-patch check: 3 frames went over 0.5%, the worst 1.07% at frame 422. By eye that is the real shadow in the gap
  between the two oak wardrobe doors, not a render fault. The 2% scan flagged no frames, so none were re-rendered.

## Render
| Item | Value |
|---|---|
| Blender Cycles settings | 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, no bevel; encoded to 1080x1920 with grade 1.30,0.02 |
| Time per frame | about 29 s (28.7 s average on the second run) |
| Start | 00:15 UTC on 27 Dec |
| Container restart | about 04:00 UTC, with 282 frames on disk |
| Resume | 04:05 UTC, from the frames on disk |
| Finished, pushed | 09:34 UTC |
| Wall clock | about 9.3 h, all free CPU |

## Honest notes
- **Review gates.** Gate 1 (the preview) scored 6, 6 and 5 over the 3 allowed rounds. Gate 2 (the Blender look test)
  scored 6. Neither reached the 8 aimed for. The main complaint was the blank-faced "mannequin" look of the kids in
  close-ups. The faces stay blank by design, so I fixed it by keeping the kids out of frontal close-ups: the hatch
  hand-off is shot side-on at mid-distance.
- **Coordinator fixes.** All four were applied before the final:
  - the hook opens on the bare, open room;
  - her hands are relaxed and clasped, with a head turn toward him;
  - the hand-off is side-on;
  - the drawer acts are denser.
- **fb missed.** The rail flies in at 0.0-0.28 s, but it starts small near the lens and covers too little of the
  frame to count as a clear change until about 1.0 s. A wider rail, or a camera push from frame 0, would likely fix
  it. Neither was tested.
- **The preview read low.** The code preview measured about 5.8 dmed and 3.2 s calm; the Blender final measured 8.4
  and 0.6 s. Pacing judged from the preview alone would have looked far worse than it is.
- **Not checked by a viewer.** I checked the hook and hand-off stills in Blender before the final and one flagged
  frame after it. Nobody has watched the full final video through on a phone.

## Lessons for next time
- A camera swing across a full-height divider renders dark frames: hard-cut every crossing (the CUTS set).
- In a white room the code preview reads about 2× low on motion: before reworking pacing, check dmed, calm and fb on a
  short Blender window.
- A small piece flying in from the lens doesn't count as a clear first movement: make it cover a big share of the
  frame, or move the camera from frame 0.
- Use top-hinged hatch flaps: they swing up out of the kids' arm path, so no beat needs hand contact.
- When you shift times with a regex, the times in the comment markers shift too: find blocks by a fixed text prefix,
  not by numbers.
- Keep the final render resumable from the frames on disk: a container restart cost only 5 minutes.
