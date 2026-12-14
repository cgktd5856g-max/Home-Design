# S2. Ten Minutes Behind the Sofa: build plan (short, 19.0 s, 475 frames at 25 fps)

**One line.** A bright white living room builds around a sage sofa and a 5 m storage wall that fills with colour;
two kids burst in and wreck it; the parent looks at us, the sofa's whole backrest folds forward on steel hinges onto
a warm-lit reading nook behind it, she climbs in, it closes, and a side cut-away shows her sipping tea 20 cm behind a
kid who is searching the sofa.

No on-screen text. Original music at 120 BPM (one beat = 0.50 s, one bar = 2.0 s). Loops: the last shot pushes into
the frame-1 pose along the same line as the first shot.

## 1. The room (x east, y north, z up, metres)

Shell: x 0..5.00, y -0.90..4.30, ceiling 2.70. White walls (242, 242, 240), white ceiling, light-oak plank floor
(planks along y), white studio box around everything (236 grey) so swings never see a void.

| Piece | Box / place | Notes |
|---|---|---|
| North storage wall | x 0.00-5.00, y 3.85-4.30, z 0-2.70 | 10 columns of 0.50 m. White carcass (240), oak doors. Rows above 1.00: 1.00-1.40, 1.40-1.80, 1.80-2.20 open cubbies (fabric boxes, books, toys, baskets); 2.20-2.68 top doors (oak). Below 1.00: cols 0-1 and 7-9 have tall oak doors (z 0.08-0.98); cols 2-6 (x 1.00-3.50) are open shelves that face into the nook (shelves at 0.42 and 0.72). Plinth z 0-0.08 recessed 3 cm. |
| Nook | x 1.00-3.50, y 2.95-3.85 (0.90 deep, 2.50 long), open above | Low upholstered bench x 1.05-3.45, y 3.22-3.85, seat 0.12 (pale grey-oatmeal knit, cool not cream), two back cushions against the shelves, a reading lamp on the 0.42 shelf at x 2.95, tea tray and pot on the bench at x 1.55, a plant at x 1.20 on the floor, books on both nook shelves, a warm LED strip under the 0.72 shelf. |
| End cases (close the nook) | W x 0.50-1.00, E x 3.50-4.00; y 2.95-3.85; z 0-1.12 | Low oak bookcases facing outward (W faces -x, E faces +x), 2 shelves of colourful books. The east one is hidden during the cut-away shot S7 (the "section"). |
| Sofa base | x 1.00-3.50, y 1.95-2.95, z 0.08-0.42 on 8 cm oak legs | Muted sage (150, 170, 148) boucle. Arms x 1.00-1.20 and 3.30-3.50, top z 0.68. Back frame x 1.20-3.30, y 2.71-2.95, z 0.42-0.52. |
| Seat cushions | W x 1.20-2.25, E x 2.25-3.30; y 1.97-2.71; z 0.42-0.52 | The west cushion is a lid hinged at its back edge (y 2.71, z 0.52): under it, a bin of blankets and plush toys in the base. |
| **Backrest (the hero)** | x 1.20-3.30, y 2.71-2.95, z 0.52-1.12 | One 2.10 m padded panel. Pivot: axis along x through (y 2.71, z 0.52), its front-bottom edge. Three brushed-steel knuckle hinges, 6 cm cylinders, at x 1.24, 2.25, 3.26 (visible on the front at seat level). Folds forward 0 → 90°; folded it lies on the seat at y 2.11-2.71, z 0.52-0.76. |
| Throw pillows | two, 0.45 x 0.45, leaning on the backrest at x 1.6 and 2.9 | Dusty blue and soft ochre-free sand. Kid B throws them; they fly back in S9. |
| Coffee table | x 1.60-2.90, y 0.85-1.35, z 0-0.38, light oak | Lift top hinged at its north edge (y 1.35, z 0.38), opens 70°: games boxes, colouring sets, a blanket inside. |
| Rug | x 0.90-3.70, y 0.45-2.25, 1 cm | Muted multi-stripe (dusty blue, sand, sage-grey, white): the big colour surface on the floor. |
| West toy unit | x 0.00-0.42, y 1.50-3.20, z 0-0.80 | 4 open cubbies (0.42 wide) with fabric bins (dusty blue, mint, lilac-grey, coral-light) full of toys; flat top with a cushion = window seat. |
| West window | y 1.65-3.35, z 1.00-2.35 in the west wall | Day sky backdrop (tex 9), sheer white curtains. |
| West doorway | y 0.35-1.25, z 0-2.10 | The kids and the parent enter here from a pale hall. |
| East window | y 0.90-3.30, z 0.45-2.40 in the east wall | Main daylight. |
| Floor lamp | (0.40, -0.50) in the south-west corner, white shade | On at 17.80. |
| Plants | tall plant (4.65, -0.55); plant on toy unit (0.20, 3.00); trailing plant on top cubby | |

**Storage moments (8):** (1) storage-wall cubbies fill row by row; (2) two oak base doors (cols 0 and 8) pop open on
filled shelves and slam; (3) a top door (col 3) flips open on stacked bins and shuts; (4) the toy unit's bins drop in
full; (5) the end cases fill with books; (6) the nook revealed, shelves lit; (7) the coffee-table lift top; (8) the
sofa seat lid with blankets and plush.

**Colour:** white shell, light oak, one accent = the sage sofa. Colour comes from cubby contents, books, toy bins and
the rug: dusty blue, mint, lilac-grey, soft coral, sky, light mustard (small items only), no cranberry, no blush pink.
Figures: parent warm grey (176, 170, 164), kid A muted blue (150, 178, 214), kid B soft yellow (236, 206, 128).

## 2. Moving parts and their swept areas (current code; `plan_check.py` → `plan_check.txt`)

| Part | Pivot / rail | Travel | Timing, ease | Swept area check |
|---|---|---|---|---|
| Backrest | axis x at (y 2.71, z 0.52) | 0 → 90° forward | opens 11.25-12.50 (1.25 s, slow start, lands on the beat at 12.50, 2.5° settle); closes 13.90-14.28 | sweeps y 2.11-2.95, z ≥ 0.52: never below the seat top, never into the nook; 0.15 m clear of the parent's chest (she stands at y 1.80). |
| Throw pillows | fly | arcs to the rug | out 7.00 / 7.20; back 18.05 / 18.25 | arc apex 0.75 m, clear of the coffee table. |
| Toy plane (kid A) | thrown | hand → rug (1.35, 1.48) | 9.00-9.45 | lands on the rug west of the table. |
| Coral bin | pulled 0.30 m, tips 95° about its front-bottom edge | | 6.95-7.30; rights itself 18.55-18.78 | toys spill to x 0.80-1.15, y 1.90-2.65 (clear of the west end case). |
| Coffee-table lid | axis x at (y 1.35, z 0.38) | 0 → 70° | 16.35 open, 17.05 shut | front edge never south of y 0.85; kid A stands at the table's east end (3.08, 1.10). |
| Seat lid (W cushion) | axis x at (y 2.71, z 0.52) | 0 → 65° | 16.45 open, 17.10 shut | kid B at (1.75, 1.74), 0.13 m clear. |
| Base doors col 8 / col 9 | vertical hinges at x 4.012 / 4.988 (a pair) | 0 → 90° | 3.50 / 3.62 open, slam 3.82-3.98 | col 8 stays at x ≥ 4.012 (east end case ends at 4.00); col 9 tip reaches (4.988, 3.37). |
| Top door col 6 | horizontal hinge at its top (z 2.672) | 0 → 85° up | 3.96-4.26 | tip stays under the 2.70 ceiling. |
| East end case | hidden 14.30-16.40 (the cut-away) | | | off-frame at both swaps: S6b end (23° half-fov, case at ≥ 30°) and S8 start (case 51° off-axis). |

## 3. Lights (fixed slots; off = zero)

| Slot | Light | Level / state |
|---|---|---|
| 0 | east window sky (faces -x), always sampled | 100% all video |
| 1 | west window sky (faces +x), always sampled | 70% |
| 2 | south fill (faces +y) | fill, hidden from glossy |
| 3 | ceiling bounce (faces down) | fill, hidden from glossy |
| 4 | nook fill over the nook, faces down, about 4000 K | 0 until 11.85, then about 2x the room's level at the nook |
| 5 | nook shelf LED | 12.00 |
| 6 | nook reading lamp | 12.15 |
| 7 | storage-wall cubby LED line | 2.35 on |
| 8 | cut-away fill (faces -x) | 14.30-16.40, hidden from glossy |
| 9 | floor lamp (south-west corner) | décor, on at 17.80 |

## 4. Figures and their paths

- **Kid A (blue):** in at the west door 6.40 → toy unit (0.80, 2.61), tips the coral bin 6.95-7.30, runs arms-up to
  (2.20, 0.45) by 8.30, to the south-west (1.0, 0.7), throws the toy plane 9.00 (lands 9.45), waits at (0.55, 1.05)
  out of S6/S6b, 13.80-14.60 runs round the west end of the table to (2.05, 1.70) and peeks under the sofa,
  15.95-16.32 runs to the table's east end (3.08, 1.10), lifts the lid 16.35-17.05, shrugs, leaves 17.25-18.40
  along y 1.65 and out the west door.
- **Kid B (yellow):** in 6.55 → (1.90, 1.70), throws both pillows 7.00 / 7.20, climbs onto the seat (1.45, 2.30)
  8.15 and bounces on the beat to 10.20, jumps off to (0.85, 1.55) by 10.45 (before the fold at 11.25), 13.70-14.40
  walks in along y 1.78, hops up and plops seated on the east cushion (2.62, 2.42) facing south at 14.60, head
  turning on the beat, stands 16.00, lifts the seat lid at (1.75, 1.74) 16.45-17.10, leaves 17.15-18.30 along y 1.65.
- **Parent (warm grey, mug in her right hand):** in 7.40, to (1.20, 1.60) by 8.50, turns to the S5 camera and
  toasts (mug to the chin, head tilted) 8.80-9.80, walks to (2.30, 1.80) by 10.75, leans in and pushes the backrest
  10.85-11.15, climbs 12.65-13.75 (folded backrest z 0.76 → back frame z 0.52 → nook floor), sits facing north on
  the daybed (seat 0.15) with her back against the rear of the backrest at y 3.17, 13.50-13.75. Back to back with
  kid B, about 0.5 m apart through the 0.24 m backrest. Sips 14.90 / 15.80 / 16.70, book open in her left hand.
  Head top about 0.98, under the backrest top (1.12): hidden from F1 and S9 (probe-checked).

## 5. THE SHOT LIST (current code; 19.0 s, 475 frames)

Stations (pose = (x, y, z, yaw, pitch); yaw 0 = looking north, 90 = east). The camera glides inside every station;
eased swings of 0.25-0.30 s join them. S9 ends on F1 moving along the same line and at the same speed as S1 (the loop).

| Station | Time | Start pose → end pose (glide) | vfov |
|---|---|---|---|
| S1 | 0.00-2.10 | (2.25, 0.10, 1.45, 0, -13) → (2.25, 0.62, 1.40, 0, -16) | 85 |
| S2 | 2.35-4.25 | (2.00, 0.95, 1.85, 10, -4) → (3.10, 1.15, 1.78, 14, -5) | 78 |
| S3 | 4.55-6.20 | (1.75, 1.15, 1.30, -62, -16) → (1.51, 2.43, 1.17, -88, -13) | 72 |
| S4 | 6.50-8.40 | (3.30, 0.95, 1.40, -64, -14) → (3.06, 1.43, 1.34, -74, -11) | 85 |
| S5 | 8.65-10.60 | (2.95, 0.45, 1.42, -56, -6) → (2.35, 0.95, 1.45, -58, -5) | 66 |
| S6 | 10.85-12.75 | (2.90, 0.75, 1.60, -12, -22) → (2.70, 1.30, 2.25, -8, -40) | 70 |
| S6b | 13.00-14.30 | (2.00, 0.55, 1.55, 8, -10) → (1.85, 1.00, 1.25, 4, -6) | 75 |
| S7 | 14.60-16.10 | (4.75, 2.70, 1.25, -88, -12) → (4.35, 2.86, 1.12, -91, -9) | 72 |
| S8 | 16.40-17.40 | (4.20, 0.30, 1.50, -55, -20) → (3.96, 0.70, 1.42, -47, -17) | 80 |
| S9 | 17.65-19.00 | (2.25, -0.24, 1.48, 0, -11) → (2.25, 0.10, 1.45, 0, -13) | 85 |

What each station is for: S1 the hook and the big pieces; S2 the storage wall filling, base doors 8/9 and top door 6;
S3 the toy unit, bins and end cases; S4 the chaos (a pillow flies past the lens at 7.2); S5 the parent's toast, pushing
in on her; S6 the wow from a front three-quarter crane that looks down into the lit nook (she stands at x 1.75, west of
the camera line); S6b the climb and the backrest closing, low and close; S7 the cut-away (kid B and the parent back to
back through the backrest, centred); S8 the search (lids); S9 the tidy-up and the push into F1.

| Time | Station | What lands / moves | Sound |
|---|---|---|---|
| 0.0-0.3 | S1 | empty white room, oak floor; the 2.5 m sage sofa base is already falling into the top of frame 1 and slams down at 0.30, 1.9 m from the lens (squash and settle) | deep + thud |
| 0.3-1.1 | S1 | storage-wall thirds recede in from the camera 0.55 / 0.80 / 1.05; oak top doors tick in along the top | thud x3 |
| 1.1-2.1 | S1 | rug flies in low 1.30; backrest drops onto its hinges 1.55; coffee table 1.80; seat cushions 1.95 / 2.02 | swish+thud, clunk, thud, pip pip |
| 2.1-2.5 | swing | throw pillows 2.20 / 2.30; cubby LED line on 2.35 | pip pip |
| 2.5-3.5 | S2 | cubby rows fill west → east in sweeps (2.48, 2.98) | riffle + rising pluck_steps |
| 3.5-4.3 | S2 | base doors col 8 / 9 pop open on games, toys, blankets 3.50 / 3.62, slam 3.98; row 3 fills 3.50; top door col 6 flips up on stacked bins 3.96, shuts 4.26 | swish x2, thud, swish, clack |
| 4.4-5.0 | S3 | toy unit slides down 4.58; curtains swish 4.82; end cases drop 4.70 | thud, swish, thud |
| 5.0-5.5 | S3 | eight bins land full 4.98-5.40 | pluck_step x4 |
| 5.5-6.3 | S3 | seat cushion, pillow, plant 5.55-5.76; end-case books 5.90; side table 6.10; lamp 6.18; plants 6.22 / 6.25 | pips, riffle, thuds |
| 6.4-7.0 | S4 | kids burst in 6.40 / 6.55, arms up, toys in hand | pip patter |
| 7.0-7.7 | S4 | kid B throws both pillows 7.00 / 7.20; kid A tips the coral bin 7.10, toys spill 7.22-7.42; parent in the doorway 7.40 | boing x2, bwomp, ticks, thuds |
| 7.7-8.4 | S4 | kids zigzag; B climbs onto the sofa 8.15 | ticks |
| 8.65-9.8 | S5 | the parent turns to camera and toasts: mug to her chin, head tilted, two beats (8.80-9.80); B bounces on the sofa behind on every beat | chime2 8.85, pluck 9.35, pips 8.5/9.0/9.5/10.0 |
| 9.9-10.6 | S5 | she walks to the sofa (x 1.75); B jumps off 10.20-10.45 | steps |
| 10.85-11.25 | S6 | she leans in and pushes the backrest (click 11.05) | click |
| **11.25-12.50** | **S6 WOW** | **the whole 2.1 m backrest folds forward on three steel hinges (1.25 s, slow start, heavy landing, 2.5° settle) as the camera cranes up; the nook lights ripple on 11.85 / 12.00 / 12.15 (fill, shelf LED, lamp): bench, cushions, books, lamp, plant, tea** | creak (1.25 s), pluck_step x2, chime, clunk + deep 12.50 |
| 12.65-13.75 | S6 → S6b | she climbs over: onto the folded backrest (z 0.76), onto the back frame (z 0.52), down into the nook, sits back against the backrest facing north | tick, tick, thud, pip |
| 13.9-14.3 | S6b | the backrest closes (0.38 s); kid B walks in along the sofa front | clunk 14.28 |
| 14.3 | swing | east end case cut away (off-frame) | |
| 14.6-16.1 | **S7 cut-away** | B hops up and plops onto the sofa 14.60, head turning left/right on the beat; the parent sips (14.90, 15.80), flips her book 15.35, inches behind B through the backrest; drums hush | boing, ticks, pips, riffle |
| 16.4-17.4 | S8 | A lifts the coffee-table lid 16.35, B the seat lid 16.45 (plush, blankets); nothing; lids slam 17.25 / 17.30; shrugs | swish x2, thud x2 |
| 17.65-19.0 | S9 | kids run out along y 1.65; pillows fly back 18.05 / 18.25; spilled toys hop back 18.35-18.59, bin rights itself 18.78; floor lamp on 17.80; push-in to F1 | click, pips, pluck_steps, thud |


The wow is at 59-66% of the runtime (11.25-12.50, landing on the beat). Times after 6.4 s follow section 4 and the
code (`rooms/behind_the_sofa/project.py`); the parent climbs at x 1.75 and kid B sits at (1.95, 2.42).

## 6. Music and sounds

- `music.json`: bpm 120; the full default MUSIC dict copied in, plus `drop_at` 0.0, `riser` false,
  chords [[57,60,64,67],[53,57,60,64],[55,59,62,65],[52,55,59,62]], roots [45,41,43,40], pluck_bars [3, 4] (the
  chaos), `hush` [[12.9, 14.7]] (drums drop out while the parent drinks her tea: the ten quiet minutes).
- Existing kinds only: deep, thud, tick, pip, riffle, swish, clack, clunk, chime2, creak, pluck_step, boing (the
  playful effect: pillows and the plop), bwomp (the bin), click. No new sound names needed.

## 7. Top risks and the probes to make first

1. **Parent's head shows over the backrest** (head ≈ 0.95 vs top 1.05): probe F1 and S4 at 13.5 s; if it shows,
   lower the bench to 0.08 and lean her back 18°.
2. **The wow reads small:** probe S6 at 10.6 / 11.0 / 11.4 / 12.0 in Blender: the folded backrest and the lit nook
   must fill at least 40% of the frame; hinges readable.
3. **Dark nook / section:** measure mean brightness at 11.5 and 13.8 on the graded preview (≥ 150).
4. **Climb reads as a glitch:** animation probes every 0.1 s over 11.3-12.6.
5. **Kids too small in S4:** if the chaos reads small, pull S4 in to (3.4, 0.9).
6. **Coplanar faces:** cushions, lids, hinges and doors all keep 2-3 mm gaps.
7. **Frame-1 hook:** first movement ≤ 0.3 s on the graded preview (dark subfloor not needed: the sofa is big and close).

## 8. Revisions after critic round 1 (score 5/10)

- Wow moved to 11.40-12.70 (1.3 s, 60-67%); S6 starts wider (4.25, 0.85) and cranes up so the nook lights (12.05+) are seen from z ≥ 1.9; the climb starts 0.15 s after the fold settles and stays in the same gliding station; the parent stands at y 1.80.
- Backrest top raised to 1.12; F1 lowered to z 1.45; the parent leans back 18° on a bench whose front is at y 3.22: hidden from F1 and S9 (probe confirmed); her back is about 0.55 m from kid B's through the backrest ("inches apart" in the caption only, not on screen).
- Floor lamp moved to the south-west corner; S7 pushes in from (4.55, 2.85) so the section shows kid B, the backrest and the parent; the end case is cut at 14.30 and restored at 16.30, both while it is off-frame (S6 end: 45° outside the frame edge; S8 start: 51°).
- Kid paths re-routed along y 1.65-1.80 (no teleports, none through the coffee table); kids leave along y 1.65 in S9, ≥ 1.5 m from the lens.
- S2 door moments moved to cols 8 / 9 (base) and col 6 (top), which S2 sees; col 0 stays shut. Doors open 90°, not 100°.
- S8 moved to the east side (kid A at the table's east end); the S7 → S8 swing runs down the east side, clear of the kids.
- The look is a toast to the chin with a head tilt held two beats; book flip and head turns fill 13.5-16.
- Nook and LED light colour about 4000 K (no orange); fill lights hidden from glossy rays.

## 9. Revisions after critic round 2 (score 6/10; the last allowed round)

- Sections 2-4 rewritten from the shot list; `plan_check.py` re-run.
- The parent now sits facing north with her back against the rear of the backrest (daybed, seat 0.15): back to back with kid B, about 0.5 m apart through the backrest, both in one S7 frame (vfov 70, z 1.0, pitch -10).
- S6 split into S6 (the fold, a more oblique front-east crane at vfov 70) and S6b (the climb and the close from the front); the fold lands on the beat at 12.50.
- A thrown toy plane (9.00-9.45) fills the S5 gap; kid B bounces on every beat.
- West toy unit shortened to y 1.30-2.80 so the west end case's books face open floor; top door capped at 85°; swings lengthened to 0.25-0.30 s; S4 pulled in to about 2.3 m from the kids.
- Not taken: the tidy-up hop-back in S9 stays partly off-frame (its sounds carry it); kid A is not in the S7 frame (he is the S8 beat).

## 10. Revisions after review gate 1 (score 6/10)

- The shot list (section 5) was lost in an edit and is restored from the code.
- S6 is now a front three-quarter crane (2.90, 0.75, 1.60) → (2.70, 1.30, 2.25) looking down into the lit nook; the parent climbs at x 1.75, so she never blocks it.
- S6b is low and close, so the backrest closing is the punch; S7 is re-centred with kid B and the parent both whole.
- S5 pushes in on the toast; frame 1 already shows the sofa falling; a pillow flies past the S4 lens; S2 keeps doors 8/9 and top door 6 in frame.

## 11. Revisions after review gate 1 rounds 2-3 (scores 5, 6; the gate's 3 rounds are used)

- S6 (the wow) now looks down from above the sofa back (2.70, 1.45, 1.95) → (2.55, 2.05, 2.35), pitch -38 → -58: the backrest falls toward the lens and the lit nook (blue daybed, tea tray, cushions, glowing shelves) fills the frame beneath it. The nook fill is about 1.7x brighter than before.
- S6b (the climb and the close) is shot from the east side, so the climb and the backrest rising read as silhouettes; kid B leaps in as it closes.
- S7 is tighter (vfov 60, z 1.4); kid B leans back against the backrest, back to back with the parent.
- Frame 1 shows the sofa sharp in mid-frame, falling; the toast is one beat (8.80-9.40).
- Blender check stills at 0.0 / 11.9 / 12.4 / 13.3 / 14.1 / 15.4 s: `progress/blender_test.jpg`.
