# The Secret Gaming Room Under the Bed (secret_under_bed_den): report

## Deliverables
These files are in `out/` and are 40.0 s long, 1080x1920 (rendered at 720x1280), 25 fps.
- `secret_under_bed_den_long.mp4` (39.4 MB, crf 19) is the music and sound cut.
- `secret_under_bed_den_long_sfx_only.mp4` (39.3 MB) has the sound effects only.
- `secret_under_bed_den_still.jpg` is the still at 39.2 s.

## What was built
A white bedroom (3.4 x 3.8 x 2.7 m) with light oak furniture and a dusty-blue accent, and a hidden den
(2.4 x 2.0 m) in the floor under the bed.
- **Hook:** frame 1 is a close shot of the teen at a glowing hatch. The camera whips back, and by 0.28 s the oak bed box slams down over it.
- **Bedroom:** these land and fill:
  - the bed, with mattress, duvet, pillows and a throw;
  - a nightstand;
  - a three-bay wardrobe, with doors that pop open, garments that zip onto the rails, folded stacks, drawers and boxes;
  - a marble-topped desk under a blinded window;
  - a bookcase with five rows;
  - a rug, a plant and a pendant light.
- **The secret:**
  - The teen checks the door over his shoulder.
  - He bends and lifts the foot of the bed, which rises on gas struts.
  - A hatch swings up with a cyan glow, and the view cuts away through the floor.
  - He climbs down the ladder, both hands on the rails, and the bed lowers above him.
- **Den:** the LED strips flick on, then the den fills:
  - a rug, a beanbag and cushions;
  - a low desk with a monitor showing an abstract landscape, speakers and a console;
  - three abstract posters and fairy lights;
  - a wall shelf;
  - game shelves;
  - a dusty-blue mini fridge with cans;
  - a snack drawer of packets;
  - a stool and a snack bowl.
- **Funny beat:** in a dollhouse cut-away, Mum opens the bedroom door and looks round the tidy room. She gives a small three-quarter shrug and leaves. Below, the boy turns in his beanbag and waves.
- **Ending:** a drifting wide shot of the whole cut-away, which loops.
- **Realism kit:** Poly Haven textures and five Poly Haven models (see `CREDITS.md`), the kit's people (the teen is a scaled adult, about 1.51 m), and kit props for the storage.

## Shot list (40.0 s)
| Time (s) | Shot |
|---|---|
| 0.0-1.3 | H1 hook: close on the teen at the hatch, whip back at 0.34; the bed box slams down |
| 1.5-3.0 | H2 low along the bed: base, mattress, duvet, pillows, throw, nightstand |
| 3.2-4.6 | B1 wardrobe wide: the carcass, the doors pop, garments on the rails |
| 4.8-6.1 | B2 wardrobe high: folded stacks, drawers fill, boxes on top, the doors shut |
| 6.3-7.6 | B3 desk under the window: marble top, drawer, lamp, books, chair |
| 7.8-9.2 | B4 bookcase and rug, plant, pendant |
| 9.4-10.9 | L1 he looks round and checks the door |
| 11.1-13.4 | L2 he lifts the foot; the bed rises on its struts |
| 13.6-14.85 | L3 high, into the box: the hatch opens with a glow, and he steps in |
| 14.85-16.9 | D0 cut-away: close crane down the ladder |
| 17.2-18.9 | D1 the LEDs come on and he looks up; the bed lowers above |
| 19.1-20.7 | D2 he drops into the beanbag; the desk, monitor and console land |
| 20.9-22.3 | D3 the posters, fairy lights, headphones and wall shelf |
| 22.5-24.1 | D4 the game shelves fill |
| 24.3-25.9 | D5 the fridge lands, opens on cans and shuts |
| 26.1-27.6 | D6 level on the snack drawer as it opens and fills |
| 27.8-29.4 | D7 he games; the stool and bowl land |
| 29.6-31.0 | F1a dollhouse glide: Mum opens the door and walks in |
| 31.2-32.5 | F1b punch-in: she looks round |
| 32.7-34.1 | F1c she shrugs |
| 34.4-35.7 | F1d she leaves (crane down) |
| 35.9-37.4 | F1e he turns and waves |
| 37.6-40.0 | F2 drifting wide of the cut-away (loop) |

## Final metrics (`final_metrics.txt`)
| Metric | Value | Target | Result |
|---|---|---|---|
| dmed | 7.0 | 7.5 or more | off |
| s10 | 0.37 | 0.39 or more | off |
| calm | 2.0 s | 1.8 s or less | off |
| camera | 5.47 | 1.8 or more | ok |
| fb | 0.2 s | 0.4 s or less | ok |
| lum | 174 | 138-178 | ok |
| sat | 0.19 | 0.17-0.38 | ok |
| warm | 26.2 | 22-57 | ok |
| len | 40.0 s | 34-46 s | ok |

- **Brightness:** every second is 142 or above (lowest at 23 s).
- **Black-patch check:** 3 frames are over 0.5%, at most 0.59% (frames 151-153). That is the teen's dark trousers in motion blur, not a gap.
- **Sound:** the events land within 9 ms of their beats.
- **Grade:** 1.35, 0.02, 1.0.

## Render time
- **Blender Cycles:** 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2. About 38 s a frame on the CPU, so about 10.6 h for 1,000 frames.
- **Wall clock:** 22:28 to 09:16 UTC. A container restart at about 02:57 stopped the render at frame 428. It resumed from the frames on disk and lost only a few minutes.
- **Fix:** 82 frames were re-rendered (49 min), then the encode, checks and push ran again (11 min).

## Honest notes
- **Review gates:**
  - Gate 1 (preview) scored 5, 5.5 and 5 out of 10 over its three-round cap.
  - Gate 2 (Blender stills) scored 6 out of 10.
  - The fixes from each round were applied: natural arms, a three-quarter shrug, mid-distance den cameras and the wall shelf.
- **Coordinator fixes were not re-previewed.** They were checked in Blender stills only. Motion stayed just short of target (dmed 7.0, s10 0.37, calm 2.0 s), the same as the last preview (7.4, 0.38, 2.2). Getting closer needs more motion in the bedroom-build stretch, which means a full re-render.
- **Two defects in the first encode, fixed:**
  - In B1 (3.2-4.7 s) the wardrobe's top cubbies rendered pure black, up to 2.8% of the frame. The cause is the geometry bevel on the wardrobe mesh, whose boxes butt against each other. Frames 76-157 were re-rendered with the bevel off for the wardrobe (`UB_WARD_NOBEVEL=1`). The switch falls while the wardrobe flies in and during a camera move.
  - Second 26 (the D6 snack-drawer close-up) was at 133. The shot was lifted in post with a gamma of up to 0.74, eased in and out across the camera moves on either side (frames 648-696), and now sits at 155. The un-lifted frames are kept in `.render/secret_under_bed_den/d6_orig` and the old wardrobe frames in `ward_orig`.
- **autopipe's own fix pass never ran.** It passed `--frames f-f`, but `blender_render.py` takes `a:b`, and the error was hidden by `&&`. This is fixed in `autopipe.sh`.

## Lessons for next time
- `blender_render.py --frames` takes `a:b`; `a-b` crashes, and in an `&&` chain it fails silently. Check the log after any fix pass.
- The geometry bevel (`geo_bevel`) can turn the inside of a joined mesh of butting boxes pure black, as in the top cubbies of a wardrobe. Look at every cabinet from a low angle in a `--test` still, or add it to `geo_bevel_skip`.
- A single dim shot can be lifted after the render: apply a per-frame gamma, eased across the camera moves on either side. Ten seconds of work instead of a re-render.
- Background waiters stop at 2 h, and a container restart kills the detached autopipe too. Frames survive on disk, so check `pgrep` and relaunch autopipe; it resumes.
- Run the black-patch scan on the Blender look-test stills too. The wardrobe defect was in a shot no test still covered.
