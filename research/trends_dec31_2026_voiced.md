# Voiced explainers: what is going viral now (31 Dec 2026)

How I looked:
- the channel /shorts pages of 8 known channels and 14 new ones, found through Shorts search (relevance, all time and this month);
- view counts from the public pages (likes are hidden logged-out);
- the first frame (frame0) and the thumbnail of the 12 top recent hits, studied for the hook.

## Top recent hits in our lane (architecture, homes, engineering; 3D; narrated)
| Views | Title | Channel | Note |
|---|---|---|---|
| 9.3M in 1 day | How to Fit 1 Million People in One Building | influxpicture | the hottest right now; a megastructure |
| 21M / 17M / 16M / 27M | How a Hole Becomes a Bunker / How a Bookshelf Becomes a Hidden Room / How a Painting Becomes a Secret Door / How a Snowdrift Becomes an Igloo | GroundNUp | the "How a X Becomes a Y" secret-room format; home based |
| 19M in 5 days | How Does a Helicopter Fly | 3D Eye | |
| 12M | This house breathes through the garden | Construido | recent |
| 11M | How a Two-Lane Road Becomes a 26-Lane Highway | TheCarMakersTV | 1 month old |
| 8.5M | How a Hole in Your Yard Becomes a Swimming Pool | youbuilt_it | 2 months old |
| 8.5M | This billboard is heated | Construido | recent |
| 8.3M | How Do You Build Your Own Lake? | NeuronCandy | recent |
| 8.1M | Why Do Road Lines Glow When Your Headlights Hit Them | OhThatIsHow | |
| 8.0M | How Dams Are Built | 3D Eye | recent |
| 6.2M | What's Above First Class? | Aviontra | |
| 4.2M / 2.6M | Why is there a bathroom hanging off this water tower? / Why does this pool have a hatch at the bottom? | Construido | the newest |
| 3.8M | One Rubber Ring Keeps the Whole Sea Out | Rhino Flims | |

## Formats that win
- **"How a X Becomes a Y"**: an everyday thing becomes something amazing (a hole becomes a pool, a bookshelf becomes a hidden room). It is the dominant title format, with at least 6 channels copying it.
- **"Why would / why does / why is there…"**: an odd sight, then the clever reason behind it (Construido).
- **"How to / how do you build…"**: the scale challenge (1 million people, your own lake, a bridge pillar underwater).

## The hook (frame 0)
- Frame 0 is already mid-action: dirt blocks flying out of a hole, a person splashing in a river, a mega-tower with a crowd at its foot, a car mid-manoeuvre. It is never an empty establishing shot.
- About 80% have a person (or a cartoon builder) in the first frame, giving a human scale and someone to care about.
- The ground is shown as a cut block: the "dirt cross-section" look (pool, bookshelf, painting, garden) shows the hidden part at once.
- The first line is the title question, spoken in the first 2-3 s, often as "If you…" or "How do you…".
- Most add word-by-word captions. We don't (owner's rule), so the voice and the picture must carry it.

## Voice, music, cuts (what we changed on 31 Dec)
- **Pace:** these narrators talk fast, about 170-190 words a minute, in short sentences with almost no gaps. Our new defaults are speed 1.1 and a 0.22 s gap (was 1.05 and 0.35).
- **Sound:** a produced narrator. `voice.py` now has a "pro" chain: rumble cut, de-mud, presence and air lift, de-esser, 3:1 compression and a hint of room. Speech levels are steadier: spread 6.4 dB, from 7.2.
- **Voice blending:** for example "am_michael*0.6+am_fenrir*0.4"; the hook line can be lifted with "gain": 1.5.
- **Sound design** (new `music.py` kinds):
  - 'hit' on the hook and on reveals;
  - 'cut', a whoosh into every hard cut;
  - 'riser' into the money shot;
  - 'pop' when parts appear;
  - 'ding' on the aha moment.
- **Music:** MUSIC "pluck_bars": "all" gives a livelier bed. Use a 0.25 s MUSIC "mute" just before the payoff line, then 'hit'.
- **Cuts:** cut on every sentence, hard cuts with a whoosh, never a hold longer than about 1.5 s. Push in or orbit in every shot.

Sample: `out/samples/audio_old_vs_new.mp3` (the old mix, then the new).

## Picks for the next batch
- V5 How to Fit 1 Million People in One Building (9.3M in a day).
- V6 How a Bookshelf Becomes a Hidden Room (17M; the painting version has 16M). It is a room, our home ground: packed storage applies.
- V7 How a Hole in Your Yard Becomes a Swimming Pool (8.5M; "your own lake" has 8.3M).

Next in line:
- This house breathes through the garden (12M)
- the heated billboard (8.5M)
- How dams are built (8M)
- stone circles in the ocean (21M)
- the crocodile river (13M)
- What's above first class (6.2M)

## 1 Jan refresh (the same 21 channels, one day later)

Fastest gains in 24 h:
| Gain in 24 h | Total | Title | Channel |
|---|---|---|---|
| +2.2M | 6.4M | Breaking down the design of Lucky Knot Bridge | architecturetimmy |
| +1.7M | 11.0M | How to Fit 1 Million People in One Building | influxpicture (our V5) |
| +1.7M | 10.0M | How Do You Build Your Own Lake? | NeuronCandy3D |
| +1.6M | 1.7M | This door hangs three meters high | Construido (Selbstgebaut3Des): our V11 |
| +1.5M | 4.0M | Why Don't Airplanes Flap Their Wings? | aviontra |
| +1.3M | 5.1M | Why Do Train Wires Zigzag Instead of Running Straight | OhThatIsHow |
| +1.1M | 1.6M | Can 180 People Pedal an Airliner Into the Air? | aviontra |
| +1.0M | 13.0M | This house breathes through the garden | Construido (our V8) |
| +0.6M | 3.2M | Why does this pool have a hatch at the bottom? | Construido |

New since 31 Dec:
| Views | Title | Channel |
|---|---|---|
| 1.6M | Build Your Own Projector | 3D Eye |
| 1.0M | This Is What Happens When You Put Crocodiles in Your Pool | Construido |
| 0.6M | This Is What Happens When You Put Wheels on Your House | Construido |

Notes:
- Construido's home "mystery feature" format ("This door hangs three meters high", "Why does this pool have a hatch…") is the hottest home-based format right now. Each is a strange feature of a house, then the clever reason.
- Next in line for us:
  - a house on wheels;
  - the pool hatch;
  - the lake (10M and still climbing).
