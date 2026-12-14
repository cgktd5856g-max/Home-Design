# The Tree Is the Stair (short, 18.4 s, 460 frames at 25 fps)

**Pitch.** A tall, empty white family room. A steel pole spikes down; eleven light-oak boards drop onto it on the beat
and stack into a Christmas tree; a star clicks on top. The room fills around it: floor, a storage wall, a loft den on
top of it, a rug, a bench, colourful cubbies, gift drawers, baubles. A child walks in and reaches up at the den: out of
reach. Then every board slides out and turns on the pole, each more than the one below, and the tree becomes a spiral
stair whose top tread meets the loft. The child runs up and flops onto the den cushions, the lights come on, and the
stair twists back into a tree as the camera drifts into the frame-1 pose.

Done means: `out/tree_stair_short.mp4` + `_sfx_only.mp4` (1080x1920, 18.4 s), every second at brightness 140+, the
wow at 10.70-12.35 s (58-67%), no on-screen text, loop seam on the exact frame-1 pose.

Labels: [brief] = from the concept brief / session brief; [judgment] = my call; [check] = verified by a number below.

---

## 1. The room (x east, y north, z up, metres)

| Piece | Where | Notes |
|---|---|---|
| Shell | x 0-3.80, y 0-4.20, ceiling 4.30 | [brief: 3.8 x 4.2, 4.0-4.4 high]. White walls (242,242,240), ceiling (246). Subfloor mid-grey (150) at frame 1 so the plank ripple registers (LESSONS: hook contrast). White studio box around everything. |
| East window | wall x = 3.80, y 0.70-2.90, z 0.55-3.60 | Tall 2.2 x 3.05 m, white frame, two mullions. Main daylight + morning sun slanting onto the subfloor in frame 1. Day backdrop in `separate`. |
| West doorway | wall x = 0, y 0.25-1.05, z 0-2.10 | The child enters here. White lining (gapped 0.5 mm, no overlap), pale hall + fill light beyond. |
| Round den window | north wall, centre (2.70, 4.20, 3.05), r 0.30 | Small round window above the den cushions [brief]. |
| **Pole** | centre (1.90, 2.52), r 0.036, z 0-2.86 | Matte mid-grey steel (150,152,156) so the hook reads (R2), floor plate r 0.10 x 0.012. Star on top. |
| **11 boards** | board k: L = 1.64 - 0.094k (1.64 ... 0.70), 0.26 deep, 0.045 thick, top z = 0.22 + 0.20k (0.22 ... 2.22) | Light oak (226,202,168). Each board's centre line runs 0.17 m south of the pole axis (it slides through a steel collar bracket clamped to the pole). Under each board: a 40 mm pale-steel slide rail along its length. On the pole: a collar ring (r 0.034-0.056, 50 mm tall) with a bracket arm under the rail. |
| Star | on pole top, centre z 2.97 | Five-point prism, 0.24 across, matte pale brass (214,184,120); a glow twin switches on at the payoff. |
| **Storage wall** | x 0.01-3.79, y 3.60-4.19, z 0-2.30 | White. 5 columns x 0.756 m. Row 0: recessed plinth 0-0.08. Row 1: 5 deep gift drawers z 0.08-0.52 (oak fronts, 3 mm gaps). Rows 2-4: open cubbies z 0.54-1.12, 1.14-1.72, 1.74-2.30. |
| **Loft deck** | x 0-3.80, y 3.25-4.20, top z 2.42 (slab 2.34-2.42) | Oak fascia 2.30-2.42 on the front edge. Overhangs the storage wall by 0.35 m. Underside LED strip (fill) lights the cubbies. |
| Loft rail | y 3.27-3.31, z 2.42-2.98 (0.56 high), white | Two sections: x 0.05-1.45 and x 2.05-3.75. **Landing gap x 1.45-2.05** where tread 10 arrives. |
| Den | on the deck | Mattress pad x 2.05-3.40, y 3.45-4.15, 0.10 thick; 3 cushions (muted cranberry 168,76,88 x2, white x1); reading lamp at (3.55, 3.95); low book ledge along the north wall x 0.30-1.60; a basket; string lights along the rail top. |
| Bench | west wall x 0-0.52, y 1.20-3.10, seat 0.45 | White box, 3 oak drawers facing east (blankets, toys), pale-grey cushion pad + 2 small cushions. |
| Round rug | centre (1.95, 2.05), r 1.30, z 0-0.012 | Pale grey-blue with white stripes. Lands at 5.25 s: the big floor colour (LESSONS). |
| Gifts under tree | SE quadrant: x 2.66-3.36, y 1.50-2.10, all <= 0.28 tall | 3 wrapped boxes (white + cranberry ribbon, pale blue-grey + white ribbon, cranberry + white ribbon). [check] 0.12 m clear of board 0's sweep. |
| Floor | 14 oak plank strips along y, 0.271 wide | Land from the pole outward, 3.25-3.65 s. |

**Palette.** White / pale-grey shell, light oak, matte pale-grey steel, one muted accent: cranberry (168,76,88) on the
den cushions, 1/3 of the baubles and the gift ribbons [coordinator]. Colour from filled storage: cubby boxes in muted
denim (118,146,178), mustard (214,172,84), soft teal (108,158,156), terracotta (204,124,96), dusty lilac (170,150,186),
pale grey; a book gradient; toys. No cream, no orange cast, no dark wood. Grade warmth about 0.02.

## 2. The mechanism (the wow) [check: rooms/tree_stair/mech.py + check_sweep.py]

- **Tree mode:** all boards centred east-west on the pole, centre line 0.17 m south of it: from the south they read as a
  flat stacked triangle with the pole and star rising behind.
- **Stair mode:** board k turns **alpha_k = 90 + 18k degrees anticlockwise** (90 at the bottom ... 270 at the top) and
  slides along its length so its east end sits 0.10 m past the pole axis: the west part becomes a tread pointing at
  270 + 18k degrees (bottom tread points south into the room, top tread points north at the loft). Rigid boards,
  visible collars, visible rails: it reads as a machine, not a morph.
- **Timing:** board k starts at 10.70 + 0.075k, moves for 0.90 s with a smootherstep, then a 1.5 deg settle. A 3 deg
  wind-up the other way in the 0.14 s before each board starts. Bottom board done 11.60, top done 12.35.
- **Untwist:** top board first, board k starts at 16.20 + 0.06(10 - k), 0.95 s each; all back by 17.75.
- **Treads in stair mode** (tip, walk point at the given radius, top z):

| board | tread dir | tip (x, y) | walk point | z |
|---|---|---|---|---|
| 0 | 270 | (2.07, 0.98) | (2.07, 1.52) | 0.22 |
| 1 | 288 | (2.51, 1.20) | (2.33, 1.74) | 0.42 |
| 2 | 306 | (2.83, 1.53) | (2.48, 2.01) | 0.62 |
| 3 | 324 | (3.02, 1.92) | (2.52, 2.28) | 0.82 |
| 4 | 342 | (3.06, 2.32) | (2.45, 2.52) | 1.02 |
| 5 | 0 | (2.97, 2.69) | (2.40, 2.69) | 1.22 |
| 6 | 18 | (2.78, 2.98) | (2.32, 2.84) | 1.42 |
| 7 | 36 | (2.51, 3.18) | (2.20, 2.95) | 1.62 |
| 8 | 54 | (2.23, 3.26) | (2.06, 3.02) | 1.82 |
| 9 | 72 | (1.95, 3.23) | (1.89, 3.05) | 2.02 |
| 10 | 90 | (1.73, 3.12) | (1.73, 3.02) | 2.22 |

  Treads run 0.60 m (top) to 1.54 m from the pole axis [brief: >= 0.6]. Walk points sit 1.00-0.50 m from the pole.
  Deck top 2.42 = one more 0.20 rise above tread 10; tread 10's tip stops 0.13 m short of the deck edge (y 3.25), in the
  rail gap (x 1.45-2.05).
- **Swept-area check** (every board, 101 steps of the twist, its z band against each obstacle's z band), closest:
  gifts 0.12 (board 0), the child's standing spot 0.17 (board 0), storage wall 0.27 (board 8), bench 0.47. Nothing
  else within 0.5 m. Boards never reach deck height (top tread 2.22 < deck underside 2.34).
- **Child head vs loft:** on treads 5-10 the head is above the deck underside; the body's north edge stays at
  y 2.84-3.20, south of the deck edge 3.25 [check].
- **Collars** sit fully below each board's rail (ring top 15 mm under it), so they never meet a sliding board.
- **Spiral headroom:** treads k+2 and above start 19.5 deg ahead of the walk point; the child's body spans +/-13 deg at
  r 0.45, so only the next tread (the step) is in front of the shins.

## 3. Storage moments (7)

1. Cubbies: coloured bins and 3 toys pop into 10 open cubbies, 0.065 s apart (4.45-5.10), right after the wall lands,
   so colour is on screen from 4.5 s (critic round 1).
2. Books slide into five cubbies as gradient rows (5.85-6.25, riffle).
3. Gift drawers: the 5 bottom drawers ripple open (6.40-6.64), wrapped gifts drop in (6.72-6.98), ripple shut (7.15-7.39).
4. Baubles: 16 baubles hop onto the board ends just after each board lands (0.35-2.19), so the stack reads as a
   Christmas tree (taper + baubles + star) from the first second [coordinator].
5. Den: mattress pad, cushions, lamp, books on the ledge, a basket, string lights (7.75-8.70).
6. Bench drawers: three open, folded blankets drop into two, and close (5.30-5.95).
7. Gifts under the tree (9.05-9.35, seen in S6 as the child walks in).

## 4. Lights (fixed slots; off = zero)

| Slot | Light | When |
|---|---|---|
| 0 | Sky through the east window (rect, -x) | always, 1.0 |
| 1 | Sun: small far rect between window and backdrop, slanting a beam onto the subfloor | always |
| 2 | South fill (camera side, big soft rect, +y) | always |
| 3 | Ceiling bounce (down) | always |
| 4 | Hall fill beyond the doorway | always |
| 5 | Under-deck strip, facing down onto the cubbies | from 0 (fill, hidden from reflections) |
| 6 | Den fill, 2x the room level, over the deck | always (fill) |
| 7 | Den lamp (warm white) | 16.05 on |
| 8 | Star glow (small sphere) | 15.45 on |
| 9 | Board string lights: one rect at the tree, scaled by the count of lit boards | 15.50-16.00 ripple |

Emissive pieces switch with them (star glow, 11 bulb strips, lamp shade, rail string lights). Daylight stays at 100%:
the payoff is lights on top of day, never a dusk (LESSONS: every second 140+).

## 5. The figure

- One `child` (1.15 m) in muted denim blue (124,152,184) so it reads against the white room and pale rug (R2). No adult [judgment: lean; the brief makes it optional].
- 8.60 appears in the west doorway at (-0.30, 0.70), walks to **(1.20, 0.90)** by 9.90 (west of the stair line, 0.17 m
  clear of board 0's sweep), turns to face the den (yaw 13: at the loft, not the star, so it doesn't echo #4 Advent
  Stair), reaches up on tiptoe 10.00-10.42 (`reach_both`, ankles -28), slumps 10.58, stands still through the twist.
- 12.55-15.45 climbs, one step every 0.20 s: two floor steps to (1.55, 0.95) and (1.92, 1.05), then the 11 walk points
  in the tread table (step_up / mirror alternating, floor = the tread top, yaw along the step), then onto the deck at
  (1.75, 3.47).
- 15.45-15.80 walks across the deck to (2.50, 3.78); 15.80-16.00 sits (`sit_floor`, on the pad top 2.52) facing
  south-west over the rail.
- Off every board before the untwist (16.20) [check]. No camera within 0.85 m of any figure position.

## 6. Shot list (13 stations, glide in every one, swings 0.10-0.20 s)

`P(x, y, z) -> look-at`; vfov 85. The camera never holds; the shortest glide is 0.95 s. Framing checked with a pinhole
projection (1080x1920) and code-renderer probes; revisions from critic round 1 marked (R1).

| Station | Time | Start pose -> look-at | End pose -> look-at | Glide |
|---|---|---|---|---|
| S1 (F1) | 0.00-1.55 | (2.45, 1.10, 1.15) -> (1.90, 2.52, 0.60) | (2.30, 1.20, 1.75) -> (1.90, 2.52, 1.30) | close on the pole base, crane up with the boards |
| S2 | 1.75-3.40 | (1.05, 0.75, 1.30) -> (1.90, 2.50, 1.10) | (1.15, 0.85, 2.45) -> (1.90, 2.55, 2.30) | crane up the tree |
| S3 | 3.60-5.60 | (3.45, 0.25, 2.30) -> (1.50, 2.90, 1.00) | (3.55, 1.10, 2.10) -> (2.30, 3.60, 1.30) | wide from SE corner, round onto the filling cubbies |
| S4 | 5.75-6.35 | (3.05, 2.30, 1.55) -> (3.05, 3.60, 1.45) | (2.95, 2.65, 1.50) -> (2.85, 3.60, 1.45) | push in on the books |
| S4b | 6.45-7.60 | (3.20, 2.70, 1.15) -> (2.00, 3.75, 0.25) | (2.45, 2.72, 1.15) -> (1.00, 3.75, 0.25) | slide along the open gift drawers, looking in |
| S5 | 7.75-8.75 | (3.20, 1.60, 3.10) -> (2.30, 3.70, 2.50) | (2.95, 2.70, 3.95) -> (2.45, 3.85, 2.50) | crane up over the rail into the den |
| S5b | 8.85-9.55 | (1.85, 1.55, 1.30) -> (0.00, 0.65, 0.95) | (1.95, 1.75, 1.40) -> (0.20, 0.75, 0.95) | the child walks in through the doorway |
| S6 | 9.65-10.60 | (0.15, 0.25, 1.70) -> (2.20, 2.20, 1.30) | (0.22, 0.25, 1.85) -> (2.20, 2.25, 1.35) | side-on reach: hands 380 px below the deck fascia |
| S7 WOW | 10.68-12.55 | (1.00, 0.20, 2.10) -> (2.15, 2.45, 1.20) | (0.60, 0.60, 2.20) -> (2.10, 2.50, 1.35) | south-west, 2.1-2.2 m high, orbiting clockwise against the twist; the whole helix, tread 0 to the deck gap, in frame |
| S8 | 12.70-15.35 | (0.45, 1.75, 1.10) -> (1.60, 1.20, 0.90) | (0.50, 0.90, 1.75) -> (1.95, 2.75, 2.25) | on the child from the first step, crane up and back so the loft stays in frame |
| S9 | 15.45-16.25 | (0.50, 0.70, 3.00) -> (2.20, 3.00, 1.90) | (0.70, 0.90, 2.90) -> (2.20, 3.00, 1.80) | high and wide: the whole tree, the star and the den |
| S10 | 16.35-18.40 | (0.85, 0.30, 2.30) -> (1.90, 2.50, 1.30) | **F1 exactly** | drift down into the frame-1 pose during the untwist |

Review gate 1 (fresh reviewer on the contact sheet each round): round 1 6.5, round 2 6.5, round 3 see progress/.

### Every 0.5 s

| t | Station | What lands / moves | Sound |
|---|---|---|---|
| 0.0 | S1 | empty room, sun on grey subfloor, camera already pushing in | music from bar 1 |
| 0.02-0.16 | S1 | **pole spikes down from above the frame** | deep + clunk at 0.16 |
| 0.25 | S1 | board 0 (1.64 m, 73% of the frame width) drops onto the pole: the hook (R1) | clack + pluck 0 |
| 0.5-1.5 | S1 | boards 1-5, every 0.25 s on the 8th notes, two baubles hop onto each, camera craning up | clacks rising, pips |
| 1.75-2.75 | S2 | boards 6-10, crane up | clacks rising |
| 3.00 | S2 | star clicks onto the pole top | tink + chime2 |
| 3.25-3.65 | S3 | 14 plank strips ripple out from the tree | ticks / clacks |
| 3.95 | S3 | storage wall drops (1.0 m) | thud (big) |
| 4.20 | S3 | loft deck + fascia drop | thud |
| 4.40-4.46 | S3 | rail sections drop | tink x2 |
| 4.45-5.10 | S3 | **colour: bins and toys pop into the cubbies** (R1) | pips |
| 4.08 | S3 | bench drops in on the west wall | thud |
| 5.05-5.22 | S3 | bench pad and cushions | thud, ticks |
| 5.25 | S3 | round rug spreads under the tree | swish |
| 5.30-5.95 | S3/S4 | bench drawers open, blankets drop in, shut | zip, ticks, thud |
| 5.85-6.25 | S4 | books slide into five cubbies | riffle |
| 6.40-7.54 | S4 | gift drawers open, gifts drop in, drawers shut | zip, ticks, thud |
| 7.75-8.52 | S5 | den: pad, 3 cushions, lamp, ledge, books, basket | thud, ticks, tink, clack, riffle |
| 8.60-9.90 | S5/S6 | child walks in from the west door | soft steps |
| 9.05-9.35 | S6 | 3 gifts drop under the tree | thud, ticks |
| 10.0-10.45 | S6 | child reaches up on tiptoe at the den: out of reach | bwomp (the playful beat) |
| 10.30-10.70 | S6/S7 | drums hush; each board winds up 3 deg | creak + hum start |
| 10.70-12.35 | **S7 WOW** | boards slide and turn bottom to top into a spiral stair; camera orbits the other way | 11 rising plucks + clacks; clunk + deep at 12.35 |
| 12.55-15.45 | S8 | child steps across and climbs 11 treads, one every 0.20 s | soft tick per step, drums back |
| 15.45-16.00 | S8/S9 | crosses the loft, flops onto the cushions | thud |
| 15.45 | S9 | star glows | chime |
| 15.50-16.00 | S9 | board lights click on bottom to top | rising plucks |
| 16.05-16.10 | S9 | den lamp, rail string lights | chime2 |
| 16.20-17.75 | S10 | stair twists back into the tree, top first | plucks, clunk at 17.75 |
| 17.75-18.4 | S10 | camera settles into the frame-1 pose | last bar resolves |

About 195 sound events in 18.4 s.

## 7. Music and sound

- `music.json`: bpm 120 (beat 0.5 s: boards land on 8th notes), the **whole default MUSIC dict copied in** plus
  `hush: [[10.30, 10.70]]` (drums drop out for the wind-up) [coordinator]. Boards land on 8th notes from 0.25 s.
- Existing kinds only: deep, clunk, clack (f0 rising per board), pluck_step (notes 0-10), tink, chime, chime2, thud,
  tick, pip, zip, riffle, swish, creak (dur 1.6), bwomp (playful), roll. No new sound names [judgment: none needed].

## 8. Top risks and the probes to make first

1. **The twist reads as a morph or a blur.** Probe stills at 11.0, 11.5, 12.0 from S7 in Blender: collars and rails
   must read; boards must stay rigid and distinct.
2. **The climb looks janky.** Probe 12.8, 13.4, 14.0, 14.5 from S8 (feet on treads, no limb through a board).
3. **Dark cubbies under the deck / dark den.** Per-second brightness on the preview; the under-deck strip and den fill
   are ready to raise.
4. **The hook doesn't register** (the pole is thin): board 0 lands at 0.25 s and carries it; check first-move on the
   graded preview.
5. **Black seams** where collars meet the pole, rails meet boards, the rail meets the fascia: 0.5-1 mm gaps everywhere.
6. **Wide shots too small in the tall room.** Probe every station start and end with `ROOM_REST`.

## 9. Plan gate

Two critic rounds (fresh subagents, plan + brief + the bar only; round 2 also saw probe sheets): **6/10 and 6/10**.
All fixes applied: hook on board 0 at 0.25 s, colour from 4.45 s, cubby shots clear of the tree, the reach-up filmed
from high behind so the hands sit far below the fascia, an eye-level wow orbit that shows tread 10 meeting the deck,
a 0.25 s hold on the finished stair, a slower climb with a floor step, the den shot above the rail, a denim-blue child,
a darker pole. The 2-round cap is reached; the measured preview decides from here (LESSONS).

## 10. Changes from the concept brief

- Loft at 2.42 m (brief: 2.2-2.4) so that 11 treads of 0.20 m land one rise below it.
- Boards slide through an offset collar (the brief's second option), so every tread starts at the pole.
- No adult figure (optional in the brief).
