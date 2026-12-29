<!-- id: V1 | one_line: A narrated explainer. Why put 60 gardens on top of a car park? A car park builds on the ground, then 60 homes step up its slope like a staircase, so every roof becomes the garden of the home above. We zoom into one home (packed storage, a terrace garden) and ride the diagonal lift. About 45 s, voiceover, realism kit, outdoors. -->

## V1 Why Put 60 Gardens on Top of a Car Park?

**Why this one.** "Why build 80 gardens on top of a parking garage?" got 43M (Construido), and Timmy's breakdown of the same idea got 18M (`research/trends_dec29_2026_voiced.md`). This is our own original building, not a copy of any real one.

Visual style targets (never commit them): https://i.ytimg.com/vi/pvgK1xKLrx4/oar2.jpg, https://i.ytimg.com/vi/oMiRTbHbYaY/oar2.jpg

### Narration (voice.json; original wording; the session may tighten it but keep the facts)
1. "Why would anyone build sixty gardens… on top of a car park?"
2. "This plot needed two things: lots of homes, and parking for every one of them."
3. "Normally, you'd dig the cars underground. But digging is slow, and really expensive."
4. "So they did the opposite. The car park goes first, right on the ground."
5. "Then the homes go on top, stepping back floor by floor, like a giant staircase."
6. "And that's the trick. The roof of each home becomes the garden of the one above."
7. "So every single home gets sunlight, a view, and its own private garden."
8. "Inside, it's a normal home. Just with a garden outside your living room."
9. "And to get to the top? A lift that runs diagonally, right up the slope."

### Space
- A bright city plot under a soft blue sky (Poly Haven HDRI), with low neighbouring blocks kept pale and simple.
- The building: a wedge-shaped "hill", 6 stepped tiers × 10 homes = 60 homes.
  - Each home is a white box with a full glass front opening onto a terrace garden on the roof of the home below.
  - The terraces are green: a lawn patch, a small tree, planters, an oak deck strip.
- The car park fills the hollow under the slope: pale concrete, columns and a few simple cars in muted colours.
- A diagonal glass lift runs up the side.
- Palette: white and pale concrete, light oak, green gardens, one muted accent (dusty blue on the lift and railings).
- Use linked duplicates (instances) for the repeated homes and gardens so render time stays sane.

### Beat sheet (about 45 s: the narration's timing decides the exact seconds)
| Line | Picture |
|---|---|
| 1 | Hook: the finished green hill of gardens. By 0.3 s the camera swoops in from a high wide view, and a terrace garden tree pops in close to the lens. |
| 2 | Rewind to the empty plot: ghost homes and ghost cars hover over it. |
| 3 | X-ray ground: a ghost car park sinks underground with digging machines (a soft coral tint = "expensive"). It fades out. |
| 4 | The car park builds on the ground: slab, columns, ramps, cars rolling in (thuds, rumble). |
| 5 | The homes land tier by tier, stepping back like stairs (a satisfying cascade of landings). |
| 6 | A cross-section cut shows one home's roof turning into the garden of the home above (grass rolls out, a tree pops up). |
| 7 | Gardens fill the whole slope in a quick cascade; sun sweeps across. |
| 8 | Zoom through one glass front: the interior builds in our room-build style. A living room with a storage wall that fills PACKED, a sofa, a kitchen run, and a person (mid-distance, 3/4) stepping out to the terrace. |
| 9 | The diagonal lift glides up the slope. Final drifting wide of the whole green hill. |

### Caption (in the post, never on screen)
"Why would anyone build 60 gardens on top of a car park? 🤯🌳 #architecture #howitworks #homedesign #satisfying #3danimation"

---

## Session build plan (claude/video-gardenpark)

**Building, as built.** 10 homes per tier (5.4 m wide, 10 m deep, 3.3 m storeys), 6 tiers, each tier set back 5 m. Home k's
front half sits on the roof of home k-1; that 5 m strip of roof is home k's garden (lawn, oak deck, white planter with a
clipped hedge, dusty-blue rail, an olive-like tree, two chairs). Under the back halves is the car park: six stepped
levels, open at the street front and at the east end, where the cars show. 60 homes, 60 gardens, 60 trees (one Poly
Haven island_tree_02, instanced). A diagonal glass lift runs up the east end on a dusty-blue truss, with a landing at
each tier's garden.

**Voice.** 9 lines (voice.json), 0.15-43.1 s; video 45.2 s (the last 2.1 s is the drifting wide).
Wording tightened from the plan to fit: "This plot needed lots of homes, and parking for every one.", "Normally, the
cars go underground. But digging is slow, and really expensive.", "So every home gets sunlight, a view, and its own
private garden.", "Inside, it's a normal home. With a garden outside the living room.", "And to get to the top? A lift
that runs diagonally, up the slope." Line 9 is pinned at 38.95 s so the interior gets 5.4 s.

**Changes from the beat sheet (and why).**
- Line 6's section is cut through the WEST end (the lift truss stands in front of the east end).
- Line 2 "rewind": a hard cut with a tape-rewind sound to the empty plot, not a reverse build (cheaper, reads the same).
- Line 3: the soil under the plot turns x-ray (the street in front fades away, as a diorama section); 60 ghost cars
  sink into a two-level ghost basement, an excavator scoops twice ("slow"), the basement blushes coral with a crack
  ("really expensive"), then everything rewinds.
- Line 7: the sun sweeps (Blender sun keyframes) while 59 gardens land in a diagonal wave; then a low shot over the hero
  garden with a man in a chair, which leads into line 8 through the glass.

**Shot list (s).**
| Time | Line | Shot |
|---|---|---|
| 0.00-4.55 | 1 | Close over an east-end garden: its tree pops in by 0.3 s; the camera swoops down and back to the low 3/4 money angle; a car rolls in under the gardens |
| 4.75-8.50 | 2 | Cut: the empty plot from high; 60 ghost homes hover in, row by row, then 60 ghost cars on the ground |
| 8.70-13.55 | 3 | Cut: low section view; the street fades (x-ray); ghost cars sink into a ghost basement; two slow excavator scoops; coral + crack; rewind |
| 13.75-18.30 | 4 | High 3/4: the ground slab slams, six car-park levels land, the front row of cars rolls in |
| 18.50-23.90 | 5 | From the street corner, craning up and back: the homes land tier by tier, east-to-west ripples |
| 24.05-29.00 | 6 | Cut: west-end section; end walls fade; the lower roof glows; turf rolls out, planter, tree, chairs; the door slides, a woman steps out |
| 29.15-31.40 | 7 | High wide: the sun sweeps; 59 gardens land in a diagonal wave |
| 31.55-33.40 | 7 | Cut: low over the hero garden, a man reading in a chair (rear 3/4), push to the glass |
| 33.55-38.80 | 8 | Inside: sofa, rug, table, storage wall, kitchen land; doors, drawers, lift-up cabinet and a kitchen drawer open, all packed; a woman walks out to the garden |
| 38.95-42.90 | 9 | Cut: the lift cabin glides up the slope, the camera rising alongside |
| 43.05-45.20 | - | Final drifting wide from the money angle |

**Storage reveals (8):** two pairs of oak doors (linen; jars and games), two deep drawers (toys; knitwear), the open
shelf modules (books, records, boxes), the kitchen's lift-up cabinet (packets and tins), a kitchen drawer.

**Changes after the review gates (gate 1: 6, 5.5, 6; gate 2: 6).**
- Frame 1 now looks across the street-level car park (cars under the gardens) up the stepped hill, with a person on a
  terrace, and the garden tree on tier 0 pops in by 0.3 s; it swoops to a higher 3/4 of the whole hill.
- Line 3: a real soil section (layered, pale), the pit's top opens with the x-ray, ghost cars sink in, two scoops
  empty the pit, the pit blushes coral with a crack and a shake, then everything rewinds. Shot from higher.
- Line 4: the car park is darker concrete than the homes; the slab lands 0.2 s after the cut, cars roll in from 16.2 s.
- Line 5: homes drop 3.5 m with a firmer bounce, filmed closer from the street corner.
- Line 6: a front-on section through the west end of tiers 1 and 2: a man on the sofa in the lower home, its roof
  lights up (25.35 s), turf rolls out (26.35 s), planter, tree, chairs, the door slides and a woman steps out (27.6 s).
- Line 8: the room is mid-build when we arrive; doors, drawers, the lift-up cabinet and a kitchen drawer open on
  camera and stay open.
- Line 9: the camera tracks the (bigger) cabin and its rider at 3/4 up the diagonal truss.

**Coordinator fixes (29 Dec, applied before the final).** The hook starts close over the tier-0 garden (tree pop by 0.3 s)
and swoops up and back to the whole hill by about 3 s; every tree sways gently. Ghost homes drift down 3 m, ghost cars
drop 2 m and sink one row at a time (0.22 s apart, a clunk each). The x-ray and car-park cameras move closer and
faster; the 18 front cars roll in one after another, 0.11 s apart, each with its own roll or thud. The section is
closer, and the turf rolls out and the tree grows in at half speed. The encode adds contrast 1.05 and the ramped
lift (target 150) for dim stretches.
