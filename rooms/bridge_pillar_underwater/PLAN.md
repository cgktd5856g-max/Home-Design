<!-- id: V3 | one_line: A narrated explainer. How do you build a bridge pillar in the middle of a river? Concrete poured into water washes away (a ghost fail, then a rewind), so steel sheet piles ring the spot, the water is pumped out, piles go down to rock, rebar and concrete rise, the steel walls come out and the river flows back around the pillar. The bridge deck lands on top. About 40 s, voiceover, realism kit, outdoors. -->

## V3 How Do You Build a Bridge Pillar Underwater?

**Why this one.** The owner sent it: "How Do You Build a Bridge Pillar Underwater?" (Rhino Flims), 17M. The method is the standard cofferdam, and our version is an original design. It's not a home, but the owner asked for explainers like this.

Visual style target (never commit it): https://i.ytimg.com/vi/ahsGtKLVBh0/oar2.jpg

### Narration (voice.json; original wording; keep the facts)
1. "How do you build a bridge pillar… in the middle of a river?"
2. "You can't just pour concrete into moving water. It would wash straight away."
3. "So first, you build a wall. Giant steel sheets are hammered into the riverbed, in a ring."
4. "Then you pump the water out. Now there's a dry hole, right in the middle of the river."
5. "Workers dig down, and drive long piles deep into the rock below."
6. "A cage of steel bars goes in, and the concrete is poured, layer by layer."
7. "Once the pillar stands above the water, the steel walls are pulled back out."
8. "The river flows back in, around a pillar built to stand for a hundred years."

### Space
- A wide, calm river (bright blue-green water with soft ripples and reflections) between green banks, under a bright sky (Poly Haven HDRI). Half a finished bridge reaches out from one bank.
- X-ray cutaway of the river: the water turns clear in section to show the riverbed layers: silt (sandy), gravel, then pale grey bedrock.
- Steel sheet piles in a muted dusty blue (the accent). Pale concrete. A simple floating crane barge, a pump with a hose, and one or two workers in hi-vis at mid-distance.

### Beat sheet (about 40 s: the narration's timing decides the exact seconds)
| Line | Picture |
|---|---|
| 1 | Hook: the river with half a bridge ending in mid-air. By 0.3 s a big steel sheet pile slams down into the water close to the lens with a splash. |
| 2 | A ghost concrete pour falls into the water and clouds away downstream (a soft coral tint), then rewinds. |
| 3 | The sheet piles hammer in one by one around a ring (deep clangs, splashes); the x-ray shows them biting into the riverbed. |
| 4 | The pump runs, and the water level inside the ring drops fast to a dry, muddy floor, with the river still flowing outside. A satisfying contrast. |
| 5 | Digging down to rock; piles drive down through the gravel into the bedrock (thunks). |
| 6 | The rebar cage lowers in on the crane; concrete pours and rises in layers, each layer a soft thud. |
| 7 | The pillar rises above the waterline; the sheet piles lift out one by one (metallic scrapes). |
| 8 | The water rushes back in around the pillar. The bridge deck segment slides across and lands on top (the payoff thud). Final drifting wide of the finished bridge over the river. |

### Caption (in the post, never on screen)
"How do you build a bridge pillar in the middle of a river? 🌊🏗️ #engineering #howitworks #construction #satisfying #3danimation"

---

## Session build notes (29 Dec, claude/video-bridgepillar)

### Voice (voice.json, am_michael, speed 1.05, gap 0.35): ends at 38.35 s; the video is 41.0 s
| Line | Voice (s) |
|---|---|
| 1 | 0.15-3.33 |
| 2 | 3.68-7.92 |
| 3 | 8.27-13.73 |
| 4 | 14.09-19.01 |
| 5 | 19.36-23.52 |
| 6 | 23.87-28.74 |
| 7 | 29.09-33.40 |
| 8 | 33.75-38.35 |

### Layout
- The river flows north (+y) between banks at |x| 13.6-20 (bank top 7.6 m). The bridge runs east-west (x).
- The existing half bridge goes from the west abutment to an existing pier at x = -11 and ends in mid-air at x = -5.6.
- The cofferdam ring (radius 4.5 m, 14 double sheet piles, dusty blue) and the new pier stand at the river centre.
- Layers: water 0 to -5, silt to -6.6, gravel to -9, bedrock below (the section bottom is at -17, on a pale base).
- **X-ray:** the cut is the vertical plane x = 0, seen from the east. Everything in the water or ground east of it fades out (water, bed, bank, the east half of the ring, the east halves of the cap and column). The water left in the section is a pale, clear tint, so the riverbed layers and the ghost show through it.
- **Change from the plan:** the x-ray runs twice, for lines 2 (the ghost) and 5-6 (dig, piles, cage, pour). Lines 3-4 and 7-8 show the whole ring from above. That way the pump-out (line 4) reads like the reference: a dry hole in a full ring, with the river flowing all round it.

### Shot list (camera stations; each glides, with fast eased swings between)
| # | Time (s) | Shot | What happens |
|---|---|---|---|
| 0 | 0.00-1.40 | low over the water, looking at the bridge end | a sheet pile slams into the river by the lens at 0.28 s (splash, clang) |
| 1 | 1.55-3.55 | rising wide | the half bridge ends in mid-air over the river |
| 2 | 3.70-5.75 | x-ray, river section | the cut fades in (3.72-4.32); a ghost hopper pours concrete into the water (4.62), it hits the bed (5.20) |
| 3 | 5.90-8.20 | closer, following the flow | the ghost lump smears and clouds away downstream (coral), then rewinds (7.40-7.92); the x-ray fades out (8.05-8.55) |
| 4 | 8.35-10.10 | low 3/4 by the first sheets | sheets slam in one by one (8.62 + 0.29 s each), splash and clang |
| 5 | 10.25-13.95 | high 3/4 | the ring closes (12.4, chime); the waler ring lands (13.2) |
| 6 | 14.10-16.40 | pontoon and pump | the pontoon floats in, the hose drops over the wall, the pump hums, a jet spouts; the level starts to drop (15.0) |
| 7 | 16.55-19.25 | high, near overhead | the inside drains to a dry floor (to 17.25) while the river flows round it |
| 8 | 19.40-21.40 | x-ray, into the pit | an excavator lowers in, two workers, the silt is dug out in three scoops |
| 9 | 21.55-23.75 | x-ray, deep section (hard cut) | six piles drop and drive through the gravel into the rock |
| 10 | 23.90-25.85 | x-ray | the rebar cage lowers on the crane line and lands (24.95) |
| 11 | 26.00-29.05 | x-ray | the tremie pours: two cap layers, then column layers (each a soft thud) |
| 12 | 29.20-31.20 | outside, low | the x-ray fades out; the column rises above the water; the pier head lands (30.6) |
| 13 | 31.35-33.65 | high 3/4 | the sheet piles lift out one by one (31.35 + 0.14 s each) |
| 14 | 33.80-35.90 | high 3/4, closer | the river rushes back in with foam; the barge and the pontoon leave |
| 15 | 36.05-38.55 | high diagonal wide | the deck segment slides across and lands on the new pier (38.40, the payoff) |
| 16 | 38.55-41.00 | the final drift | the finished bridge over the flowing river |
