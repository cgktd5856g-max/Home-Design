# They Could Not Cut the Tree Down, So They Built Around It (E1): report

## What was built
A 40.0 s wordless vertical explainer (1080x1920, 25 fps), rendered in Blender Cycles from `project.py`.

The story:
- **The problem:** an old tree stands in the middle of the plot. An x-ray scan peels the lawn back to show its roots spreading wide. A ghost slab drops, the roots flash coral, the slab cracks and the tree leans, then it all rewinds.
- **The fix:** 16 sage screw piles spin down between the roots. The slab floats on them, clear of the roots.
- **The house goes up around the trunk:**
  - walls;
  - a curved glass atrium;
  - flexible rubber collars at floor and roof;
  - a roof with a ring opening for the trunk.
- **The proof:** a gust sways the tree, and the floor collar squashes as the trunk leans.
- **The fit-out:**
  - oak floor sectors cascade round the trunk, then a living area;
  - a 12-facet bench wraps the atrium, and its four drawers open packed with blankets, books, games and toys;
  - an 11-column storage wall fills with packed cubbies and baskets;
  - a kitchen with filled shelves, a worktop, drawers and a packed pantry.
- **The ending:** a man walks in, sits on the bench and leans back to look up the trunk. The lights come on, and it ends on a craning wide of the house with the crown rising from its middle.

Files in `out/`:
- `house_around_tree_long.mp4` (34 MB)
- `house_around_tree_long_sfx_only.mp4` (34 MB)
- `house_around_tree_still.jpg` (39.2 s)

Credits for the Poly Haven assets are in `CREDITS.md`.

## Shot list (final times)
| # | Time (s) | Shot |
|---|---|---|
| 0 | 0.00-1.10 | Low push-in up the tree, man in rear 3/4; the slab quadrant slams down by the lens |
| 1 | 1.25-2.45 | 3/4 overhead: the slab lifts aside, the x-ray ring peels the lawn to show the roots |
| 2 | 2.60-4.70 | Ghost slab, coral roots, crack, the tree leans; rewind |
| 3 | 4.85-7.40 | Overhead: 16 sage piles spin down between the roots |
| 4 | 7.55-9.35 | Pit level: slab quadrants settle on the piles, floating over the roots; lawn returns |
| 5 | 9.50-11.40 | Wide: walls, window, blind, south glass |
| 6 | 11.55-13.40 | Inside: curved atrium panes and floor collar rings land |
| 7 | 13.55-15.20 | High: roof halves, ring opening, roof collar |
| 8 | 15.35-16.70 | Low up the crown: the gust |
| 9 | 16.85-19.00 | Inside, close on the trunk: the collar squashes as it sways (hard cut) |
| 10 | 19.15-21.40 | Oak floor cascade, rug, sofa, table, lamp, plant (hard cut) |
| 11 | 21.55-24.00 | 12 bench facets and cushions land round the atrium |
| 12 | 24.15-26.80 | Four packed bench drawers open |
| 13 | 26.95-29.20 | Storage wall fills, baskets pull out (hard cut) |
| 14 | 29.35-31.30 | Kitchen, shelves, worktop, pantry, drawers |
| 15 | 31.45-35.90 | The slider opens, the man walks in, sits and leans back; lights on |
| 16 | 36.05-40.00 | Craning wide: the house around the tree, crown in a light breeze |

## Final hh_metrics (long cut)
All checks pass:
- `dmed`: 11.6
- `s10`: 0.59
- `calm`: 0.4
- `camera`: 6.67
- `fb`: 0.2
- `lum`: 160
- `sat`: 0.21
- `warm`: 26.3
- `len`: 40.0

Every second is 141 or brighter; the lowest is 141, at 39 s. There are no near-still stretches. The full output, including the qa and black-patch checks, is in `final_metrics.txt`.

## Render
- 1,000 frames at 720x1280, 16 samples, adaptive 0.04, bounces 4,2,2, without bevel.
- The render took 7 h 24 min (23:01-06:25 UTC), an average of 26 s a frame.
- Fixes afterwards: 6 frames re-rendered (3 min) and a re-encode (8 min).

## Reviews
- **Gate 1 (preview):**
  - round 1 scored 5.5, round 2 scored 6.5;
  - stopped after two rounds and moved on to the Blender look test, since the remaining notes were look notes that only Blender could show.
- **Gate 2 (Blender look):** 6/10. I fixed:
  - books and jars swapped for kit models;
  - folded items in the baskets;
  - a label-like square removed from the game boxes;
  - thin glass;
  - a smaller, calmer man.
- **Coordinator check:** approved, with four fixes, all applied:
  - brighter interior trunk shots;
  - packed bench drawers;
  - a filled kitchen;
  - a drifting sway shot with a visible collar squash.

## Honest notes
- **Fixes after the main render.** The first encode failed two checks: the 21.4 s camera swing passed through the trunk (one frame of bark, then a dip to 75 brightness), and second 12 averaged 138.
  - I added a hard cut after station 10 and re-rendered those 6 frames.
  - I lifted 11.4-13.6 s with a ramped gamma (up to 1.12) on copies of the frames.
  - Both cuts were re-encoded at crf 23 to get under 50 MB. At crf 19 they were 60 MB, and that version was pushed once before being replaced.
- **Black-patch scan.** It flagged 73 frames with more than 2% of pixels under 12. I checked them: they are real dark areas, the pit seen through the atrium glass at 12 s and the shade inside the open bench drawers at 24-27 s, not render faults. So I did not re-render them. The coordinator's 0.5% check counts 99 such frames, worst 2.72%.
- **The man** is the faceless kit man, kept at mid-distance and seen from behind or 3/4.
- **The kitchen** is plainer than the storage wall.
- **The collar flex** reads, but it is subtle.
- **Shared code:** the only change is three new sounds added to `pipeline/music.py` (`tr_rewind`, `tr_drill`, `tr_wind`). No existing name changed, and the coordinator accepted this.

## Lessons for next time
- Blender `--test` stills at 216x384 take about 3 s each, so a contact sheet at every 0.5 s costs about 7 min. Use it for the gate review, not the code preview.
- A single refracting surface for curved glass fogs whatever is behind it. Use a Fresnel mix of Transparent and Glossy (roughness 0.03) for thin glass.
- A Poly Haven tree can clear a roof: stretch it in z and prune the low crown faces inside the footprint in `world_hook`.
- An overhead view shows piles landing between roots in a way a section view cannot.
- Check every camera swing near a central object frame by frame in the final render. A glide that looks fine in preview can pass through the trunk in Blender; use `CUT_AFTER`.
- At 720x1280 upscaled to 1080x1920 with grain, crf 19 gave 60 MB for 40 s. Budget crf 23, which gave 34 MB with no loss visible on a contact sheet (not checked at full size).
- Put the brightness lift for dim seconds (ramped gamma on copies of the PNGs) into the encode script from the start, so that fixing it never needs a re-render.
