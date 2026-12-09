# Homework Mode: render report

Plan L3 (`rooms/homework_mode/PLAN.md`, a copy of `production/plans/L3_homework_mode.md` with section 12 listing every
change). A 3.5 x 3.8 m teen bedroom whose desk wall stands on a 2.2 m oak floor turntable: a tidy study on one face,
a gaming den on the other. The teen spins it to the den, whips it back when the parent comes down the hall with the
laundry, is caught "studying" with the headphones still on, and the parent pulls a second controller out of the
laundry. They play together. Long cut only, 45.0 s, no on-screen text.

Project: `rooms/homework_mode/project.py` (camera, 16 light slots, landing schedule), `hw_geom.py` (geometry),
`hw_story.py` (turntable angle, the two figures, the props they carry).

## Deliverables

- `out/homework_mode_long.mp4`: 1080x1920, 25 fps, 45.0 s, original 120 BPM cue with a 4.5 s silence (27.5-32.0 s)
  for the parent's approach and the whip.
- `out/homework_mode_long_sfx_only.mp4`: the same picture with sound effects only (for trending sounds).
- `out/homework_mode_still.jpg`: 41.0 s, the teen cheering with the controller up while the parent's head drops.
- `rooms/homework_mode/long_metrics.txt`: hh_metrics, per-second brightness and the qa.py sound-sync table.

## Final metrics (`research/hh_metrics.py`, graded `--grade 1.35,0.03`)

| Metric | Final | Target |
|---|---|---|
| motion (median change per 0.2 s) | 9.8 | 7.5+ |
| clear changes | 0.48 | 0.39+ |
| longest still stretch | 0.8 s | 1.5 s or less |
| camera movement | 8.17 | 1.8+ |
| first clear movement | 0.2 s | 0.4 s or less |
| brightness | 168 (every second 151-186) | 138-178, every second 140+ |
| saturation | 0.22 | 0.17-0.38 |
| warmth | 36.0 | 22-57 |
| length | 45.0 s | 44-48 s |

Every target hits (measured on the final encode).

## Shot list (as rendered)

| Time | Shot | What happens |
|---|---|---|
| 0.00-2.80 | S1 high south-east corner, push in | Empty room, the floor ring glowing. A spinning oak-and-birch disc drops and slams into it (0.30), planks ripple outward, the slatted wall slides on (1.00) and rocks, wardrobe, desk, three shelves, sky-to-navy books |
| 3.00-5.80 | S2 low, swinging round the bed | Bed drops, three drawer fronts, mattress, duvet, pillows, aqua throw, floating shelf and its items; the three drawers open, fill with rolled tees, knits and bedding, shut |
| 5.80-8.30 | S3 sliding north along the study face | Pinboard, two more shelves of books, lamp lights, plant, cards, the closed homework book, pen pot, the aqua button; the wall swings 30° and back (the tease) |
| 8.50-11.00 | S4 to the south unit | Chair rolls in; stationery drawer opens and fills; south unit slides on; four lidded boxes hop into the cubbies; the laundry pull-out takes a hamper and hoodie; coral ball, navy blanket |
| 11.20-13.40 | S5 wardrobe to window | Doors open, the rail slides out with six garments, sweater stacks, shoe boxes, rail back, doors shut; blind, sill plant, pencil jar |
| 13.40-16.30 | S6 facing the door | Door slams on, sidelight, bench with trainers, coat pegs; the door opens and the teen walks in and sits |
| 16.30-17.45 | S7 close profile | The book opens, the teen slumps over it, reaches over and presses the button |
| 17.45-19.25 | S8 overhead | Spin 1: the whole wall turns 180° and the den arrives |
| 19.25-21.90 | S9 behind the teen | Arms up; screen picture, LED rows, record on, pegboard hooks, rose headphones on their stand |
| 22.10-24.80 | S10 close on the cubbies | Twelve original eyeless figurines hop in on a rising scale; pegboard items, trailing plant |
| 24.80-27.50 | S11 close at desk height | Drawer pops, the coral controller jumps into the teen's hands, the headphones hop onto the head; playing |
| 27.50-28.45 | S12 the hall (music cuts out) | The parent walks toward the door with a laundry stack, a blue controller corner poking out of it; three footsteps |
| 28.45-29.15 | S13a close on the teen | The jolt, the controller dropped back in its drawer, the slam, the press |
| 29.15-30.80 | S13b high north-east corner, push in | **The wow**: wind-up, the wall whips 186° back in 0.7 s and slams home at 30.40 (67.6%), one bounce |
| 30.80-32.50 | S14 parent's view from the hall | The door opens on the teen holding a coral book up, headphones still on; the laundry stack tilts in; the parent lifts the blue controller and waggles it (music back at 32.0); the teen drops the book and cheers |
| 32.50-36.30 | S15 high south-east | The parent walks in and tosses the laundry on the study desk; spin 3 carries it into the alcove; split screen |
| 36.30-39.10 | S16 over the bed foot | The parent sits on a pouf that rolls in; lights on; both cheer |
| 39.10-42.00 | S17 low south-west, their faces | The teen wins and cheers while the parent's head drops |
| 42.00-45.00 | S18 pull back | Both play and cheer; the camera eases into the exact frame-1 pose, so the video loops |

Storage moments: study shelves, bed drawers, floating shelf, study dressing, stationery drawer, south unit cubbies
and laundry pull-out, wardrobe, door bench and pegs, the den reveal, the figurines, the pegboards, the controller
drawer (three trips).

## Process

- **Previews** (code renderer, 216x384, one record a frame, about 8 min each): 7 runs. I graded each one to the
  Blender look with a tone curve fitted to three Blender stills (`.render/homework_mode/calgrade.py`). The first
  measured motion 5.9 and clear changes 0.19. Most of the fix was faster, pan-led camera sweeps (about 15-20°/s).
- **Gate 1** (fresh reviewer each round, preview contact sheets): 6, 6 and 6 out of 10. Fixes applied after each
  round: a close-up for the panic, a bigger whip, a tighter parent's-view shot, the figurines close, new angles for
  the lights-on and the ending, a bigger glowing button, the parent kept out of spin 3, a coral book held face-on, a
  lower blind, a bigger, more saturated controller, and the faces-on S17.
- **Gate 2** (Blender stills): 6.5. Fixed: a peach-looking disc (paler wedges), a dark ring seam (the brushed-steel
  band reflected the black world, now matte), a black strip at the window sill (overlapping coplanar boxes), the dim
  figurine framing, and the controller blur (slower waggle).
- **Coordinator check**: GO with two fixes. The controller reveal now comes in low and is held still before the
  cheer. A Blender strip of the whip showed about 11 readable mid-turn frames, so the u^1.8 ease stayed.
- **Shared file**: `pipeline/music.py` gained an additive `"mute"` MUSIC key (drums and music silent, sound effects
  untouched). Rooms without the key are unchanged.

## Render

- Blender 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, `--nobevel`, shutter 0.5, `persistent=False`,
  exposure -0.75.
- 1,125 frames in one pass, 07:04-18:12 UTC on 6 Dec: about 11 h, averaging 35 s a frame.
- The session then stopped at the account's weekly usage limit before encoding. The frames survived, and the encode
  ran on 9 Dec.
- **Frame scan** found real black areas, not random glitches, so re-rendering alone did not clear them. Each cause
  was fixed:
  - Hall shot (frames 689-712, 27.6-28.5 s): a wall box behind the built-ins overlapped the room's south wall
    (coplanar faces render black in Cycles). I also made the door lining butt the wall and the sidelight opaque.
    Re-rendered in fresh processes.
  - South-unit shot (269-276, 10.8-11.0 s): the frame edge looked through the open doorway into the unlit hall. The
    hall light is now also on at 10.5-11.3 s; re-rendered.
  - Thin real shadow lines at the door jamb (359-371) and the door head (771-774), 0.4-1.4% of the frame: inpainted
    in the PNGs (OpenCV Telea) rather than re-rendering whole shots.
  - Coordinator's check on the encoded video: no frame has more than 0.5% of pixels under luma 12 (worst 0.45%).
- Files: 49.2 MB and 49.1 MB (crf 17).

## Honest notes

- Gate 1 scored 6/10 in all three rounds, under the brief's 8. Every measured target hits.
- **The parent's-view shot (30.8-32.5 s)**: the window sits behind the teen. From the doorway there is no angle that
  puts the study shelves behind the teen; the lower blind softens it.
- The teen is cut at the left edge of the whip shot.
- The parent's raised arm crosses the lower frame when the controller comes up.
- Frame 1 has no visible sun patch on the floor; the plan wanted one.

## Lessons for next time

- The code-renderer preview overstates motion: one Blender station measured 5.4 against the preview's 6.5 (about
  17% lower). Tune the preview a little past the targets.
- Orbits around a subject barely move hh_metrics. Pans of 15-20°/s do: a station with a 23°/s pan measured 13, while
  a 10°/s orbit measured 6.5.
- Grade previews by fitting a luma tone curve to 3 Blender stills (`calgrade.py`). A guessed ffmpeg eq grade moved
  the motion numbers by about 40%.
- A door lining that overlaps the wall box, and a translucent sidelight, both render black from the hall side.
  Probe every station from both sides of a doorway in Blender before the final render.
- Brushed metal (`metal=1`) on a floor ring reads as a dark seam in Cycles. Use matte pale grey.
- A `until grep -q DONE log` waiter passes at once when the previous run's log still holds DONE. Delete the log
  first.
- The weekly usage limit stopped the session after the frames were finished. The autopipe itself survived, so keep
  the whole tail (scan, encode, push) inside the detached script.
