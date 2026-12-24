# The Narrowest Bedroom (N3): report

**Files (pushed to `claude/video-narrow`):**
- `out/narrowest_bedroom_long.mp4`: 40.0 s, 1080x1920, crf 19, 35.2 MB;
- `out/narrowest_bedroom_long_sfx_only.mp4`: the same picture with sound effects only, 35.2 MB;
- `out/narrowest_bedroom_still.jpg`: the still, taken at 39.4 s;
- `rooms/narrowest_bedroom/final_metrics.txt`.

## What was built
The room is 1.6 m wide, 4.4 m long and 2.9 m high, with a white shell, oak and a dusty-blue accent. The video opens on a woman standing with her hands on both walls. A small knee-dip push runs in the first 0.3 s, then she relaxes. The room then builds around her:
- storage stairs: three columns with six drawers, each filled with folded clothes, shoes or bins;
- a striped runner rug;
- a loft bed along the west half (1.75 m deck) with bedding, a rail, a cubby and pull-out bins;
- a desk under the loft, with a chair, lamp and filled drawer;
- two pull-out wardrobes on the east wall that slide 0.44 m into the aisle. One holds two rails of shingled tees and a jacket; the other holds folded stacks and shoes;
- a venetian-blind window with a marble sill;
- a window seat with two drawers, one of knits and one of books;
- a flush ceiling light.

The wow:
- She pulls a wardrobe out into the aisle.
- She takes the jacket and hangs it on a wall hook.
- She watches the second wardrobe open and close.

After that she:
- walks to the stairs and climbs them;
- kneels on the loft;
- sits facing the window;
- lies back as the lights come on (36.0 s).

It ends on a wide shot from the doorway that loops back to the opening.

## Shot list (camera stations)
| # | Time (s) | Shot |
|---|---|---|
| 0 | 0.00-1.90 | Hook: wide from the door, then a fast push toward her hands on the walls |
| 1 | 2.10-4.70 | Stairs, low: columns land, the rug drops, drawers open |
| 2 | 4.90-7.70 | Stairs, high: the last drawers open and close |
| 3 | 7.90-11.20 | Loft A: the deck slides in, then the bedding |
| 4 | 11.40-13.40 | Loft B: the camera rises over the bed |
| 4b | 13.60-14.80 | Cubby and bins (cut) |
| 5 | 15.00-18.40 | Desk A (cut) |
| 6 | 18.60-21.00 | Desk B: lamp, then a push to the drawer |
| 7 | 21.20-23.00 | Aisle, looking south: the wardrobe shells arrive |
| 8 | 23.20-24.95 | Wow A: she pulls U2 out into the aisle |
| 8b | 25.10-27.00 | She takes the jacket and hangs it on the hook |
| 9 | 27.20-30.00 | Wow B: U2 goes back; U1 opens and closes |
| 10 | 30.20-33.40 | Window seat: drawers open and close; pillows and a plant (cut) |
| 11 | 33.60-35.30 | Climb: the camera tracks her up the stairs |
| 11b | 35.50-36.80 | Bed, high 3/4 from behind: she sits; the lights come on |
| 12 | 37.00-40.00 | Final: wide from the doorway as she lies back (cut, loops) |

## Final metrics (`hh_metrics` on the final long cut)
`dmed 7.1, s10 0.37, calm 1.6, camera 4.99, fb 2.0, lum 173, sat 0.16, warm 21.7, len 40.0`

- Brightness per second: the lowest is 145.8, at 14 s. No second is under 140.
- Black-patch check: frames 53-94 have up to 1.8% very dark pixels. This is the thin shadow seam beside the door frame, which is true to the design, not a render fault. The 2% re-render trigger never fired.
- Sound sync (`qa.py`): every event is within ±0.31 s. Most are within 10 ms.
- Render: 1,000 frames at 720x1280 with Cycles, 16 samples. Average 57.3 s a frame, **15.9 h in total** (04:58 to 20:53 UTC, 24 Dec). The first frame took 43 s, so my 12 h estimate was low. Each file was re-encoded at crf 19 because it went over 50 MB.

## Honest notes
Four targets were missed in the final, and one more is unclear:
- **Motion (dmed 7.1 vs 7.5; s10 0.37 vs 0.39).** This is a pale-on-pale room with a narrow aisle, so the changes are small. The last code preview read 8.3 and 0.39, but the Blender frames read lower (softer edges and motion blur).
- **First movement (fb 2.0 vs 0.4).** The opening push and the rug falling in front of the lens are there. A Blender test of 0.0-0.2 s measured a change of 12.4, but the final measures 2.0. The small push probably doesn't change enough of the 45x80 grid to count as a "clear" change. The next video should open with something large that lands in the first 0.3 s.
- **Saturation 0.16 (target 0.17+) and warmth 21.7 (target 22+, coordinator 28-42).** Both are just below. The picture is clean and white with no cream cast; it's a little cooler and greyer than the hits.
- **Review gates:** gate 1 scored 6.5, then 6; gate 2 scored 6.5. Each round's fixes were applied, but I didn't run a third round before the coordinator check.
- **Not met: hands flat on the walls.** The kit people have faceless heads and mitten hands with no wrist joint, so her hands rest against the walls tilted up rather than with palms flat. Contact is within 5 mm (checked on a Blender still at frame 1). The shared kit is off-limits to change, so this couldn't be fixed here.
- The layout was adapted to fit: the stairs are 0.58 m deep, the wardrobes 0.48 m deep with 0.44 m of travel, and the loft posts are thin pale rods so they don't block the wardrobe pull-out (wow) shots. See `PLAN.md`.

## Lessons for next time
- Check `fb` on a **Blender** clip of the first second, not the code preview. Plan a large event (something landing or a fast push) inside 0.3 s; a small body motion won't register.
- The code preview reads motion about 1.2 points higher than the final Blender cut does in a pale room. Aim the preview at dmed 8.7+ and s10 0.42+.
- Budget about 57 s a frame (720x1280, 16 samples) once props and a person are in, not the first frame's 43 s. A 40 s video takes about 16 h.
- In a 1.6 m-wide room, any vertical post in the aisle blocks the long shots. Use hanging rods or posts against the walls from the start.
- Grade a little warmer (`warm` about 0.05) for white rooms. This one came in at warm 21.7 even with no cream cast.
