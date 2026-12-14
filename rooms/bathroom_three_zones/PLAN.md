<!-- id: S3 | short only | 18.0 s, 450 frames at 25 fps | wow 10.75-12.50 s (60-69 %) | plan critic: round 1 5/10, round 2 6/10; round-2 fixes listed in section 9 -->
# One Bathroom, Three Zones (short, 18.0 s)

**One line:** a 2.8 × 3.4 m family bathroom builds itself around a round oak towel tower; at morning rush hour three
people crowd the door, the tower turns 90° and two telescoping oak doors shoot out of it to the walls, so the room
splits into a T-shaped floor plan of three private zones, used at once.

**Post caption** (in the post only): "Three people, one bathroom, every weekday morning. Two doors, three zones, no
queue. Send this to your family chat."

Labels: [brief] = the concept or session brief, [lesson] = production/LESSONS.md, [judgment] = my choice.

## 1. The room (x east, y north, z up, metres)

Shell: x 0..2.80, y 0..3.40, ceiling 2.50 (9.5 m²). Walls 0.12 thick outside the box. White studio box around the
house (x -2.5..5.3, y -3.0..6.4) so swings and the overhead never see a void [lesson].

| Piece | Where | Size / notes |
|---|---|---|
| Floor | whole room, tiled at frame 1 | pale warm-grey stone tiles 0.60 × 0.60 (sRGB 214,214,211), grout 196 |
| Walls | all four, tiled at frame 1 | white stack tiles 0.60 × 0.30 (244,244,242), pale grey grout (214); no cream |
| Ceiling | z 2.50 | white; hidden only while the camera is above 2.45 m (S6) |
| Entry door | south wall x 1.70..2.50, z 0..2.05 | white leaf, hinge at (2.50, 0.00), swings INTO the room (quadrant x 1.70..2.50, y 0..0.80); hall beyond: x 1.20..3.00, y -1.60..0 |
| **Towel tower** | centre C = (1.40, 1.75), radius 0.30, z 0.00..2.40 | light-oak cylinder on a pale-grey steel post (r 0.025, z 2.40..2.50). One open bay of 130° (6 white shelves at z 0.30, 0.62, 0.94, 1.26, 1.58, 1.90) holding rolled towels. Two vertical slots 6.5 cm wide, 90° from the bay, offset to match each 62 mm leaf pack (world y 1.687..1.749 / 1.751..1.813 after the turn). At rest the bay faces **east**; the slots face north (hidden by the spine) and **south**, where three oak leaf edges show (the clue). The turn is a rotation of -90° about z (clockwise from above). Pale top cap |
| Spine (fixed stub wall) | x 1.32..1.48, y 2.07..3.40, z 0..2.10 | white tiles; its west face holds the **blush tiled niche** inside the shower (y 2.75..3.25, z 0.95..1.55, 0.09 deep) |
| Door W (3 leaves) | stored in the tower; extends along y 1.687..1.749 to x 0.02 | light-oak leaves 0.46 long, 18 mm thick, 4 mm apart (pack 62 mm), z 0.012..2.05. Extended: leaf A x 1.20..0.74 (keeps 0.10 inside the tower), B 0.84..0.38, C 0.48..0.02 (0.10 overlaps). Oak receiving jamb on the west wall x 0..0.02, y 1.68..1.76 |
| Door E (3 leaves) | extends along y 1.751..1.813 to x 2.78 | A x 1.60..2.06, B 1.96..2.42, C 2.32..2.78; jamb x 2.78..2.80 |
| **NW zone**: walk-in shower | tray x 0..1.32, y 2.50..3.40 (0.03 high) | clear glass screen y 2.49..2.51, x 0..0.80, z 0.03..2.00 (walk-in gap on the east); pale-grey rain head on an arm from the north wall at (0.65, 3.0, 2.15) |
| NW: round mirror | west wall, centre (0.0, 2.15, 1.50), r 0.30 | the teen does hair here |
| **NE zone**: basin | east wall, oak wall-hung vanity x 2.36..2.80, y 1.95..2.55, z 0.45..0.85, white basin | mirror cabinet above, x 2.66..2.80, y 1.98..2.52, z 1.15..1.85 (two doors, lit inside) |
| NE: WC | north wall, wall-hung pan x 2.07..2.43, y 2.70..3.20, seat 0.42; boxed cistern frame x 1.95..2.55, y 3.20..3.40, z 0..1.10 with a shelf top | two woven baskets on the frame shelf |
| NE: window | north wall above the WC, x 1.95..2.55, z 1.45..2.15 | frosted-look glass panel (bright emissive sky), the morning light source |
| **S zone**: double vanity | west wall, x 0..0.48, y 0.15..1.55, z 0.12..0.86 (plinth recess 0.12 high, 0.08 deep) | light oak, white top, two basins at y 0.50 and 1.20; two drawer rows; **toe-kick step** in the plinth slides out to x 0.48..0.80, y 1.02..1.38, top 0.14 |
| S: lit mirror | west wall, x 0..0.04, y 0.20..1.50, z 1.05..1.85 | LED edge |
| S: rug | x 0.70..2.10, y 0.35..1.30, 12 mm | blush / white / pale-grey stripes: the big colour surface on the floor [lesson] |
| S: hamper | x 2.40..2.75, y 1.20..1.55 | woven, with a blush towel over the rim |

Palette: white tile shell, light oak (tower, doors, vanities), matte pale-grey metal (no chrome), one muted accent:
**blush (214,172,170)** on towels, the rug stripes and the shower niche [brief]. Colour from storage: rolled towels
(blush, white, pale grey, soft sky 176,198,220, butter 238,222,168), bottles and tubes in soft pastels, woven baskets.
Avoid sage and cranberry (the sister videos) [brief]. Grade warmth about 0.02 [lesson].

## 2. Moving parts (swept areas checked in `plan_check.py`, 0 fails)

| Part | Pivot / rail | Travel | Time | Ease |
|---|---|---|---|---|
| Tower hook | flies from the camera to its spot | from_camera, frac 0.38 | 0.04-0.28 | ease-out cubic, settle |
| Tower turn | post at C, about z | 0° → -90° (clockwise from above: bay E → S, slots S/N → W/E) | 10.75-11.50 | smoothstep, 3° overshoot settling by 11.62 |
| Door W leaves | slide -x out of the W slot | A 0.43, B 0.79, C 1.15 (from the stored spot) | all start 11.50; A docks 11.75, B 11.875, C 12.00 (8th notes) | ease-out back 0.6 |
| Door E leaves | slide +x | same, mirrored | start 12.00; dock 12.25, 12.375, 12.50 | same |
| Doors retract | reverse, both doors together | | 16.10-16.60 | smoothstep |
| Entry door | hinge (2.50, 0) | 0 → 88° into the room | open 7.95-8.15, shut 9.45-9.65 | ease-out / ease-in |
| Vanity drawer (S) | rail -x→+x | 0.32 | out 5.40, shut 5.95 | drawer_fn |
| Toe-kick step | rail +x | 0.38 | out 6.10-6.24, back 6.48 (demo); out 9.30 for the child, stays | ease-out back |
| Mirror cabinet doors (NE) | hinges at y 1.98 / 2.52, about z | 0 → 100° | open 7.00, shut 7.52; 15.25 / 15.55 | door_z |

Clearances: `python3 rooms/bathroom_three_zones/plan_check.py` (top view, 0 fails) and `dyn_check.py` (frame by
frame on the real timeline, 0 fails). Tower vs spine 2 cm (corners 3 cm); door W vs vanity 0.14, vs pulled-out step
0.31; door E vs hamper 0.20, vs NE basin 0.14, vs WC 0.19; entry-door sweep vs hamper 0.40. Figures at rest: teen
0.16 from door W, adult 0.19 from door E, child 0.31 from door W. Every walk ends before the part it crosses moves
(teen crosses door W's band about 9.6 s, door moves 11.50; adult crosses door E's band about 11.0 s, door moves
12.00). The adult's route to NE goes via (2.05, 1.40), 0.19 clear of the turning tower and 0.05 from the NE basin.
Closest lens to any figure segment over the whole clip: 0.74 m. Figures touch only in the doorway shoulder bump
(8.14-8.44 s, pelvis gap -0.04 m, intended contact).

## 3. Storage moments (7)
1. Shower niche: three pastel bottles arrive with the spine (0.60 s); its light comes on with the overhead (12.55 s).
2. **Tower bay fills with rolled towels**, one shelf per 8th note, rising notes (2.50-3.75 s; basket 4.00): the colour arrives early.
3. Vanity drawer opens, a pastel organiser fills (cups, tubes, brushes), shuts (5.40-5.95 s).
4. **Toe-kick step** pops out of the plinth and back (6.10-6.48 s); the child kicks it out at 9.30 and hops on at 9.55-9.85.
5. Mirror cabinet opens, bottles pop onto its shelves, shuts (7.00-7.50 s).
6. Baskets land on the WC frame shelf (2.00 s, seen in the frame-1 wide).
7. The tower itself: it turns and two doors come out of it (the wow), then they go back (16.10-16.60 s).

## 4. Lights (fixed slots; brightness 140+ every second [brief])
0 window sky (north wall, emissive panel + rect, always on) · 1 hall fill through the door (+y) · 2 ceiling bounce
fill (whole room) · 3-5 ceiling LED panels S / NW / NE (on from 0.0, daylight-level, the main light) · 6 S lit mirror
edge (on 5.25) · 7 NE cabinet inner light (on while open, then 15.00) · 8 shower niche strip (on 13.05) · 9 vanity
plinth strip (on 14.05) · 10 tower bay strip (rotates with the tower; on 16.70) · 11 overhead "doll" fill above the
room, only while the ceiling is hidden (S6) · 12 close-up fill (twice the LED level, active in S4, S7, S8, S9).
The end adds the zone lights as accents on top of full daylight, so the last seconds never dip [lesson].

## 5. Figures (pipeline/figure.py, kinds adult / teen / child; standing poses only [brief])
- 7.90-8.36: all three squeezed in the open doorway (hall side, y -0.12..-0.50); 8.14-8.44 the teen and the adult
  lean in and bump shoulders (bwomp) while the child slips forward: the morning rush, readable with no words.
- **Child** (fig_child peach) 8.36-9.10 → waits at (0.80, 0.80) facing the vanity while the teen squeezes past; 9.30
  kicks the toe-kick step out (boing); 9.55-9.85 hops onto it at (0.64, 1.20), feet at 0.14; brushes teeth at basin 2.
- **Teen** (fig_blue) 8.42-10.15 → (1.45, 0.55) → (1.05, 1.25) → (0.82, 1.60) → NW mirror (0.66, 2.15) facing west;
  does hair (both arms up, hands at the head, a slow sway).
- **Adult** (fig_adult light grey) 8.55-9.70 → the tower button spot (1.60, 1.15), looking at the tower; 10.25-10.62
  presses the button (bip 10.50): the stand-in uses the cleverest feature → 10.62-11.38 walks via (2.05, 1.40) to the
  NE basin (2.06, 2.25) facing east; brushes teeth.
- Why the doors: everybody is in the one room at once; the adult presses the button and the room divides around them.
- No figure stands in a door band, the tower disc or the entry-door quadrant while that part moves.

## 6. Shot list (10 stations; every station glides; swings 0.15-0.30 s)

Poses: pos (x, y, z), yaw (deg east of north, 0 = +y), pitch (deg); vertical FOV 85 unless noted (92 → horizontal
±30°; 78 → ±26°; 72 → ±22°). **F1 = (1.40, 0.16, 2.35), yaw -8, pitch -30, vfov 92**: high on the south wall, the
whole room: NW shower and mirror (left), tower (centre), WC and window (right of the tower), NE basin (right), the
vanity and the child's spot (lower left). The loop seam is a slide west at 0.20 m/s: S10 slides from x 1.81 into F1,
S1 slides on from F1 to x 1.00, same yaw and pitch.

| Time (s) | Station · glide | What lands / happens | Sound |
|---|---|---|---|
| 0.0-0.5 | **S1** F1 → (1.00, 0.16, 2.35), vfov 92 | frame 1: the empty white-tiled room; the oak tower flies at the lens from 0.04, big, and slams onto its post at 0.28 | deep + thud |
| 0.5-1.0 | S1 | spine flies in from the west, 0.60 (niche bottles with it); shower tray drops 0.80; glass screen slides in 1.00 | thud, thud, tink |
| 1.0-1.5 | S1 | WC flies onto the north wall 1.15; NE basin vanity slides in 1.35; rain head 1.50 | thud, thud, tink |
| 1.5-2.0 | S1 · swing 2.00-2.25 | striped blush rug drops 1.75; baskets on the WC shelf 2.00 | soft thud, tick |
| 2.0-2.5 | **S2** (2.68, 1.28, 1.55) yaw -66 → (2.62, 1.02, 1.62) yaw -52, vfov 90 | the tower's open bay, front-on; shelf 1 towels 2.50 | pluck_step 0, pip |
| 2.5-3.0 | S2 | shelves 2-3: 2.75, 3.00 (blush, sky) | pluck_step 1-2 |
| 3.0-3.5 | S2 | shelves 4-5: 3.25, 3.50 (butter, blush) | pluck_step 3-4 |
| 3.5-4.0 | S2 | shelf 6: 3.75; woven basket on top 4.00 | pluck_step 5, tick |
| 4.0-4.5 | swing 4.20-4.45 → **S3** (1.80, 0.55, 1.55) yaw -80 pitch -22 → (1.75, 0.95, 1.52) yaw -95 | double vanity slides in from the east, 4.80 | thud |
| 4.5-5.0 | S3 | basin 1 4.95 | clink |
| 5.0-5.5 | S3 | basin 2 5.10; lit mirror flies from the lens 5.25 and glows; top drawer opens 5.40 | clink, thud, zip |
| 5.5-6.0 | S3 | cups, tubes, brushes 5.60, 5.72, 5.84 | pip ×3 |
| 6.0-6.5 | S3 · swing 6.40-6.60 | drawer shuts 6.11; toe-kick step pops out 6.10-6.24 (the playful beat), back 6.48 | thud, **boing**, click |
| 6.5-7.0 | **S4** (1.85, 1.40, 1.55) yaw 50 → (1.97, 1.62, 1.50) yaw 44, vfov 72 | mirror cabinet flies onto the east wall 6.88; it opens 7.00 | thud, swish |
| 7.0-7.5 | S4 | bottles pop onto its shelves 7.12, 7.24, 7.36 | pip ×3 |
| 7.5-8.0 | S4 · swing 7.70-7.90 → **S5** (2.35, 1.45, 2.32) yaw 188 pitch -27 → (2.32, 1.42, 2.30) yaw 242 | cabinet shuts 7.66; the entry door swings open 7.95 onto the three of them | thud, swish |
| 8.0-8.5 | S5 (square-on to the doorway, from high inside) | door stop 8.15; the doorway crowd, shoulder bump 8.30 | bonk, bwomp |
| 8.5-9.0 | S5 panning west with them | the rush in: child cuts across the rug, teen heads for the gap west of the tower, adult for the tower | tick ×2 |
| 9.0-9.5 | S5 | child kicks the step out 9.44 | boing |
| 9.5-10.0 | S5 · swing 9.70-9.95 → **S6** | entry door shuts 9.65; the child hops onto the step 9.85; the adult stands at the tower | thud, pip |
| 10.0-10.5 | **S6 crane** (1.40, 0.30, 2.30) yaw 10 pitch -50, vfov 78 (ceiling hidden 9.95-12.75) | the adult presses the tower button 10.50 | bip |
| 10.5-11.0 | S6 rising and pulling north | the adult walks into NE; **the tower turns** 10.75-11.50: the towel bay swings from east to face the camera | hum (drums hush 10.5-11.5) |
| 11.0-11.5 | S6 | the turn settles 11.50 with a clunk; the slots now face west and east | clunk + deep |
| 11.5-12.0 | S6, yawing against the doors (10 → -10) | **door W fans out**: three oak leaves to the west wall, docking 11.75, 11.875, 12.00 | zip, tick, tick, clack |
| 12.0-12.5 | S6 | **door E** fans to the east wall, 12.25, 12.375, 12.50 | zip, tick, tick, clack |
| 12.5-13.0 | S6 end (1.40, 0.80, 4.20) yaw -10 pitch -74 · swing 12.75-12.95 | the T plan: three people in three zones; the niche light comes on | chime2 |
| 13.0-13.5 | **S7** NW (1.22, 2.34, 2.10) yaw -98 pitch -28 → (1.18, 2.18, 2.05) yaw -84 | the teen doing hair at the round mirror (the reflection shows the front); a blush towel drops onto the hook 13.30 | tick |
| 13.5-14.0 | S7 · swing 13.75-13.90 → **S8** (1.50, 0.86, 1.45) yaw -68 → (1.45, 0.70, 1.42) yaw -76 | | |
| 14.0-14.5 | S8 | the child on the step at basin 2, brushing; the plinth light comes on 14.05 | chime |
| 14.5-15.0 | S8 · swing 14.70-14.85 → **S9** NE (1.65, 2.95, 2.30) yaw 128 pitch -34 → (1.72, 2.85, 2.28) yaw 118 | the adult at the NE basin; the cabinet light 15.00 | chime |
| 15.0-15.5 | S9 | the cabinet door opens 15.25, shuts 15.55 | swish, thud |
| 15.5-16.0 | S9 · swing 15.65-15.95 → **S10** (1.81, 0.16, 2.35) yaw -8 pitch -30, vfov 92, sliding west into F1 | | |
| 16.0-16.5 | S10 | both doors glide back into the tower 16.10-16.60 | zip |
| 16.5-17.0 | S10 | the tower bay light 16.70 with a four-note ripple | chime2, pluck ×4 |
| 17.0-18.0 | S10 → **exactly F1** at 18.00 | the whole room, three people at once, the towels facing the lens; the camera keeps sliding | (music resolves) |

About 70 sound events in 18 s. Known quiet stretch: 17.1-18.0 (the camera keeps sliding at 0.2 m/s; a small landing
can go at 17.25 if the preview's stillness number asks for it).

## 7. Music and sounds
- Original synth cue from `pipeline/music.py`, **120 BPM** (bar 2.0 s). `music.json` copies the whole default MUSIC
  dict, then sets `drop_at 0.0`, `hush [[10.50, 11.50]]` (drums drop out under the turn's hum and return on the
  first door) and `pluck_bars` [1] (2.0-4.0 s, under the towel fill) [coordinator note].
- Existing kinds only: deep, thud, tink, pip, clink, zip, swish, boing (the one playful effect), click, bonk, bwomp,
  bip, hum, clunk, clack, chime, chime2, pluck_step, tick. No new sound names needed (any new one gets the prefix bz_).

## 8. Top risks and the probes to make first
1. **Mirror and glass in Cycles** (the brief's first risk): Blender look test of S3 (lit mirror), S7 (round mirror +
   shower glass) and S9 (cabinet mirror); mirror = pale metal, rough 0.03; the room is
   closed and bright, so reflections show white tile. If the glass reads grey, swap to a frosted lower half.
2. **The wow must read on a phone**: the crane ends at pitch -74 from the south (not straight down), so the leaves
   show their oak faces and the T reads; first probes (10.4, 11.1, 11.6, 12.0, 12.6 s) confirm the bay swinging round
   and both doors reading as oak walls.
3. **Ceiling hiding during the crane**: the ceiling disappears at 9.95 while the camera is at 2.30 m looking 50°
   down with vfov 78 (the top frame edge is 11° below horizontal, so the ceiling is never in view).
4. **Brightness in the small zones** (S4, S7, S8, S9): close-up fill slot 12 at twice the LED level; check per-second
   brightness on the graded preview.
5. **Black seams**: the tower's slots, the leaves stacked 4 mm apart, the spine butting the north wall and the jambs:
   no overlapping or coplanar boxes; probe the tower and the doors close-up in Blender.
6. **Figures**: walk speeds (1.3-1.6 m/s, a rush) must not look like sliding; probe 8.6, 9.0, 9.4, 10.4, 10.9 s.

Probes first: ROOM_REST stills of all 10 stations (start and end poses), then animation probes at 0.15, 0.28, 2.95,
5.6, 6.1, 8.3, 9.2, 10.5, 11.1, 11.7, 12.2, 12.6, 16.4 s.

## 9. Round-2 critic fixes (being applied in project.py; this section overrides the tables above where they differ)
1. Zone tour joins by **hard cuts** (the concept brief's "cut to each zone in turn"): S6 → S7 at 12.85, S7 → S8 at
   13.70, S8 → S9 at 14.55, S9 → S10 at 15.40. No swing passes through the tower or a closed door; the ceiling stays
   hidden until the cut out of the overhead (12.85).
2. S5 starts at (1.95, 1.55, 2.30) pitch -35 (rug and vanity frame the doorway); the door opens at 7.85.
3. The blush niche moves to the **north wall inside the shower** (x 0.25..0.85, z 1.00..1.60, 0.09 deep), seen
   through the clear glass from F1, S6 and S10.
4. Rug drops at 0.45 (colour right after the hook); the double vanity lands at 4.50; small landings at 13.20 (towel
   on the NW hook), 14.20 (cup by basin 2), 17.45 (a towel over the shower-screen bar).
5. The wow camera: the crane reaches 85% of its rise by 11.50 and ends at (1.40, 0.75, 3.70) pitch -74; yaw 0 → -8
   during the turn, -8 → +8 against door W (11.5-12.0), +8 → -6 against door E (12.0-12.5).
6. Pale blush tower cap (reads as a circle at the centre of the overhead); a glowing blush ring round the button.
7. S8 pitch -28 (the step and the child's feet read); S7 three-quarter view from (1.25, 2.95, 2.15) yaw -110.
8. The rug shrinks to x 0.60..1.70, out of the entry door's sweep.
9. F1 / S10 vfov 96 (±32°), so the child is not cut at the frame edge.
10. Doors retract later and faster: 16.80-17.20; tower bay light 17.30.
