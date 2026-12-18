# Loft With a Hidden Closet: report

One long cut, 47.6 s, 1080x1920, two audio versions:
- `out/loft_hidden_closet_long.mp4`: original music plus sound effects.
- `out/loft_hidden_closet_long_sfx_only.mp4`: sound effects only.
- `out/loft_hidden_closet_still.jpg`: a still at 10.9 s.

There is no 15 s cut, as the brief asked.

## What I built
A white 3.4 x 3.2 m kids' room with light oak and graphite steel. The colour comes from filled storage: garments, folded
stacks, books, bins and the stair-drawer contents. The accents are a sage throw and a terracotta cushion.

- **Walk-in closet**, behind a partition at y 3.20-3.28:
  - an oak carcass with a four-drawer tower, two hanging rails and shoe shelves;
  - an ottoman, hooks, a hat and bags, and a rug.
- **Flush hidden door** with 3 mm gaps, so it reads as plain wall. It swings open to 108° and shuts again.
- **Loft bed** in graphite steel along the west wall:
  - an oak deck with a mattress, a grey duvet, a sage throw and three pillows;
  - a headboard shelf, a teddy, a sconce, an under-deck LED strip and a headboard LED.
- **Under the loft:** a desk with a drawer pedestal, two shelves, a lamp, a laptop and a chair, plus a bookcase with
  bins.
- **Storage stairs** along the south wall: five blocks, each with a pull-out drawer of colourful contents.
- **Window nook:**
  - a cabinet with a fold-down flap desk and an LED;
  - shelves with books and boxes;
  - a platform with two pull-out drawers, a stool and a striped rug.
- **Two figures** (original mannequins, `figure.py`):
  - a woman with a bun walks to the wall, presses it and disappears into the closet, then comes back out and sits;
  - a boy climbs the stairs, crawls onto the loft deck and waves.

## Shot list (final times)
| Shot | Time (s) | What happens |
|---|---|---|
| S1 | 0.00-2.70 | The closet tower drops at frame 1 and garments ripple in. |
| S2 | 2.95-5.25 | The rails and folded stacks fill. |
| S3 | 5.50-8.20 | Top-down on the shoe shelves, ottoman and boxes. |
| S4 | 8.40-9.30 | The partition drops and the closet disappears behind a plain wall. |
| S5 | 9.30-11.95 | The woman walks up and presses the wall. The door swings open, she steps in, and it shuts (music hush). |
| S6 | 12.15-14.70 | The loft posts land and the deck flies in. |
| S7 | 14.90-17.70 | High over the deck: the mattress, bedding, pillows, shelf and teddy. The lights come on at 17.0. |
| S8 | 17.95-20.45 | The desk, pedestal, shelves and lamp (the lamp lights at 19.7). |
| S9 | 20.65-23.05 | The bookcase fills and the stairs fly in. |
| S10a-c | 23.25-28.55 | The stair drawers open one by one, full, with a close-up on drawer 3. |
| S11 | 28.75-32.75 | The boy walks, climbs the stairs and crawls onto the deck. |
| S12 | 32.95-35.65 | The nook cabinet and shelves. |
| S13 | 35.85-38.40 | The platform drawers open. The flap desk starts its flip early. |
| S14 | 38.60-41.85 | The flap lands, the nook LED comes on and the stool drops. |
| S15 | 42.05-45.45 | The hidden door opens again, the woman comes out and sits in the nook. |
| S16 | 45.65-47.60 | Final wide from the window corner. The boy waves from the loft. |

## Final metrics (`final_metrics.txt`)
| Metric | Value | Target |
|---|---|---|
| Motion (median change per 0.2 s) | 10.2 | 7.5 or more |
| Clear changes | 0.51 | 0.39 or more |
| Longest still | 1.0 s | 1.5 s or less |
| Camera | 7.03 | 1.8 or more |
| First movement | 0.2 s | 0.4 s or less |
| Brightness | 171 | 150-165 aimed, 138-178 band |
| Saturation | 0.20 | 0.17-0.38 |
| Warmth | 33.5 | 22-57 |
| Length | 47.6 s | 45-49 s in the brief |

- **Every second** is 142.5 or brighter; the lowest is at 40 s, and no second is under 140.
- **The lights-on lift** at 17 s goes from 163 to 169 and then into the warm-lit desk shots.
- **File sizes:** 48.1 MB with music and 48.1 MB sound effects only, both under 50 MB.

## Render
- Blender Cycles 5.3, on the CPU in this container.
- 720x1280, 16 samples (adaptive 0.04), bounces 4/2/2, no bevel.
- Encoded at 1080x1920, crf 17, grade 1.35/0.02/0.78.
- 1,190 frames at about 28-30 s each: about 10 hours of render time. It ran from 00:15 to 10:16 UTC on 18 December,
  including one restart after the container restarted at frame 95. Encoding and checks took about 25 minutes more.

## Honest notes
- **Length.** It is 47.6 s. That is inside the brief's 45-49 s, but hh_metrics flags it OFF against its generic long-cut
  band of 34-46 s.
- **Black void.** Frames 223-225 (about 8.9-9.0 s), as the hidden-door panel drops into the partition, showed a black
  void above the falling panel. It lasted 3 frames and was a geometry issue, not noise: re-rendering at other sample
  counts did not change it. I patched those 3 frames by filling the void from the next frame (the plain wall), then
  re-encoded. The originals are kept in `.render/loft_hidden_closet/bl_orig/`. One faint grey sliver remains at the
  ceiling line on one frame (1/25 s).
- **Dark pixels.** The black-patch check still counts some frames with more than 0.5% of pixels under luma 12 in the
  encoded video. These are real dark objects after the grade (the graphite garment, drawer and stair shadows), not
  glitches. I checked them by eye.
- **Review gates.**
  - Gate 1 (preview) reached 6.5/10 at its 3-round cap. The fixes went in after each round.
  - Gate 2 (Blender stills) scored 7/10. The bed-colour and drawer fixes went in.
  - I made no further review round on the final.
- **Coordinator tweaks.** Both were applied before the final render: the bed shot's camera is raised and tilted onto the
  deck, and the flap desk starts its flip about 1.5 s earlier.

## Lessons for next time
- **Hidden doors.** A panel that drops through the ceiling plane exposes the unlit void above the ceiling for a few
  frames. Drop it from in front of the wall, or keep a back plate behind it, and probe the landing frames in Blender,
  not only in the preview.
- **Long renders.** A long final render can outlive the container. Make the render loop resumable (skip finished
  frames, delete unreadable ones) so a relaunch after a restart loses nothing.
- **Waiters.** The 2-hour background-waiter limit means about five re-arms for a 10-hour render. Keep each wake to one
  status check plus a re-arm.
