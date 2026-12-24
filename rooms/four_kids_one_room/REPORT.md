# Four Kids, One Bedroom (plan N1): report

**Deliverables** (branch `claude/video-fourkids`)
- `out/four_kids_one_room_long.mp4`: 40.0 s, 1080x1920, music and sounds, 37.4 MB
- `out/four_kids_one_room_long_sfx_only.mp4`: the same cut with sounds only
- `out/four_kids_one_room_still.jpg`: the final wide at 39.0 s
- `rooms/four_kids_one_room/final_metrics.txt`, `PLAN.md` (with "As built") and `CREDITS.md`

## What was built
- **Room:** 4.0 x 4.6 m, 2.8 m high, white plaster shell, light oak and one window with slatted blinds casting sun. Each kid has one colour: boy 1 sky blue, boy 2 sage, girl 1 blush, girl 2 butter.
- **Two mirrored sleeping corners:** each has a high bed on a stair whose four steps are drawers. Under each high bed is a low bed with two packed drawers.
- **Under-deck book nook** on the west side.
- **Lockers:** four floor-to-ceiling lockers in the kid colours. Each has six hung garments shoulder to shoulder, a folded stack on every shelf, two boxes, a shoe pair and a top bin.
- **Desk:** one 1.88 m desk for four, with four drawers, four lamps, four chairs, two shelves of books and open toy bins.
- **Marble-top nightstand** and a striped rug.
- **Kids:** four kit people (boy, boy, girl, girl), each with their own hair and clothes.
- **Poly Haven:** wood, plaster, fabric and marble textures, plus 4 models: a plant, an apple, a football and a rubber duck.

## Shot list (seconds)
| Time | Shot |
|---|---|
| 0.0-1.3 | Hook: four kids in the bare room; the first bed flies in from the camera at 0.0 s |
| 1.55-3.95 | West high bed and mattress land (two shots joined by a whip) |
| 4.20-6.90 | West stair builds; its step drawers open and fill |
| 7.15-8.95 | Book nook under the deck fills |
| 9.20-11.60 | East corner mirrors the west (two shots) |
| 11.80-13.20 | High look down: east stair drawers |
| 13.40-16.05 | Blinds roll down, slatted sun |
| 16.30-20.90 | Desk, drawers and the four chairs slide in |
| 21.15-23.05 | Shelves and books; the lamps come on at 22.1 s |
| 23.30-28.45 | Lockers arrive, open in turn and fill (hangers, stacks, shoes, boxes), then shut |
| 28.70-31.00 | Low-bed drawers open, fill and shut |
| 31.20-37.80 | The claims: boy 1 climbs and sits, girl 1 flops onto her bed, boy 2 sits at the desk, girl 2 opens her locker |
| 38.0-40.0 | Wide shot looking in with the front wall removed: all four kids in their own spots; slow pull-out that loops |

## Final hh_metrics (all ok)
dmed 9.3 · s10 0.46 · calm 1.8 · camera 8.06 · fb 0.2 · lum 162 · sat 0.25 · warm 38.4 · len 40.0

- **Black-patch check:** 0 frames over 0.5%. The first-pass scan flagged 0 frames for re-render.
- **Coordinator fix 4:** seconds 25, 26 and 27 measure 172, 173 and 173, all above 140.
- **Render:** 1000 frames at 720x1280, 16 samples, Cycles CPU, about 49.7 s a frame. Rendering took 13 h 49 min (05:43 to 19:32 UTC), and encoding and metrics ended at 19:47.

## Honest notes
- **Dimmer seconds:**
  - 21 s measures 126 and 22 s measures 133: the desk shot just before the lamps switch on.
  - 35 s measures 137: the warm wood around boy 2 sitting down.
  - I checked both frames: they are clean and bright, not dark or grainy. Whole-video lum is 162.
- **Render speed:** 49.7 s a frame on average, a little over the brief's target of about 45 s. The main cost is the full room with four people and the blinds' sun.
- **Reviews:** gate 1 round 1 scored 5/10. For round 2, I combined gate 1 and gate 2 into one subagent review, which scored 5/10 for pacing and 6.5/10 for the look. I applied all the practical fixes from both rounds and all four coordinator fixes. There was no further reviewer pass after the final render.
- **Shared files:** none were changed.
- **Sound sync:** sounds land within about 10 ms of their visual events, except a few cues that land 115-220 ms off their frame; see `final_metrics.txt`.

## Lessons for next time
- `geo_bevel` on merged carcasses (lockers, cabinets) renders black wedges in Cycles. Add their prefix to `geo_bevel_skip`. A test with `FK_HIDE` and then `FK_NOBEVEL` proves it in two stills.
- Easing inside each shot with `s = 0.55u + 0.45(1-(1-u)^3)` keeps the camera always moving, and it raised preview s10 from 0.24 to 0.31.
- Split a long corner shot into two with a whip between them rather than one slow drift; it raised dmed and kept calm at 1.8 or below.
- To show four people at once, hide the front wall in the final wide and pull out from outside the room. Everyone reads, and no face is in close-up.
- A first preview with a lum near 216 means it needs calibration, not a relit scene. Calibrating against 3 Blender stills (`preview_tools.py calib`) gave grading that predicted the final within a few points.
- Mirror a corner by flipping x, re-winding the triangles and flipping the normals, so the second corner costs no extra modelling.
- A background waiter dies at its 2-hour limit. In a long render, expect to re-arm it about 7 times, one tool call each.
