# Bedroom With the Blue Door: report

Long cut, 40.0 s, 1080x1920, 104 BPM. A faithful replica of the reference channel's #3 Short (plan R3).

## Deliverables
- `out/bedroom_blue_door_long.mp4`: music and sound effects (40.1 MB).
- `out/bedroom_blue_door_long_sfx_only.mp4`: sound effects only (40.0 MB).
- `out/bedroom_blue_door_still.jpg`: the final wide at 39.4 s.
- `rooms/bedroom_blue_door/final_metrics.txt`: hh_metrics, per-second brightness, black-patch check, qa and sizes.

## What was built
- **The room:** 3.4 × 4.3 × 2.7 m, with a white shell and a light-wood floor. The one accent is a muted blue door.
- **Lift-up bed:** a white slatted frame with an oak headboard. It lifts 40° on gas struts to reveal packed storage, and it has a foot drawer of coloured linen.
- **Arched partition:** 11 coloured bins in cubbies, plus books and a plant. The blue entrance door sits beside it.
- **Three-section wardrobe:** rails, folded stacks, drawers, shoes, a tee drawer and a pull-down rail.
- **Window desk:** a pedestal and shelves.
- **Window seat:** two full drawers.
- **Two stand-ins:** an adult in soft blue at the desk, who scoots in, types and waves, and a teen in soft pink reading on the window seat.
- **Ending:** a cut-away dollhouse wide. The ceiling and upper window wall lift off.

## Shot list
| Time | Shot | What happens |
|---|---|---|
| 0.00–2.14 | S1a level, tilting down | The white bed base slams down at 0.28 s; headboard, grey mattress, the blue-and-white duvet unrolls, a throw |
| 2.31–4.40 | S1b head end | Four pillows land as separate beats; a sconce and a print |
| 4.62–7.83 | S2 from the east | The arched partition rises; the blue door pops in and swings shut; hooks, a tote and a hat |
| 8.08–11.86 | S3 along the partition | 11 bins fly into the cubbies on a rising plucked scale |
| 12.69–14.80 | S4a side view through the arch | **WOW:** the made bed lifts on its struts (12.9–14.5 s) |
| 15.00–16.83 | S4b over the raised foot | Full storage, three items drop in, it shuts |
| 17.31–19.54 | S5 low at the foot | The foot drawer slides out and shuts; near-cut to the wardrobe |
| 19.62–21.73 | S6a through the arch | The wardrobe slides in and opens; rails and long clothes |
| 21.92–24.91 | S6b pulling back | Stacks, drawers, shoes and boxes fill; the doors shut |
| 25.38–29.10 | S7a toward the window | Rug, desk, shelves, window seat, chair, laptop, lamp, mug |
| 29.42–33.03 | S7b pulling back | Both stand-ins appear: typing, lamp on, reading, a wave |
| 33.46–35.39 | S8a at the window seat | Both seat drawers pull out full and shut |
| 35.77–37.70 | S8b straight on to wardrobe C | Doors open, the tee drawer slides out, the pull-down rail lowers and rises |
| 38.08–40.00 | S9 high cut-away, drifting | A wide of the whole room: door, arch, bed, wardrobe, desk and window seat with both people |

## Final hh_metrics (all pass)
| Metric | Result | Target |
|---|---|---|
| dmed | 11.7 | 7.5 or more |
| s10 | 0.60 | 0.39 or more |
| calm | 0.4 s | 1.8 s or less |
| camera | 8.26 | 1.8 or more |
| fb | 0.2 s | 0.4 s or less |
| lum | 173 | 138–178 |
| sat | 0.21 | 0.17–0.38 |
| warm | 25.6 | 22–57 |
| len | 40.0 s | 34–46 s |

- **Per second:** brightness is at least 142 every second (the brief asks for 140 or more), and no near-still stretch lasts 1 s or longer.

## Render
- **Blender Cycles:** 720x1280, 16 samples, adaptive threshold 0.04, bounces 4,2,2. 1000 frames took 34,206 s (9 h 30 m) in one pass, about 34 s a frame.
- **Glitch re-render:** one frame (827) was flagged and re-rendered at 17 samples.
- **Fix after the final:** two frames at 37.88–37.92 s were a dark flash (brightness 80–98). The rising camera saw the top of the ceiling before the ceiling was hidden. I now hide the ceiling at B(66)−0.22 instead of −0.12, and re-rendered frames 946–952 (4 min). Those two frames now read 158–162.
- **Encoding:** both versions with `mkvideo_png.py --grade 1.35,0.025` at crf 17.

## Honest notes
- **Shadows flagged by the black-patch check (over 0.5% of pixels below 12):**
  - Frames 548–562 (about 22 s): under 1% of each frame, thin shadows behind the hangers.
  - Frame 826 (33 s): 7.8%, the near edge of the arch partition in shadow at the left of frame.
  - These are real shadows, not render faults. I left them.
- **qa timing:** a few cartoon accents sit 0.25–0.65 s from the visual they mark, among them `pull_down` +642 ms, `wr_drX_open` −495 ms and `bdr1_open` +365 ms. Every landing is within 0.1 s.
- **Departures from the beat sheet:**
  - The wardrobe-details beat is filmed straight on to section C, because open doors block angled views in the 0.88 m aisle.
  - The final wide is a cut-away, because no camera inside the room sees both the door and the people.
- **Review gates:** gate 1 scored 6/10 and gate 2 scored 5.5/10. Both rounds of fixes were applied, then the coordinator's fix round (grey and blue bedding, separate pillow beats, a cut straight from the drawer, coloured stand-ins, a true drifting wide). The gates were not re-scored after those fixes, so neither formally reached the brief's 8.
- **Preview vs Blender:** the low-res preview reported calm 2.4 s, but Blender showed those stretches moving (df 4–12). The final confirms calm 0.4 s.

## Lessons for next time
- In a cut-away, keep every hidden surface off the plane of a visible one (wall tops, hall ceiling, sill). Coplanar faces render as black bands in Cycles.
- Hide the ceiling at least 0.2 s before a rising camera reaches ceiling height; otherwise the motion blur shows its dark top as a flash.
- A white room washes out in the code preview (lum 214, sat 0.09). Fit a per-channel quadratic from preview frames to 3–4 Blender stills before trusting the preview's metrics.
- Blender motion measures about 1.6–2.3× the preview's. Judge calm in Blender test windows, not in the preview.
- Check a fill light's direction with a single probe still: slot 14 first pointed −x and lit nothing inside the wardrobe.
- An outer wall face exposed by a cut-away needs a pale skin, or it reads as a black line.
- A pale piece landing on a pale floor isn't detected as the first movement. Make the hook object contrast with the floor, or tilt the camera with it.
- Long Blender finals outlast the 2-hour waiter limit: expect about 5 wake-ups for a 9-hour render and re-arm each time.
