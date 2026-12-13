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

## 2. Moving parts and their swept areas (checked by `plan_check.py`, output in `plan_check.txt`, 0 failures)

| Part | Pivot / rail | Travel | Timing, ease | Swept area check |
|---|---|---|---|---|
| Backrest | axis x at (y 2.71, z 0.52) | 0 → 90° forward | opens 10.60-11.40 (0.8 s, smooth-in, heavy ease-out with a 2° settle bounce); closes 12.30-12.72 (ease-in-out) | sweeps y 2.18-2.95, z ≥ 0.52: never below the seat top, never into the nook (y ≤ 2.95); 0.30 m clear of the parent's chest at y 1.72. |
| Throw pillows | fly | arcs to the rug | out 7.00 / 7.20; back 16.70 / 16.95 | clear of the coffee table (arc apex 0.9 m). |
| Coffee-table lid | axis x at (y 1.35, z 0.38) | 0 → 70° | 15.00-15.25 open, 15.85-16.05 shut | front edge never moves south of y 0.85; kid A stands at y 0.60 (+0.13). |
| Seat lid (W cushion) | axis x at (y 2.71, z 0.52) | 0 → 65° | 15.20-15.45 open, 15.95-16.15 shut | front edge rises to y 2.40, z 1.19; kid B at y 1.72 (+0.13). Parent is behind the closed backrest. |
| Base doors col 0 / col 8 | vertical hinges at x 0.02 / 4.02, y 3.84 | 0 → 100° | 3.50-3.95 / 3.70-4.15 (pop open full, slam) | col 0 tip clears the toy unit by 0.16; col 8 clears the east end case by 0.14 and the lamp by 0.39. |
| Top door col 3 | horizontal hinge at its top (z 2.68) | 0 → 95° up | 3.95-4.25 | above everything. |
| East end case | hidden 12.80-14.80 (cut-away) | | | the camera never sees the swap: it happens during the S6→S7 swing (12.70-12.90), facing away. |

## 3. Lights (fixed slots; off = zero)

| Slot | Light | Level / state |
|---|---|---|
| 0 | east window sky (rect in the window, faces -x), always sampled | daylight 100% all video |
| 1 | west window sky (faces +x), always sampled | 75% |
| 2 | south fill (wall-size rect at y -0.85, faces +y) | fill (hidden from reflections) |
| 3 | ceiling bounce (faces down) | fill |
| 4 | nook fill: rect 2.4 x 0.6 at z 2.4 over the nook, faces down, warm white | 0 until 10.75, then 2x the room LED level (ramps 0.15 s); this is the "lit nook" |
| 5 | nook LED strip under the 0.72 shelf | ripples on 10.85 |
| 6 | nook reading lamp bulb (sphere) | on 11.00 |
| 7 | storage-wall cubby LED line (under the 1.00 shelf, x 0-5) | on from 2.3 (part of the fill), warm |
| 8 | cut-away fill (rect east of the nook, faces -x) | 12.80-14.80 only, keeps the section ≥ 150 |
| 9 | floor lamp bulb | 16.6 on (small) |

## 4. Figures and their paths (`plan_check.py` PATHS; figures never in a moving part's path)

- **Kid A (blue):** in at the west door 6.40 → (0.55, 0.95) → toy unit (0.80, 2.10-2.20), tips the coral bin
  7.00-7.30 (toys spill onto the rug), runs arms-up to (2.20, 0.45) 7.9-8.3, plays around the south-west (1.0, 0.7)
  8.3-12.6 (out of S6's sight line, behind the camera's left), 12.75-12.95 runs to (2.95, 1.66) and crouches looking
  under the sofa (S7), 14.8-15.0 runs round the table's east end to (2.25, 0.58), lifts the coffee-table lid
  15.00-16.05, runs out 16.3-17.5 (lane y 0.80).
- **Kid B (yellow):** in 6.55 (lane y 0.50) → (1.35, 1.62) → (1.90, 1.70) grabs and throws both throw pillows
  7.00 / 7.20, climbs onto the sofa seat at (1.45, 2.30) and bounces 8.1-10.0 (z bob 0.08 m at 2 Hz, arms up), jumps
  off west at 10.0-10.25 to (0.85, 1.55) (well before the backrest moves at 10.60), 12.45-12.85 hops onto the east seat
  cushion at (2.65, 2.40) and plops down seated facing south, back against the backrest (S7: turns head left/right),
  15.05 stands at (1.75, 1.72) and lifts the seat lid 15.20-16.15, shrugs, runs out 16.3-17.8 (lane y 0.50).
- **Parent (warm grey, mug of tea in her right hand, a mug that rides the hand):** in at the west door 7.20, walks
  to (1.20, 1.60) by 8.10, turns to face the S5 camera and lifts the mug an inch (the complicit look) 8.40-9.20,
  walks to (2.30, 1.72) facing north 9.30-10.20, waits while the backrest folds (10.60-11.40), climbs: steps onto the
  folded backrest (feet z 0.76, root y 2.30) 11.30-11.65, onto the back frame (z 0.52, y 2.83) 11.65-11.95, down
  into the nook (y 3.25) 11.95-12.25, turns 180° and sits on the bench (seat 0.12) at (2.30, 3.55) 12.15-12.55.
  Seated: leans back 12°, mug sip cycles (arm up 0.4 s, down 0.6 s) from 13.3; an open book on her lap from 12.6.
  Head top ≈ 0.93-0.96, under the backrest top (1.05): hidden from the room's eye lines (probe from F1 and from kid
  B's eye).
- Kids' "running" is a fast walk: 1.3x stride, arms up (sh 140°), toys in hand (a plush in B's hand, a toy plane in
  A's), no run cycle.

## 5. THE SHOT LIST (revised after critic round 1; 19.0 s, 475 frames)

Stations (pose = (x, y, z, yaw, pitch); yaw 0 = looking north, 90 = east; vfov 85 unless given). Swings of
0.20 s join them (smoothstep with a 2° lift). S9 ends on F1 moving along the same line and speed as S1 (the loop).

| Station | Time | Start pose → end pose (glide) | vfov | Looks at |
|---|---|---|---|---|
| S1 hero front | 0.00-2.10 | F1 (2.25, 0.10, 1.45, 0, -13) → (2.25, 0.40, 1.42, 0, -15): push-in | 85 | sofa, storage wall, coffee table |
| S2 cubbies + doors | 2.30-4.30 | (2.00, 0.95, 1.85, 12, -4) → (2.85, 1.10, 1.80, 18, -5): slide east | 78 | storage wall cols 3-9, base doors 8/9, top door 6 |
| S3 toy wall | 4.50-6.20 | (1.75, 1.15, 1.30, -62, -16) → (1.60, 1.95, 1.22, -78, -14) | 72 | toy unit, window, west end case |
| S4 chaos | 6.40-8.40 | (3.95, 0.55, 1.50, -64, -18) → (3.75, 0.95, 1.45, -70, -16) | 85 | door, rug, sofa, toy unit |
| S5 complicity | 8.60-10.60 | (2.95, 0.45, 1.42, -56, -6) → (2.80, 0.65, 1.40, -46, -8) | 70 | the parent face-on (toast 8.80-9.80), kid B bouncing behind |
| S6 WOW + climb | 10.80-14.30 | (4.25, 0.85, 1.70, -50, -20) → (4.50, 1.40, 2.15, -63, -22): crane up + orbit, against the backrest falling toward the lens | 75 | backrest, hinges, the nook lighting up, the climb in profile |
| S7 cut-away (cover) | 14.50-16.10 | (4.55, 2.85, 1.20, -88, -5) → (4.20, 3.00, 1.14, -84, -4): push-in | 85 | the section: kid B on the sofa, backrest, the parent in the lit nook, storage wall |
| S8 search | 16.30-17.40 | (4.20, 0.30, 1.50, -55, -20) → (4.05, 0.55, 1.45, -50, -18) | 80 | kid A at the coffee-table lid (east end), kid B at the seat lid |
| S9 final → loop | 17.60-19.00 | (2.25, -0.10, 1.47, 0, -12.2) → F1 | 85 | the tidy room |

| Time | Station | What lands / moves | Sound |
|---|---|---|---|
| 0.0-0.3 | S1 | empty white room, oak floor. 0.06-0.30 the 2.5 m sage sofa base slams down from 1.9 m, 1.9 m from the lens (squash and settle) | deep + thud |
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
| 8.6-9.8 | S5 | the parent turns to camera and toasts: mug to her chin, head tilted, two beats (8.80-9.80); B bounces on the sofa behind on every beat | chime2 8.85, pluck 9.35, pips 8.5/9.0/9.5/10.0 |
| 9.9-10.6 | S5 | she walks to the sofa centre; B jumps off 10.20-10.45 | steps |
| 10.8-11.4 | S6 | she leans in and pushes the backrest (click 11.05) | click |
| **11.40-12.70** | **S6 WOW** | **the whole 2.1 m backrest folds forward on three steel hinges (1.3 s, slow start, heavy landing, 2.5° settle) as the camera cranes up; the nook lights ripple on 12.05 / 12.20 / 12.35 (fill, shelf LED, lamp): bench, cushions, books, lamp, plant, tea** | creak (1.25 s), pluck_step x2, chime, clunk + deep 12.70 |
| 12.85-13.95 | S6 | she climbs over: onto the folded backrest (z 0.76), onto the back frame (z 0.52), down into the nook, turns and sits | tick, tick, thud, pip |
| 13.9-14.3 | S6 | the backrest closes (0.38 s); kid B walks in along the sofa front | clunk 14.28 |
| 14.3 | swing | east end case cut away (off-frame) | |
| 14.5-16.1 | **S7 cut-away** | B hops up and plops onto the sofa 14.60, head turning left/right on the beat; the parent sips (14.90, 15.80), flips her book 15.35, inches behind B through the backrest; drums hush | boing, ticks, pips, riffle |
| 16.3-17.4 | S8 | A lifts the coffee-table lid 16.35, B the seat lid 16.45 (plush, blankets); nothing; lids slam 17.25 / 17.30; shrugs | swish x2, thud x2 |
| 17.6-19.0 | S9 | kids run out along y 1.65; pillows fly back 18.05 / 18.25; spilled toys hop back 18.35-18.59, bin rights itself 18.78; floor lamp on 17.80; push-in to F1 | click, pips, pluck_steps, thud |

The wow is at 60-67% of the runtime (11.40-12.70) and the climb plus the close run on to 14.3 in the same gliding station.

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
