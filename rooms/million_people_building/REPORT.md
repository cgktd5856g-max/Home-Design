# REPORT: V5 "How to Fit 1 Million People in One Building" (long cut)

## What was built
An original narrated explainer, 42.6 s, 1080x1920, 25 fps, made entirely in code (roomkit scene, Blender Cycles 720x1280
at 16 spp, upscaled and graded by encode.py). The video:
- A crowd of a million on an empty plain.
- One tower pops up, then 200 pop up in a wave.
- The towers slide together into one stepped caldera "mountain" of terraced homes.
- A family steps onto a terrace.
- An x-ray slice reveals the hollow core: a park and a lake under a glass dome.
- Sky street, school court, clinic, vertical farm.
- A dusty-blue train capsule climbs the inner wall.
- Final wide of the whole mountain beside a river and roads, with forest on the plain.

The palette is a white building, light wood, green terraces and hedges, a blue lake and a white-blue sky, with one
muted accent: dusty-blue trains and slope rails.

There is no on-screen text. Voice, music and sounds are original (voice.json, music.json, the project sfx).

Outputs (pushed):
- `out/million_people_building_long.mp4` (45.6 MB): voice, music and sfx.
- `out/million_people_building_long_voice_sfx.mp4` (45.5 MB): voice and sfx, no music.
- `out/million_people_building_still.jpg`: the final wide at 41.8 s.
- `rooms/million_people_building/final_metrics.txt`.

## Shot list (42.6 s; a hard cut with a whoosh at every station)
| time | beat | camera | action |
|---|---|---|---|
| 0.00-3.93 | 1 | hook: skim forward at 2.7 m between walkers, then swoop up and back to 170 m | 'hit' at 0.05; the crowd spreads to its edge on the empty plain |
| 3.95-6.25 | 2 | low orbit at the crowd's edge | one tower pops up out of the ground at 4.15 ('pop' + thud) |
| 6.25-9.03 | 2 | high wide, slow push | 199 towers pop up in a wave from the first, 28 pops |
| 9.03-11.85 | 3 | low three-quarter orbit with a push-in, sky in the top third | the towers slide together and step up (scrape, 'riser' into a 'hit' at 10.70) |
| 11.85-14.42 | 3 | closer low angle from the south-east | the terraces stack ring by ring (a thud every second ring), the dome lands at 13.35 ('deep' + 'ding') |
| 14.42-16.95 | 4 | on the terrace, looking back at the homes | the sliding door opens (swish, click), the family walks out onto the terrace |
| 16.95-19.48 | 4 | pull back along the terrace rows | rows of balconies, planters and lawns |
| 19.48-21.70 | 5 | wide from the south-west, push in | the x-ray: the front half fades (hit, ding), the cut face and the hollow |
| 21.70-24.05 | 5 | money shot inside: slow crane over the lake under the dome | 'ding' on "glass roof" |
| 24.05-26.45 | 6 | sky street, tracking along the ledge | walkers, awnings pop in one by one |
| 26.45-27.70 | 6 | over the school court | the play frame pops in ('boing') |
| 27.70-29.11 | 6 | the clinic front | green sign (no cross, no text) |
| 29.11-31.40 | 7 | down an aisle of the farm hall (white light, wood trays) | the racks light up row by row (a tink each) |
| 31.40-33.90 | 7 | lateral dolly along the racks | crops in rows |
| 33.90-35.25 | 8 | the park station | the capsule waits at the foot of its rail |
| 35.25-37.63 | 8 | riding up the wall below the capsule | 'cut' whoosh and hum as it climbs; the front half returns unseen |
| 37.63-42.60 | 9 | up through the dome, then pull back and orbit 80° to a high 3/4 aerial with the river in the foreground | 'hit' after a 0.25 s music stop |

## Final hh_metrics (out/million_people_building_long.mp4)
| metric | value | target | result |
|---|---|---|---|
| dmed (motion) | 9.2 | 7.5 or more | ok |
| s10 (clear changes) | 0.46 | 0.39 or more | ok |
| calm (longest near-still stretch) | 0.8 s | 1.8 s or less | ok |
| camera | 5.86 | 1.8 or more | ok |
| fb (first clear movement) | 0.2 s | 0.4 s or less | ok |
| lum | 169 | 138-178 | ok |
| sat | 0.21 | 0.17-0.38 | ok |
| warm | 16.4 | 22-57 | **OFF**: deliberate, see the notes |
| len | 42.6 s | 34-46 s | ok |

- Per-second brightness: minimum 131 at 29 s (the grey floor of the farm aisle); every other second is 143 or more.
- No near-still stretches of 0.8 s or longer.
- Black patches: 9 frames with luma<12 over 0.5% of the frame, worst 0.67%. These are small shadow areas, not
  render glitches; the black scan flagged 0 frames.
- Sound sync: every landing has its sound within 62 ms, except the scene cuts and the station whoosh at 14.42 and
  35.25, where the whoosh is deliberately placed on the voice line.

## Render time
- 1,065 frames in 8 h 38 min (10:56 to 19:34 UTC, 31 Dec 2026), 29.1 s per frame on average. The later interior shots
  ran slower (about 40 s per frame).
- Black scan, encode, metrics and push took 13 min more.
- Total about 8 h 52 min, inside the coordinator's "about 9-10 h" allowance. No money was spent.

## Gates and honest notes
- Preview 12 passed all metric gates except warm. That was the basis for the final, and the final matches it.
- **Reviewer scores stayed below 8.**
  - Gate 1 went 5, then 5.5, then 6.5/10.
  - Gate 2 (look stills) scored 6/10.
  - The coordinator then asked for 4 fixes and said to start the final without waiting again. All 4 were applied:
    striped terraces with slope rails and hedges, life on the plain (forest, river and roads), a higher final wide,
    and no warm grade.
- **Reviewer items not addressed:**
  - The x-ray slice reads a little small on a phone.
  - The hook frame reads only as a crowd until the tower arrives.
  - The towers pop up from the ground, which one reviewer read as dropping from the sky.
  - The crowd and walkers are simple mannequin figures.
  - The outer wall and the dome are fairly flat, with procedural glazing and no fine detail.
- **Warm 16.4 is under the 22 target on purpose.** The owner's rule is "no cream or orange cast", and the coordinator
  asked for no warm grade. The pale white-blue look is the intended one.
- **Terrace plaque at about 11.5 s:** the terrace set lands as one block during the ring stack. I left it, because
  hiding it would leave a visible hole in the ring.
- **A change to a shared file, opt-in only.** `pipeline/blender_render.py` gained an `mp_cuts` option: when
  `BLENDER['mp_cuts']` is set, the given times are used as exact frame cuts. When it is not set, the behaviour is
  unchanged; no other room sets it. No existing name in figure.py, music.py, animkit.py, camkit.py, polyhaven.py or
  kitprops.py changed meaning.

## Lessons for next time
- Static pieces (rails, stations, farm rows) are visible from frame 0 and float in the sky before the scene assembles.
  Gate every non-animated piece on the moment its parent lands.
- A dense far crowd carpet reads as a pink smudge in wide shots. Hide it once the camera leaves crowd level.
- Distant wide shots score as "calm" at metric resolution even while the camera moves. Fix it with a second angle or a
  closer pose, not a faster orbit: the 2.2 s calm became 0.8 s that way.
- Trimming 0.8 s of dead hold off the end of a long cut fixed calm more cheaply than any camera change.
- Saturated shop awnings broke the palette in the sky street. Pick accent colours from the palette's own blues and
  woods first.
- Emissive farm "grow light" pink reads as a magenta cast on a phone. Use near-white emission with a faint cool tint.
- Make greenery a deep, rough green (around 64,114,50, roughness 0.6 or more). Pale greens read as toy plastic in
  Cycles.
- Budget about 30-40 s per frame for big outdoor scenes with Geometry Nodes forests at 720x1280 and 16 spp on this
  CPU: the first-frame estimate (26 s) was about 12% low.
- Re-arm the 2 h background waiter at once on every wake. The detached autopipe plus one waiter needed no other
  attention for 9 h.
