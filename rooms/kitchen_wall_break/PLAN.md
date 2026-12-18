<!-- id: R1 | one_line: Replica of the reference channel's #1 Short (kitchen, 19.3M views, 53 s): a wall cracks open onto a warm-white-and-walnut kitchen, then about 10 storage zones fill one after another, with a step-drawer wow at about 30 s and a hidden island table at the end. Long cut about 50 s, an adult woman stand-in. -->

## R1 Kitchen, the Wall Breaks Open (replica of the reference's #1)

**Why this one**: the owner asked to go back to our roots and replicate the reference channel's best performers.
- This is the channel's single biggest Short: 19,269,469 views, 173K likes and 220 comments, 53 s long, posted 26 Jun 2025 (`research/videos.csv`, `research/report.md` section 5).
- Measured on the original (`research/deep_analysis.csv`):
  - brightness 154, saturation 0.27, warmth 35.9;
  - 7 hard scene changes, median shot 3.6 s, longest still 1.2 s;
  - music about 153 BPM (or 77 half-time), with sound onsets 4.6 a second.

**Replicate means**:
- the same room, the same zones in the same order, the same reveals, the same person moment and the same opening, within about ±1.5 s of the beat sheet below;
- built entirely from scratch in our pipeline, with our own models and our own original music and sounds;
- no on-screen text and no end card. Never use their footage, audio, watermark or logo.

### Palette (the reference's look; this overrides our default palette rule for this video)
- **Upper cabinets and tall units:** warm white, about (236,233,226). Keep it a clean warm white, never cream or yellow.
- **Lower cabinets and the island:** walnut, about (112,80,58), with a visible straight grain.
- **Backsplash:** sage-green glazed tile, about (146,170,146), in a stacked or brick pattern with light grout.
- **Floor:** a checkerboard of soft grey (196,196,192) and off-white (238,238,234) squares, about 50 cm, laid square to the room.
- **Worktops:** white quartz. **Handles:** slim brushed brass or matt black bars.
- **Walls and ceiling:** white.
- **Colour from the storage:** woven baskets, clear bins with coloured contents, jars, bottles and fruit.
- Because of the walnut, light the lower run well. Every second must still measure 140 or brighter.

### Room
About 3.6 m wide × 4.4 m deep, 2.7 m ceiling. Size it so the wide shows the whole kitchen.
- **Back wall, left to right:**
  - a tall fridge column (built-in fridge) with a cabinet above it;
  - a tall pantry;
  - a tall appliance cabinet with an open shelf bay at worktop height and a lift-up flap door above.
- **Right wall:** the hob with a hood above it in the corner, lower pull-outs under the hob, then the sink run. On the sink run:
  - a narrow 15-20 cm pull-out bottle cabinet;
  - a pull-out rack beside the sink;
  - a toe-kick **step drawer** in the plinth under the sink run;
  - upper cabinets above.
- **Centre:** an island in walnut with a white top.
  - One end has a wine rack: a grid of bottle cubbies.
  - A hidden table extends from the island's side on runners, and a chair lands beside it.
- **Front wall (where the camera starts):** a plain white plaster wall that breaks away in the opening.
- **The reference's top comment (167 likes) attacked the fridge's ventilation.** Answer it visibly: leave a 3-4 cm gap and a slotted vent grille above the fridge, and a slotted plinth grille below it.

### Beat sheet (reference times; ours may run about 50 s with no end card)
| Time | Beat |
|---|---|
| 0-3 s | **Hook: the wall breaks open.** Frame 1 is close on a white wall with a jagged hole already showing a slice of the finished kitchen. By 0.3 s cracks race across the wall, with a dark-grey line and a crack sound. At about 0.8-2.8 s the wall breaks into 15-30 irregular slabs that tip and fall toward and past the camera, with a rumble and debris ticks. The camera pushes through the gap into the kitchen. At the reveal the carcasses, fronts, island and tiles are all in place, but every piece of storage is still empty. |
| 4-8 s | **Fridge wall**: the cabinet above the fridge opens, woven baskets drop in one by one, and the door closes. Show the vent gap. |
| 9-11 s | **Tall pantry**: doors open, shelves fill with clear bins and jars bottom to top in quick beats. |
| 12-17 s | **Appliance cabinet**: the empty shelf; a microwave lands; the flap door above lifts up; a rice cooker and a kettle land on the shelf. |
| 18-28 s | **Hood corner**, then the lower pull-outs under the hob open one by one and fill: pans, lids, then spices. Keep the cut rhythm at 3-6 s per zone with glides. |
| 29-32 s | **WOW: the step drawer.** Show it from the side so the whole action reads. The woman walks to the sink run and taps the plinth with her foot. A toe-kick drawer slides out as a low step. She steps up on it, reaches the top cabinet, opens it and takes down a bowl. She steps down and the step drawer slides shut. |
| 33-38 s | **The narrow bottle cabinet pulls out full of bottles; a pull-out rack slides out beside the sink.** |
| 39-48 s | **Island**: the wine cubbies fill with bottles. The hidden table slides out of the island's side, a chair lands beside it, and a fruit bowl lands on the table. |
| 48-50 s | **Final drifting wide** of the whole finished kitchen. No end card. |

### People
- One adult woman stand-in (`pipeline/figure.py`, kind 'adult').
- She appears for the wow, and can be glimpsed placing the fruit bowl at the island.
- Keep her out of every moving part's path.

### Sound
- Original upbeat music. A crack, a rumble and debris ticks for the opening; a sound on every landing.
- Playful cartoon accents for the step drawer: a boing-like pop as it slides out, and a soft step thud.

### Caption (in the post, never on screen)
"The kitchen behind the wall 🍽️ Which one would you steal: the step drawer or the hidden table? #kitchendesign #kitchenstorage #smallkitchen #homedesign #storageideas #interiordesign"

---

## Build notes (session `claude/video-rkitchen`)

### Layout as built (metres; x east, y north)
- Room 3.60 × 4.40, ceiling 2.70. Front (south) wall y -0.12..0 is the one that breaks (about 65 Voronoi plaster chunks, small where the camera looks).
- Back wall: fridge column x 0-0.76 (slotted plinth grille, a 4 cm slotted vent gap above the fridge door, lift-up flap cabinet above), pantry x 0.76-1.66 (two doors, six levels), appliance cabinet x 1.66-2.42 (two drawers, open bay with a sage tile back, lift-up flap, door above), walnut corner base x 2.42-3.60 with two open walnut shelves on the tiled wall.
- East run (fronts at x 3.0): hob drawers y 3.0-3.8 (pans, lids, spices), bottle pull-out y 2.8-3.0, sink y 1.9-2.8 with the toe-kick step drawer in its plinth, rack pull-out y 1.45-1.9; warm-white uppers over the sink run (U2 over the sink has two side-hinged doors), chimney hood over a white glass hob.
- Island x 1.15-2.05, y 1.35-2.85: 4 × 3 wine cubbies at the south end, a white table slides 0.80 m out of the west side on a slot, two legs fold down, two sage-seat chairs land beside it.
- West wall window (y 1.2-2.8) for daylight; five downlights; fill lights for the walnut lowers.

### Shot list (50.0 s; superseded by the two-angle split, see REPORT.md for final times)
| Time | Station | Camera move | What happens |
|---|---|---|---|
| 0.00-3.90 | HOOK | slow push on the wall, then through the hole and up | Frame 1: close on the white wall, a jagged hole shows the kitchen. Cracks race out 0.03-0.31, three chunks pop at 0.28 (crack + deep thud, camera shake), the wall breaks 0.72-1.9 and the chunks tip and fall toward and past the camera (rumble, debris ticks), camera through the gap by about 2.6, the empty kitchen revealed (chime 3.0) |
| 4.15-8.35 | FR | push in and up on the fridge column | Flap over the fridge lifts (4.40), four woven baskets fly in (4.85-5.60), flap shuts (6.11); fridge door opens (6.40), food lands on the shelves (6.78-7.41), door latch (7.91). Vent gap and plinth grille in frame throughout |
| 8.60-11.70 | PA | push in on the pantry | Doors open with shelf lights (8.75); six levels fill bottom to top with clear bins, jars and baskets (9.05-10.76); doors shut (11.36) |
| 11.95-14.65 | AP1 | push in on the appliance cabinet | Microwave lands in the bay (12.25), flap lifts (12.75), rice cooker, kettle, toaster (13.15-13.62), flap shuts (14.26) |
| 14.90-17.45 | AP2 | push down on the cabinet drawers | Top drawer: four nested mixing bowls (15.05-16.11); bottom drawer: blender and processor (16.25-17.21) |
| 17.70-20.70 | HC | slide and rise into the hood corner | Hood light on (17.95), utensil rail and five utensils (18.30-19.03), pot and pan on the hob, oil, salt, crock, six jars on the corner shelves, a plant (19.30-20.50) |
| 20.95-24.45 | HB | push along the hob drawers, looking down | Pan drawer: three pans (21.15-22.51); lid drawer: four lids in the divider (22.60-23.86) |
| 24.70-28.20 | SP | push along, steeply down | Spice drawer: 18 jars in rows (24.90-26.76); all three drawers pop open together and shut (27.10-28.07) |
| 28.45-32.85 | WOW | side-on push along the sink run | She walks in, taps the plinth (29.40), the step drawer slides out (boing, 29.50-29.80), she steps up (30.28), touches the upper door (30.45), it swings open, she reaches in and takes a bowl (31.12), the door shuts (31.68), she steps down (32.10), taps, the drawer slides shut (32.50, bwomp) |
| 33.10-35.90 | BT | push in, looking down at the run | Narrow bottle pull-out slides out (33.30), 12 bottles land on three tiers (33.62-34.45), slides back (35.21) |
| 36.15-38.75 | RK | push in at the end of the run | Rack pull-out beside the sink (36.35), eight plates, four pairs of cups (36.65-37.54), slides back (38.21) |
| 39.00-42.70 | WN | low push in on the island end | 12 bottles slide into the cubbies on a rising scale (39.30-40.73), two wine glasses land on the island (41.15, 41.35) |
| 42.95-47.75 | TB | push in from the south-west | Table slides out (43.20-43.75), legs fold down (44.07), two chairs land (44.35, 44.60), she walks in with a bowl, places it (45.70), five fruits drop in (45.95-46.35), she walks off |
| 48.00-50.00 | FW | high drift from the south-west corner | The finished kitchen, all lights on |

### Changes from the beat sheet (and why)
- The fridge zone also opens the fridge itself and fills it (6.4-7.9 s), to keep a landing every 0.3-0.6 s; the plan's beats (flap, baskets, close, vent gap) stay first and in order.
- The appliance zone (12-17 s) adds a toaster and the two drawers below the bay (mixing bowls, blender) so the 5.5 s zone never holds still.
- The step-drawer cabinet uses side-hinged doors instead of a lift-up flap: a flap's arc would pass through her head while she stands on the step.
- The hob drawers' zone ends with all three drawers popping open together and shutting (27.1-28.1 s) as a rhythm accent before the wow.
