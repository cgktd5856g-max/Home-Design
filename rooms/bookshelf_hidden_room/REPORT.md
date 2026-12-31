# How a Bookshelf Becomes a Hidden Room (V6): report

## Files
- `out/bookshelf_hidden_room_long.mp4`: the main cut with voice, music and sfx. 1080x1920, 25 fps, 39.4 s, 36 MB.
- `out/bookshelf_hidden_room_long_voice_sfx.mp4`: the same cut with voice and sfx only, no music, for adding a platform sound.
- `out/bookshelf_hidden_room_still.jpg`: a still from the final wide at 38.6 s.
- `rooms/bookshelf_hidden_room/final_metrics.txt`: hh_metrics, per-second brightness and the qa sound-sync table.
- Caption, for the post only (never on screen): "This bookshelf hides a whole room 🤫📚 Would you build one? #secretroom #homedesign #howitworks #satisfying #3danimation"

## What was built
A narrated explainer of about 40 s. A living room has a full-wall bookshelf (built-in units on either side of a pivoting shelf door), and behind it is a wasted closet that becomes a packed den.

**The rooms**
- Living room: a pale-grey shell, light oak and dusty sage as the one accent. A sage sofa, a striped sage rug, a round marble coffee table, a floor lamp, a bench, art, and a window with blinds and sun from the west.
- Den (1.7 x 3.3 m): a reading nook with drawers full of blankets and games, a desk with a monitor and a pegboard, shelves, and a tall cubby unit with 21 filled cubbies. LED coves, a rug, a pouf, a basket and plants.

**The build, as an x-ray explainer**
- The wall fades to its studs and shows the empty closet.
- The old door and its lining pop out.
- A steel frame, floor plate and 8 bolts go in, then the pivot hinge, then a test swing of the bare frame with a blue path on the floor.
- The shelf door assembles, and the books fill it in a cascade.
- One book is the lever: an x-ray of the latch shows the cable, the pulley, the spring and the bolt, in slow motion.
- The den fills piece by piece, the lights come on, and the shelf closes flush.

**The woman** (look top, white bottoms, long dark hair) opens the shelf in the hook, pushes the door with one hand and ends reading in the nook. She holds an open book that follows her hands.

**Narration**
- Kokoro am_michael, speed 1.1, 9 lines (voice.json).
- 0.25 s of silence before "Lights on."
- Original music (120 bpm, plucks, a hush under the latch shot).
- Every landing, cut and mechanism has a sound.

**Poly Haven CC0 models**: plants, a vase, an apple, a desk lamp, a basket and a candlestick. They are listed in CREDITS.md.

## Shot list (as rendered; a hard cut on every line)
| Time (s) | Voice | Shot | What happens |
|---|---|---|---|
| 0.00-1.76 | "How does a plain bookshelf..." | hook, close behind her, pulling back | she tips the lever book and the whole shelf swings into the lit den |
| 1.76-3.90 | "...become the door to a secret room?" | wide from the living room | the shelf finishes its swing; she walks into the den |
| 3.90-5.20 | "Behind this wall," | before: the plain wall with the old closet door | slow push |
| 5.20-6.94 | "there's a closet nobody uses." | x-ray | the wall fades to its studs (4.66-5.22); the empty closet |
| 6.94-8.30 | "Wasted space." | overhead | a pale-grey glow on the wasted floor |
| 8.30-9.78 | "The old door comes out," | the doorway | the knob jiggles, the door and its lining pop out |
| 9.78-11.62 | "and a steel frame goes in." | 3/4 on the opening | posts, head and floor plate land; 8 bolts click on |
| 11.62-14.08 | "At the bottom, a heavy pivot hinge." | low close-up, slow | the pivot seats (clunk), 4 screws |
| 14.08-16.20 | "That's what lets the whole shelf swing." | near overhead | the bare frame test-swings, with a blue path on the floor |
| 16.20-18.08 | "The shelf is built as a door:" | 3/4 front | back panel, five shelves, the book cascade |
| 18.08-20.96 | "strong, but light enough to open with one finger." | 3/4 | the lever book pops in; she pushes with one hand; the door glides open and shuts |
| 20.96-21.85 | "And the trick?" | fast push-in to the lever | riser |
| 21.85-23.70 | "One book is a lever." | close | the header, the free stile and the end panel fade (x-ray); the books in front stay at 30% |
| 23.70-25.53 | "Pull it, and a hidden latch lets go." | macro, slow motion | the book tilts, the cable glows blue, the bolt slides back (click 24.76), ding, the door cracks open |
| 25.53-26.30 | "Behind it, the room fills up:" | x-ray from the south-east | the door swings open, the junk pops away, the rug lands |
| 26.30-27.34 | (same line) | the den's north end | the tall cubby unit, 21 cubbies fill, pouf, basket, lamp |
| 27.34-28.55 | "a reading nook," | low on the nook | the bench and cushions land; the drawers open full and shut |
| 28.55-30.56 | "a desk, and shelves for everything." | wide x-ray | desk, monitor, pegboard, shelves and books; she walks in and sits reading |
| 30.56-32.05 | "Lights on." | the den, orbiting | 0.25 s music stop, then the LED coves and lamps come on |
| 32.05-34.06 | "And when it closes, nobody can tell it's there." | the living room | the shelf swings shut flush (32.10-32.90); the x-ray fades out (33.0-33.5) |
| 34.06-38.55 | "From outside, it's just a bookshelf. Would you build one?" | living-room wide, pushing drift | one book slightly out |
| 38.55-39.40 | (none) | drift into the hook's first frame | loops |

## Final metrics (long cut)
All hh_metrics targets pass:

| Metric | Value |
|---|---|
| dmed | 9.7 |
| s10 | 0.48 |
| calm | 1.6 |
| camera | 11.17 |
| fb | 0.2 |
| lum | 163 |
| sat | 0.23 |
| warm | 33.2 |
| len | 39.4 |

- Per-second brightness ranges from 142 to 186. The lowest second is 142, at 25 s.
- One near-still stretch of 0.8 s or more: 8.9-9.7 s, the door popping out.
- No black frames. One frame has a dark patch of 0.53%, at 28.44 s. I looked at it: it is the natural shadow in the gap between the open drawers.
- Sound sync: every landing has a sound within about 10 ms. The few larger offsets are on lead-in risers and whooshes, which run longer by design.

## Render time
- Main pass: 985 frames at 720x1280, 16 samples with adaptive 0.04, bounces 4,2,2, no bevel. It took 14 h 02 min (03:05-17:07 UTC), about 51 s a frame.
- Fix pass: 64 x-ray fade frames re-rendered with 32 transparent bounces. It took 1 h 54 min, about 107 s a frame.
- Scan, encodes, metrics and pushes: about 40 min in all.
- The whole run took 16 h 46 min of wall time. No money was spent.

## Review gates
- Gate 1 (preview): 6.5, then 7.5, then 8. Passed in round 3.
- Gate 2 (Blender look test): 6.5. Its fixes were applied and checked in Blender stills.
- The coordinator review gave 4 fixes, all applied before the final:
  - a pale-grey wasted floor;
  - books at 30% in the latch x-ray;
  - a pushing final wide that loops to the hook;
  - brightness kept at 140 or above.

## Honest notes
- **The first final had black frames.** With the original 4 transparent bounces, the x-ray fade frames (at 5.2, 22.8, 26.0 and 33.0 s) went partly or fully black, and second 25 dropped to 126. The pipeline's automatic re-render at the same settings did not fix them, because the failure is deterministic. I raised transparent bounces to 32 and re-rendered all 5 fade windows; the pushed files are the fixed ones.
- **The hook's opening gap is hard to see.** For its first 0.5 s, the gap opening behind the book is blocked from the hook camera by the fixed south shelf run. The swing reads clearly from the wide at 1.8 s.
- **The woman has no face.** She is the kit's faceless figure. Her head turns to the book so the pose reads.
- **The code preview's lum and sat readings were off.** The preview washes out, so its lum (186) and sat (0.16) read wrong; the Blender final is in range.
- **The encode lifted 31 frames slightly** (gamma 1.023 at most) toward 148.

## Lessons for next time
- **Transparency limit.** With transparent_bounces 4, see-through layers render black once more than 4 of them stack: x-ray fades through shelves full of books go fully black. Set it to 32 for any room with x-ray fades. It only costs time on frames with see-through layers, about 2x there.
- **Look test of a fade.** Render one frame from mid-fade in the Blender look test, not just the fully on and fully off states. The look test missed this problem because it only had those.
- **Black-frame re-render.** The autopipe scan re-renders flagged frames at the same settings. That cannot fix a deterministic failure, so check `final_metrics.txt` (min second and dark frames) before calling the render done.
- **Stop hook during an encode.** The stop hook flags the out/ mp4 while a detached script is still encoding it. Leave the commit to the script rather than racing it.
