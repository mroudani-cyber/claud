# Bassin phosphatier des Ouled Abdoun — Khouribga

## v3 (current): `Bassin_Ouled_Abdoun_Khouribga_v3.pptx`

A **documentary-style** deck in French: 39 slides in seven chapters plus a prologue and an epilogue
(see `storyline_v3.md`).

- **Chapter cards** that look like a film: letterbox bars slide in and out, a large chapter numeral morphs
  from one card to the next, and a full-bleed image slowly zooms (Ken Burns). Chapter V opens on a
  Blender travelling shot through a mine trench.
- **Richer text:** each slide has 3 to 5 paragraphs that appear one after another (fade + rise), plus key-figure
  panels, documentary location stamps and a schematic of phosphate genesis.
- **Continuity across the deck:** a progress bar grows from slide to slide. The timeline marker moves through
  1917 → 1921 → 1923 → 2014 → 2025, the strata come back with the K/Pg line, fossils rise from their layer, the
  railway, slurry and water lines draw themselves, and the map dives into the ISS photo.
- **3D:** `blender_scene.py` adds cinematic stills (`shot_close`, `shot_trench`, `shot_wall`, `shot_aerial`) and
  a second video (`video2` → `assets/trench.mp4`).
- `build_deck_v3.py` builds the deck. It reuses `morph_engine.py`, which now also has the `rise` entrance and the
  `kenburns` loop.

## v2: `Bassin_Ouled_Abdoun_Khouribga_v2.pptx`

A 20-slide deck in French, led by photographs.

- **Real photographs** from Wikimedia Commons, with their licences recorded in `photos/credits.json`.
  - Each photo is credited on its slide and on slide 20.
  - CC BY / CC BY-SA require attribution: keep the credits if you reuse the photos.
- **3D renders made in Blender** (`blender_scene.py`, run with `pip install bpy` on Python 3.11):
  - `hero`: the block of benched strip-mine trenches → `assets/hero3d.png`
  - `layers`: six strata rendered separately for the exploded view → `assets/layer_*.png`
  - `video`: an orbital flyover → `assets/flyover.mp4`, a looped video that plays muted on slide 1
- **Morph on every slide.** `morph_engine.py` builds each scene from one global actor list:
  - every actor keeps the same `!!name` from slide to slide
  - ghosts are generated automatically, so nothing pops in or out
  - actors interact across slides: the header comes from the title, the bars split, the timeline marker slides, the fossils emerge from their layer, the pipelines draw themselves, and the map dives into the ISS photo
- `build_deck_v2.py`: builds the deck (`pip install python-pptx lxml pillow`).
- `storyline_v2.md`: the storyline and the Morph beat map.

Morph, video autoplay and loops need PowerPoint 365 / 2019+. Other apps fall back to Fade.

The maps and the 3D block are **schematic**. Basin outlines and layer colours are indicative only.

## v1: `Bassin_Ouled_Abdoun_Khouribga.pptx`

The first version: 16 slides built with matplotlib renders (`render_assets.py`, `build_deck.py`, `storyline.md`).
