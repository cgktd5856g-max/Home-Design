<!-- id: V14 | one_line: A narrated explainer. How a pile of snow becomes a warm little house: pack the snow hard, saw it into blocks, lay them in a rising spiral that leans in until a key block locks the dome, seal the cracks, dig the door tunnel low so cold air stays trapped, and raise the bed because warm air rises. Inside it can be forty degrees warmer than outside. About 40 s, voiceover, realism kit, a whole snow room, cosy and packed. -->

## V14 How a Pile of Snow Becomes a Warm Little House

**Why this one.** "How a Snowdrift Becomes An Igloo" (GroundNUp) has 27M views, the biggest video in the "How a X Becomes a Y" format (research/trends_dec31_2026_voiced.md). Our V6 (bookshelf) and V10 (bunker) used the same format. Igloo building is real and satisfying: spiral block courses, a key block, a cold trap entrance, a raised sleeping platform and a vent hole. Our igloo, script and look are original: bright white snow, a cosy packed interior and no text.

Visual style target (never commit it): https://i.ytimg.com/vi/EmJqO41Wx2A/oar2.jpg (subject only; ours is brighter and cleaner).

### Narration (voice.json; original wording; speed 1.1, gap 0.22, chain "pro"; the hook line has "gain": 1.5)
1. "How does a pile of snow… become a warm little house?"
2. "First, the snow is packed down hard, so it can be cut like bricks."
3. "Blocks are sawn out, and laid in a spiral that rises as it goes."
4. "Each row leans in a little more, until the walls meet at the top."
5. "The last block, the key, drops in and locks the whole dome."
6. "The door tunnel sits low, so the heavy cold air stays down there."
7. "The bed is raised up high, because warm air rises."
8. "A tiny hole in the roof lets fresh air in, and a lamp does the rest."
9. "Outside, it's freezing. Inside, it can be forty degrees warmer."

### Space
- A bright snowfield at midday under a blue sky with a few clouds: soft white drifts, a few low-poly pines dusted white (a deep, rough green), and a distant snowy ridge. Shown as a cut block (the viral look), with the snow in clean section layers, so the entrance trench and the raised platform read in section.
- The igloo: about 3.5 m across. Clean white blocks with faint blue-grey joints spiral up to a key block. There's a low entrance tunnel with a step down (the cold trap), a raised snow sleeping platform, and a small vent hole at the top.
- The inside is cosy and packed: thick blankets in sage, dusty blue, butter yellow and white on the platform; a wool rug; a small warm-white lantern (soft, never orange); snow shelves carved into the wall holding a flask, mugs, a book, folded gloves and a small storage basket; a packed duffel; a kettle on a little stove in the trench. Dusty blue is the one muted accent (the sleeping bag and a flask).
- Colour from the packed interior; the snow stays white.
- People: one person in a plain winter jacket (no text), at mid-distance, in 3/4 or rear views: sawing blocks, lifting the key block, and finally sitting wrapped in a blanket with a mug.

### Beat sheet (about 40 s; the voice timing decides the exact seconds)
| Line | Picture |
|---|---|
| 1 | HOOK, the payoff teased, mid-action by 0.1 s: the key block drops into the top of a dome right at the lens ('hit' at 0.05, a snow-puff of soft alpha cards). A fast pull back and down into the glowing cosy interior through an x-ray cut ('riser', 'cut'). |
| 2 | REWIND to a plain snowfield: a person stamps the snow flat in fast steps ('crunch' each), and the surface turns from soft powder to a smooth, firm sheet ('swish'). |
| 3 | Money shot, at about 0.6x: a saw cuts a block ('rasp'), the block lifts out and lands on the ring ('thud'), and the spiral rises block by block in a fast cascade ('thud' rising in pitch). A slow orbit. |
| 4 | A side x-ray section: each course leans further in. Faint pale-blue angle guides (soft shapes, no numbers) show the lean, and the courses close towards the top ('tink' per course). |
| 5 | The key block: the person lifts it overhead from inside, with both hands on the block, and lowers it in ('clunk'). The dome is sealed ('hit', a soft shimmer down the joints). |
| 6 | Cut-block section: the low entrance tunnel digs in ('thud' steps). Pale-blue cold-air particles sink and pool in the trench while the room above stays clear ('whoosh' low). |
| 7 | The raised platform forms ('thud'), and warm soft-coral particles rise and gather over it ('whoosh' rising). Blankets drop on in colours ('swish' each), and a wool rug unrolls ('swish'). |
| 8 | The vent hole pokes through the top ('pop'), and the lantern clicks on (a warm-white glow, 'click', 'ding'). The storage tour follows, cutting every 1 s: wall shelves fill with a flask, mugs, a book and gloves ('pop' each), and the duffel and basket land ('thud'). |
| 9 | Payoff, after a 0.25 s mute and then a 'hit': a split cutaway with a snowy gust and drifting flakes outside and the person inside wrapped in a blanket with a mug, glowing and calm. Final wide: a high 3/4 cut block of the igloo on the bright snowfield, in a slow orbit that loops to the key-block hook. |

### Caption (in the post, never on screen)
"How a pile of snow becomes a warm little house ❄️🏠🔥 Would you sleep in one? #igloo #howitworks #satisfying #winter #3danimation"

---

## Session changes (V14 build, 1 Jan 2027)

- **Narration:** one line added after line 8, so the storage tour has its own line: "Shelves carved into the walls hold everything you need." The payoff line is pinned 0.47 s after it (0.25 s music mute). Voice ends at 39.45 s; the video is 41.5 s (1,038 frames).
- **Entrance:** the tunnel runs *under* the dome wall (floor -0.85 m), rises into a pit inside (-0.50 m), and the sleeping platform is +0.40 m. No door cut in the wall.
- **Section:** the east half (x > 0) of the block, the dome, the tunnel roof and the platform is removed for the cut shots (geometry swaps, not fades), so the camera is never inside a fading surface. The cut face is a pale dusty blue with faint strata and a dusty-blue outline.
- **Rug:** it drops flat with a swish (no unrolling: pieces land whole).
- **Lamp:** the lantern sits on a snow block at the back of the platform.

## Shot list (camera table `ST` in project.py; a hard cut with a whoosh into every shot)
| # | Time (s) | Line | Shot |
|---|---|---|---|
| 0 | 0.00-1.00 | 1 | Hook: the key block slams into the dome at the lens (hit, thud, puff); fast pull back |
| 1 | 1.00-2.20 | 1 | Cut block: the glowing packed interior in section |
| 2 | 2.20-3.40 | 1 | Closer: wrapped in a blanket with a mug, lantern |
| 3 | 3.40-5.30 | 2 | Rewind: powder snowfield, stomping (crunch per step) |
| 4 | 5.30-7.40 | 2 | High: the pad flattens to a smooth sheet (swish), brick lines appear on the quarry |
| 5 | 7.40-8.60 | 3 | Sawing with both hands (rasp x3) |
| 6 | 8.60-9.90 | 3 | The first block lifts out and lands on the ring (slow, thud) |
| 7 | 9.90-11.80 | 3 | Orbit: the spiral rises block by block (thuds rising in pitch) |
| 8 | 11.80-13.80 | 4 | Section: the north column, each course leaning further (blue guides, tink) |
| 9 | 13.80-15.85 | 4 | Section: the top courses close in |
| 10 | 15.85-17.55 | 5 | Inside: both hands lift the key block up through the hole |
| 11 | 17.55-19.55 | 5 | Outside: it drops in (clunk), hit, a shimmer runs down the joints |
| 12 | 19.55-21.60 | 6 | Section: the pit and tunnel dig in (3 thuds), the tunnel roof lands |
| 13 | 21.60-23.75 | 6 | Low: pale-blue cold air sinks and pools in the trench |
| 14 | 23.75-25.45 | 7 | The platform lands (3 thuds), warm coral air rises over it |
| 15 | 25.45-27.30 | 7 | Blankets, sleeping bag, pillow (swish each), rug |
| 16 | 27.30-29.25 | 8 | The ski pole pokes the vent through the key block (pop), wisps escape |
| 17 | 29.25-31.60 | 8 | The lantern lands and clicks on (click, ding) |
| 18 | 31.60-32.45 | 9 | Shelf A pops: flask, mugs, jars, a tin |
| 19 | 32.45-33.30 | 9 | Shelf B: books, gloves, knit hats |
| 20 | 33.30-34.15 | 9 | Duffel and basket land (thud) |
| 21 | 34.15-35.33 | 9 | The pit: stove, kettle, boots; 0.25 s mute |
| 22 | 35.33-37.45 | 10 | Payoff (hit): gust outside, calm and warm inside |
| 23 | 37.45-39.45 | 10 | Inside, warm; slow orbit |
| 24 | 39.45-41.50 | - | Final wide of the cut block, slow orbit |
