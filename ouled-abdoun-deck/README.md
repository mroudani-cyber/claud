# Bassin phosphatier des Ouled Abdoun — Khouribga

## v2 (current): `Bassin_Ouled_Abdoun_Khouribga_v2.pptx`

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
