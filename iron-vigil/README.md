# IRON VIGIL
First-person campaign, 2030. Story: `docs/STORY.md`. How it is built: `docs/CRAFT.md`.

Everything here is computed by the code in `make/`: no asset packs, no scans, no motion capture.

| Step | Command | Makes |
|---|---|---|
| Surfaces | `python3 make/matter_out.py [names]` | `game/tex/` |
| Look at them | `python3 make/look.py out.png names...` | a sheet under a low lamp |
