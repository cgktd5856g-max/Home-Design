# REPORT: How Do You Build Your Own Lake? (V13, own_lake)

## What was built
This is a narrated 3D explainer of 40.2 s at 1080x1920 and 25 fps, rendered in Blender Cycles from `rooms/own_lake/project.py`.

**The scene.** A floating cut block of terrain, 60 x 70 m with layered strata on the cut faces, holds:
- a river gorge and a diversion tunnel with portals and an intake gate;
- a curved concrete dam, built as 11 columns of pour blocks in 7 lifts, with piers, a bridge, rails, three radial gates and a
  spillway chute;
- a powerhouse with penstocks, runners and generators, plus pylons and cables running to a town of 26 houses with gardens,
  flowerbeds and small trees;
- a jetty with a family of three, two builders in hi-vis vests, four small boats, and a ring of distant peaks and hills.

**The story.** The hook shows the finished valley with water surging down the chute, then rewinds fast to the empty valley
and builds it in order:
- pines, houses, a ghost dam at the narrowest spot;
- the tunnel bored in x-ray, the river diverted and the riverbed drained;
- the dam rising block by block, with a steaming fresh pour and the cooling pipes in x-ray;
- a section-slice diagram with pressure arrows, the gate closing, the valley filling;
- the turbines in x-ray, a pulse along the power lines and the windows popping on;
- the family, and a final wide shot that matches the hook's framing.

Narration uses Kokoro am_michael at speed 1.1 (`voice.json`, 9 lines; the voice ends at 38.13 s), with original music and
sounds from `music.py`. No shared pipeline file was changed: everything new lives in `project.py`.

**Outputs** (on `claude/video-ownlake`):
- `out/own_lake_long.mp4` (voice + music + sfx, 34 MB);
- `out/own_lake_long_voice_sfx.mp4` (voice + sfx, 34 MB);
- `out/own_lake_still.jpg` (39.4 s).

## Shot list
The times are in seconds. Every shot glides, and hard cuts carry a 'cut' whoosh. For more on each shot, see `PLAN.md` →
"Session build notes".

| Time | Shot |
|---|---|
| 0.00-2.46 | Hook: low at the spillway toe, tilt-up onto the surging chute, then a fast pull back to the high wide; rewind at 2.10 |
| 2.48-4.56 | High over the town site: pines pop in up the slopes, then the houses |
| 4.56-6.90 | High from the south: the ghost dam pops into the narrowest spot |
| 6.90-8.70 | Overhead the east hill: x-ray; the tunnel bores in 8 steps |
| 8.70-10.62 | Over the gorge: the river swings into the tunnel; the riverbed drains |
| 10.62-14.91 | Money shot, slow orbit: the dam rises lift by lift, a thud per block rising in pitch |
| 14.91-15.85 | Close over the top lift: a fresh block lands beside two builders |
| 15.85-16.80 | Side, low: the fresh block steams |
| 16.80-18.75 | Medium: the next block lands on top of it |
| 18.75-20.62 | Close: x-ray of the cooling pipes inside the block |
| 20.62-22.30 | Crane up: the last lifts, piers, bridge, gates and the powerhouse land |
| 22.30-24.10 | Section slice: the wedge, the ghost water rises, the first arrows |
| 24.10-25.98 | Closer on the slice: the arrows grow with depth, then a riser and a hit |
| 25.98-27.25 | Tunnel intake: the gate slams shut |
| 27.25-28.40 | High from upstream: the time-lapse fill starts |
| 28.40-29.59 | Lower: the lake reaches the dam, with sparkles and boats |
| 29.59-32.12 | Powerhouse from the east: x-ray; the penstocks run and the turbines spin up |
| 32.12-34.80 | Power lines: a cyan bead runs to the town; a 'tink' per pylon; the music mutes at 34.55 |
| 34.80-36.62 | Over the town: a hit, then the windows cascade on |
| 36.62-38.20 | Family on the jetty: 3/4 from the north, close |
| 38.20-40.20 | Final wide from the south (the loop frame) |

## Final hh_metrics
These are for `out/own_lake_long.mp4`, after the shadow-lift re-encode:

| Metric | Value | Target | Result |
|---|---|---|---|
| dmed | 9.3 | 7.5 or more | ok |
| s10 | 0.45 | 0.39 or more | ok |
| calm | 0.8 | 1.8 or less | ok |
| camera | 7.43 | 1.8 or more | ok |
| fb | 0.2 | 0.4 or less | ok |
| lum | 161 | 138-178 | ok |
| sat | 0.24 | 0.17-0.38 | ok |
| warm | 3.6 | 22-57 | **OFF** |
| len | 40.2 | 34-46 | ok |

- The dimmest second is 143, at 21 s, before the shadow lift; it is a touch higher after.
- No near-still stretch lasts 0.8 s or more.
- Black patches (luma under 12 on more than 0.5% of a frame): 0 frames, with the worst at 0.02%. Full details are in
  `final_metrics.txt`.

## Render time
- The final render took 9 h 54 min for 1,005 frames at 720x1280: 16 spp, adaptive 0.04, bounces 4,2,2, no bevel. That is
  about 35 s a frame, slowing to about 50 s in the last third.
- The scan flagged 0 black frames, so nothing was re-rendered.
- The encode lift touched 105 frames (gamma up to 1.075).
- Encoding and the push took 15 min.

## Honest notes
- **Gate scores.** Gate 1 scored 6, 6 and 6.5 over the 3 allowed rounds; Gate 2 scored 5 (a "blockout look"). After that I
  added formwork texture, calmer water, taller pines and the coordinator's five fixes. No reviewer has scored the final render.
- **Warmth is OFF on purpose.** A warm grade of 0.08 put a cream cast on the pale ground, which the owner's rules forbid.
  The video stays cool and clean (grade 0.05, cool base material), so warm reads 3.6 against the 22-57 band.
- **Black patches.** The first encode had 22+ frames over the 0.5% limit, in these shots:
  - the turbines (29.6-30.2 s);
  - the window payoff (34.6-35.1 s);
  - the family (36.6-38.2 s, up to 1.5%).

  They were shadow slivers under the pine tiers, not render glitches. An encode-only toe lift (curves 0 → 0.058) cleared
  them without a re-render. The mid-tones and the other metrics barely moved (lum 164 → 161).
- **Pines and houses are low-poly on purpose.** They read as a diorama, not photoreal.
- **The family faces the rock wall.** They are seen from behind, at a 3/4 angle from over the water, so they look at the
  hillside rather than out over the lake.
- **Sync.** Sounds sit within about 20 ms of their landings, except for a few long whooshes and rises that were placed on
  purpose and the spark cluster during the fill:
  - the sparks at 28-29.3 s fall between sound events (no sound is tied to each sparkle);
  - the x-ray-2 cluster at 29.6-31.8 s also lists as far from its nearest sound, because its rush, hum and gush are long
    sustained sounds.

## Lessons for next time
- Outdoor scenes: judge framing from Blender stills at 216x384 / 8 spp, because the code renderer washes out outdoors.
- Aim x-ray cameras from high overhead. A camera aimed below a terrain surface makes the x-ray pocket read as a dark pit.
- An empty HDRI horizon reads as a white void. Put a ring of low-poly peaks at 5-6x the block size from the first build.
- Low-poly pine tiers make near-black slivers underneath. Check luma under 12 per frame on the low-res preview, and plan a
  curves toe lift (0 → 0.058) in the encode rather than re-rendering.
- Calm stretches over 1.8 s inside one shot are fixed fastest by splitting the station with a hard cut plus a 'cut' whoosh.
- Keep a warm grade at 0.05 or less over pale ground; 0.08 already reads as cream.
