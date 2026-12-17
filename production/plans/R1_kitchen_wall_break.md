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
