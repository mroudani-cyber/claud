# CMCPVP arenas

Eight original PvP arenas, generated block by block by `gen_arenas.py`. All of them are floating islands with a flat, fair fight area in the middle. A barrier box keeps players inside, and both spawns are point-mirrored so neither side has an advantage. Every arena also gets a detail pass: lantern posts around the fight area, low broken walls inside as mirrored cover, and ruins, fallen logs and flower patches outside.

| Arena | Size (x × z, height) | Theme | Good for |
|---|---|---|---|
| Crimson Ring | 135 × 137, 83 | Giant red and brown mushrooms around a grass pit, red/white rim | NoDebuff, Sumo-style boxing |
| Deep Quarry | 141 × 136, 88 | Stepped stone quarry, mine rails, timber frames, spruce rim | Builduhc, Gapple |
| Frostbite | 126 × 129, 73 | Snowy cliffs, ice ponds, spruces as cover, spectator stands | NoDebuff, Combo |
| Riverside | 104 × 105, 55 | River, bridge, brick road, camps, oaks | Classic, Archer |
| Netherrift | 109 × 113, 66 | Nether-brick floor, lava moat, obsidian spires | Gapple, Debuff |
| Sunfields | 129 × 129, 55 | Wide open meadow, hay-bale cover, birch groves, lookout towers | NoDebuff, Boxing, Combo |
| Mesa | 128 × 128, 66 | Desert canyon with banded terracotta cliffs, cacti, sandstone pillars | Builduhc, Archer |
| Old Ruins | 118 × 114, 57 | Cracked temple floor, broken pillars as cover, colonnade, big oaks | Classic, Gapple |

## Files

- `out/<arena>.schem`: Sponge schematic, for WorldEdit 7 or FAWE on 1.13+ servers.
- `out/<arena>.schematic`: MCEdit schematic, for WorldEdit 6 on 1.8 servers.
- `out/arenas.json`: size and both spawns for each arena, relative to the paste corner.
- `out/cmcpvp-arenas-3d.html`: 3D preview. Open it in a browser; use Walk to look around in first person.

## Pasting

1. Put the files in `plugins/WorldEdit/schematics/` (or `plugins/FastAsyncWorldEdit/schematics/`).
2. In an empty void world, stand where the arena's corner should go and run:
   `//schem load crimson_ring` (1.8 WorldEdit: `//schematic load mcedit crimson_ring`)
   then `//paste -a` (`-a` skips air, so nothing nearby is erased).
3. The paste origin is the schematic's lowest north-west corner, at your feet. Add the spawn offsets from `arenas.json` to your paste position.
   Example: pasted at 1000 0 1000, Crimson Ring spawns are `1043.5 41 1066.5` (yaw 270, facing east) and `1092.5 41 1067.5` (yaw 90, facing west).
4. Register the two spawns in your practice plugin's arena setup (usually `/arena setspawn 1` and `2` while standing on them).

The barrier box is part of the schematic. Remove it with `//replace barrier air` inside a selection if your plugin handles borders itself.

## Regenerating

```
python3 gen_arenas.py out
```

The output is identical on every run because every generator uses a fixed seed. To make a variation, change a seed or a size in the generator.
