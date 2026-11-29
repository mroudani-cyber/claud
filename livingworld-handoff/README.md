# LivingWorld 1.0.0

A standalone Paper 1.21.11 plugin (separate from VortexRealm): AI citizens who live on the server like players.

- They arrive one by one at random from server start, up to `population` (default 1000, max 10000). They are citizens, not counted as real players in the server list.
- Each has its own painted skin (served to players as a small extra resource pack), name, name colour, character and memory.
- No limits by default: they build what they imagine with no material limits, stay online 24/7 and build through the night.
- They design their own builds in a building language (houses, towers, lighthouses, domes, castles, walls, giant trees with huts, skyscrapers, farms, sugar cane farms, pens, gardens, plazas, windmills, armories), and friends help.
- Friendships, rivalries, gossip, gifts. Leaders found Kingdoms, Treeholds, Free Cities and Dominions; members choose roles.
- Diplomacy and war: quarrels build into wars; armory gear-up, rally speech, formation march, tactics (charge, pincer, archers, siege, night raid), morale, capture, peace, fireworks.
- Overlords: born tyrants follow a long plan (`overlord-days`, default 60): rise, arm, conquer the weak (absorbed into the dominion), invade the world. Good peoples ally against them.
- Minds: `core` (built-in, default, no AI needed), optional `local` model on the same machine, or `both`: `/civ mind <core|local|both>`.

## Install
Put `LivingWorld-1.0.0.jar` in `plugins/` and start the server. Settings: `plugins/LivingWorld/config.yml`.

Skins are served on port 8131 (`skins.port`). If the host has no free port, upload `plugins/LivingWorld/skins.zip`
somewhere with a direct download link and set `skins.public-url`.

## Commands (permission `livingworld.admin`, ops by default)
`/civ list | info <name> | factions | mind [core|local|both] | dream <name> | found <name> [kingdom|treehold|city|dominion] | join <name> <people> | war <a> <b> | peace <a> <b> | build <name> [kind] [tier] | give | tp | bring | goto | follow | say | kill | remove | debug | save`

Debug: `/civ debug bodies on` (bodies everywhere), `/civ debug speed 1-8`, `/civ debug free on`, `/civ debug conquest <dominion> <0-1>`, `/civ debug export <name>`.

