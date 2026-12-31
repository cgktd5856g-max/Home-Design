<!-- id: V5 | one_line: A narrated explainer. How you fit one million people in one building: a crowd on an empty plain; 200 ordinary towers pop up and merge into one giant stepped "mountain" building; terraced homes face out to the sun; a cutaway reveals the hollow inside, with a park, a lake under a glass roof, sky streets every tenth floor, vertical farms and trains running up the walls. About 42 s, voiceover, realism kit, outdoors. -->

## V5 How to Fit 1 Million People in One Building

**Why this one.** "How to Fit 1 Million People in One Building" (influxpicture) got 9.3M views in one day: the hottest explainer of the week (research/trends_dec31_2026_voiced.md). Megastructure and arcology ideas are public. Our building, our layout and our wording are original.

Visual style target (never commit it): https://i.ytimg.com/vi/dDRyBs1TKh8/oar2.jpg (subject only; make ours brighter and cleaner).

### Narration (voice.json; original wording; speed 1.1, gap 0.22, chain "pro"; the hook line has "gain": 1.5)
1. "How do you fit one million people… into one single building?"
2. "A normal skyscraper holds about five thousand. You'd need two hundred of them."
3. "So instead, you build a mountain. Two kilometres wide, with homes stepping up its sides."
4. "Every home faces outward, so everyone gets sunlight, a balcony and a view."
5. "And inside, the mountain is hollow. A park, a lake, and a glass roof."
6. "Every tenth floor is a street, with schools, shops and doctors a short walk away."
7. "Food grows in vertical farms, deep inside, where the sun never reaches."
8. "And to get around? Trains that run straight up the walls."
9. "One building. One million people. And nobody needs a car."

### Space
- A bright green plain with a winding river and distant hills under a white-blue HDRI sky.
- The building is a stepped cone, about 2 km across, about 120 floors:
  - its outer slope is terraces of white homes with light-wood balconies and green planters;
  - near the top is a glass dome-roof over the hollow core.
- The cutaway (x-ray) is a clean vertical slice through half the mountain. Inside it shows:
  - a big green park and a blue lake on the core floor;
  - sky-street rings every tenth floor, with tiny shops in coloured awnings, school yards and a clinic with a plain cross-free sign shape;
  - vertical farm racks glowing soft pink-white with green crops;
  - dusty-blue train capsules running up rails on the inner wall.
- People: instanced tiny people (the kit's figures at low detail, or simple capsule people at a distance) for the crowd and the streets. No faces at that scale.

### Beat sheet (about 42 s; the voice timing decides the exact seconds)
| Line | Picture |
|---|---|
| 1 | HOOK, mid-action by 0.3 s: the camera skims low over a dense crowd of tiny people filling the plain ('hit'), then swoops up and back as the crowd spreads to the horizon. |
| 2 | One ordinary tower pops up ('pop'), then 200 towers pop up in a grid, fast, in a satisfying cascade of pops. A slow push over the forest of towers. |
| 3 | The towers slide together and morph into one stepped mountain ('riser' into a 'hit'). Terraces build up ring by ring, each with a 'thud'. |
| 4 | Close on one terrace: a family steps onto a balcony, sun on the planters. A quick pull-back along the terrace rows. |
| 5 | The x-ray slice fades in. The camera pushes inside to the hollow core: the park, the lake, the glass roof overhead. This is the money shot: play it at about 0.6x speed with a 'ding'. |
| 6 | A sky street: people walking, a school yard, shops ('pop' for each sign shape). |
| 7 | The vertical farm racks light up row by row (colour), with crops growing. |
| 8 | A train capsule shoots up the inner wall ('cut' whoosh), and the camera rides with it. |
| 9 | Pull out of the top through the glass roof to the final wide of the whole mountain on the plain. Hold a 2 s drift that could loop back to the crowd. |

### Caption (in the post, never on screen)
"How do you fit 1,000,000 people in ONE building? 🏙️🤯 #architecture #howitworks #megastructure #satisfying #3danimation"

---

## Session build notes (31 Dec)

### Geometry (as built; project.py)
- The mountain: 24 outer terrace steps (5 floors, 17.5 m each, stepping back 22 m) from r 1000 m at the base to a
  roof ring at 420 m; the inner wall has 12 bands of 10 floors (35 m), each stepping back 10 m, so every band top is
  a 10 m sky-street ledge; the hollow is 600 m across at the park and 820 m at the roof. A glass dome (single-surface
  Fresnel glass, white ribs) spans the hollow. Each terrace: a wooden walk by the homes, a lawn, a planter edge with
  bushes and small trees. Facades are a shader of floors, glazing, piers and per-home tints.
- Change from the plan: the mountain is a ring (a "caldera") rather than a cone, so the inner wall is a near-vertical
  terraced wall the trains can climb, and the hollow is lit from the glass roof.
- Close-up sets bent onto the ring: the terrace (step 4, due south, the family's home), the sky street (band 4, due
  north: seven shops with coloured awnings, a school yard, a clinic with a plain green sign), a farm hall inside the
  north-west wall, six train rails on the inner wall with dusty-blue capsules.
- The crowd: about 260,000 instanced low-poly people (trousers, coloured top, head, hair) in a soft-edged field
  south of the site, a colour "carpet" texture for the far crowd, and 30 kit people within 10 m of the hook camera.
- 200 towers (one mesh each, 40 x 40 x 165 m) on a 150 m grid; they slide onto seven rings over the wall's footprint
  and change height to the mountain's profile, then sink as the terraces land over them.

### Shot list (current, 42.6 s; voice lines from voice_timing.json; hard cut with a whoosh at every station)
| Time (s) | Line | Station and move | What happens |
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
