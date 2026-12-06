# Unstable SMP

**UnstableStory 1.0.39.1** and **UnstableKingdoms 1.0.53** in one jar, made for a
multiplayer Fabric server (Minecraft **1.21.11**, 10–20 players).

Neither story is changed. Both original mods ship inside `UnstableSMP-<version>.jar` (Fabric
jar-in-jar) exactly as they were. This mod adds the multiplayer layer on top.

## How it plays

1. **Unstable Story comes first.** Play it solo, or team up:
   - `/flstory party invite <player>` and `/flstory party join <player>`. These are the story's own party commands.
   - Everyone in a party shares one story progress. Each member picks a story character.
   - **Parties are now saved.** In the original mod they vanished on restart and the party's progress was orphaned. Now everyone is put back in their party when they log in.
   - **Not in a party?** Your story is your own, and you can finish it alone.
   - **Bigger parties get tougher bosses.** A story boss gets +1 totem for each extra party member at the fight (configurable).
   - Only one party can run a story mission at a time, because the story characters exist once. Other players get a "[JOIN THEM]" button or do Freeplay jobs meanwhile. That's the original mod's design and is unchanged.
2. **Finish the story, then go to Unstable Kingdoms.** When your story is done, you get an **[ENTER UNSTABLE KINGDOMS]** button (or type `/kingdoms`). `/story` takes you back.
3. **Allies work in both worlds.**
   - `/allies` opens the menu. Commands: `/allies add|accept|remove|list`.
   - Allies can't hurt each other. Party members can hit each other (so you can fight the friend playing eggchan), but a party hit never kills (`partyFriendlyFire`). Story arena duels and the colosseum still work.
   - It's `/allies`, not `/ally`, because Unstable Kingdoms has its own `/ally <hero>` and `/party`.
     Those are left untouched.
4. **Character picker.** On their first visit to the Story server, each player gets a menu with a head for
   every Unstable SMP character (62). `/characters` reopens it any time.
   - **★ OWN STORY**: only Spoke and ClownPierce have missions of their own. Wemmbu plays the main
     storyline. The other playable characters play the main-story missions they appear in, from their
     side. Each head says honestly which it is.
   - **Party members** can pick **any** character. They become that character whenever it's in the
     leader's mission, and watch otherwise.
   - Each head wears the character's **real skin**: the same signed texture the story dresses its bot
     in, read from `config/unstablefarlands/skins/`. The title is their **real in-game name**
     (ParrotX2, TheobaldTheBird...), with the story's nickname, role and storyline underneath.
   - Picking goes through the story's own `Party.pick`, the same as the J journal. Party members'
     picks are saved across restarts.
5. **Menus** (MCPVP-style: black glass frame, bold coloured names, the selected option glows).
   - `/menu` is the hub: characters, story party, allies and travel.
   - `/storyparty` shows members (the leader can remove them), lets you invite online players, accept
     invites and leave.
   - Every button runs the story's own party code, so nothing behaves differently from the commands.
6. **Story menu** (`/storymenu` or `/journal`): the J journal as a chest menu for players without the
   mod. It has start / continue / pause / retry / checkpoint and the chapter list for your character.
   Picking Wemmbu in `/characters` starts the main storyline. Picking another storyline character
   opens their chapters. Objectives show above the hotbar for players without the mod.
7. **Chat.** `/pc <message>` is story party chat. `/ac <message>` is chat to your online allies.
8. **Rejoining a mission.** A party member who logs back in during a mission is put next to the
   party with their kit, using the story's own catch-up.
9. **Discord (optional).** Set `discordWebhook` to post "X finished Unstable Story!" and "update
   downloaded".
10. **Backups.** The stories' save data plus parties, picks and allies are zipped into
   `world/unstablesmp-backups/` on every start and once a day. The newest 20 are kept
   (`backupsToKeep`).
11. **Commands.**
    - `/smpadmin reload`: re-read the config without a restart
    - `/smpadmin backup`: back up now
    - `/parties`: party finder (ask to join; leaders: `/parties close|open`)
    - `/ready`: answer a party ready check (a READY / NOT YET menu pops up; it starts by itself after 10 s; leader: `/ready now`)
    - `/sidebar`: hide/show your scoreboard
    - `/smpadmin` (no arguments): admin panel menu
    - `/squad` or `/orders`: the story's squad orders (follow, go there, charge, guard) as a menu, for players without the mod
    - `/update`: download the newest version and restart safely (see Auto-update)
    - `/smpadmin character <player> <character|none>`: set what someone plays (same as clicking it in the menu)
    - `/smpadmin look <player> <name|off>`: make someone look like any account (name + skin) to everyone else
    - `/smpadmin finished <player> true|false`: set whether someone counts as having finished the
      story, for the Kingdoms gate
12. `/smp` shows a summary in game.

## Arena and lobby (2.0.0)

Two big builds an admin can place anywhere, made block by block by the mod (no schematic files):

- **Arena** (277 x 277): a Roman colosseum with three storeys of arches, a ruined top like the real
  one in Rome, seating with aisles, gladiator gates and the emperor's box, inside a castle with
  nine towers, a gatehouse with portcullis, moat and drawbridge, a timber-frame village, fountain
  and market, all in hills with forests and a winding road.
- **Lobby** (129 x 129): an Italian hilltop piazza with a star-pattern pavement, an obelisk
  fountain and eight domed pavilions, one per menu (Characters, Story, Party Finder, Squad, Allies,
  Arena, Kingdoms, Main Menu), each with a clickable sign and a floating title. Cypress avenues and
  olive groves on the slopes.

Commands (op):

- `/smpadmin build arena` or `/smpadmin build lobby`: shows what will happen, then click [BUILD HERE].
  It's centred on you, at the height you stand on. It builds over a minute or two while the server runs.
  The outer edge blends into the land around it.
- `/smpadmin build undo`: puts the land back from the last build (chest contents aren't restored).
- `/smpadmin build cancel`: stops a build halfway.

Players: `/arena` (the arena floor), `/arena gate` (the castle gate), `/lobby`. Building the lobby
in the overworld also makes it the world spawn. Both show up in `/menu` once built.

## Essentials and settings (2.1.0)

Commands for everyone (both servers):

- `/spawn`: the lobby if one is built, otherwise the world spawn
- `/sethome [name]`, `/home [name]`, `/delhome <name>`, `/homes`: up to `maxHomes` (3) homes
- `/tpa <player>`, `/tpahere <player>`, `/tpaccept [player]`, `/tpdeny [player]`, `/tpcancel`
- `/back`: where you were before your last teleport, or where you died (not inside story missions)
- `/afk`: AFK players are also marked automatically after `afkMinutes`, and don't hold up ready checks
- `/settings`: your own toggles (sidebar, objective bar, mission titles, teleport requests, party
  join requests, arena messages, menu sounds), saved across restarts. Operators also get
  **Server settings**: every option below as buttons, saved to the config file and applied at once.

Rules that keep the story and fights fair. They apply to every teleport: `/spawn`, `/home`, `/tpa`,
`/back`, `/lobby` and `/arena`.

- No teleporting during a running story mission, and nobody can `/tpa` to someone who's in one.
- No teleporting for `combatTagSeconds` (10) after hitting or being hit by a player.
- A `teleportDelay` (3 s) countdown, cancelled if you move or get hurt. Operators teleport instantly.
- A `teleportCooldown` (5 s) between teleports.

Protection (`protectBuilds`):

- Only operators can break or place blocks in the arena and lobby. This also covers water, lava,
  fire, TNT, armor stands, crystals and spawn eggs.
- Doors, buttons, chests and the clickable signs still work for everyone.
- Hostile mobs that appear in the lobby are removed, so creepers can't blow it up.

Stability:

- Every part of the mod has its own error guard, so one problem can't stop the others or crash the server.
- Menu clicks are rate-limited (`menuClickCooldownMs`).
- Config numbers are kept in safe ranges.
- A typo in the config file doesn't reset it: the server keeps the previous settings and logs the error.

## Why two servers

The two mods were built to switch each other off per world:
- Kingdoms is on only in a world whose name contains `kingdom`.
- Story runs everywhere else.

Both also reshape the overworld. So "Story, then Kingdoms" means two Fabric servers with the
**same mods**. Players hop between them with Minecraft's built-in transfer: no proxy, no
reconnecting by hand.

| | Story server | Kingdoms server |
|---|---|---|
| `server.properties` → `level-name` | `world` | `kingdoms` (must contain "kingdom") |
| `server.properties` → `server-port` | `25565` | `25566` |
| `server.properties` → `accepts-transfers` | `true` | `true` |

Both can run on the same machine.

## 2.3.3: always-online bot

- A bot called `AlwaysOn` stays logged in all the time, so hosts that shut down an empty server always see someone online. It runs inside the server: no PC needed.
- It sits at world spawn in spectator mode: it can't be hurt, mobs and the story ignore it, and it doesn't block sleeping. If it gets kicked or the server restarts, it comes back within 30 seconds.
- Needs VexBot (the bot mod the story already uses). Turn it off or rename it in `config/unstablesmp.json`: `alwaysOnBot`, `alwaysOnBotName`.
- Check your host's rules first: some free hosts forbid bots that keep a server online.

## 2.3.2: Kingdoms on the same server

- `/kingdoms` (or the hub's "Go to Unstable Kingdoms") no longer needs a second server. It switches this server to its Kingdoms world: save, 15-second countdown, restart, and everyone is in Unstable Kingdoms. `/story` switches back.
- If there's no Kingdoms world yet, a fresh one called `kingdoms` is made on the restart.
- Admins can always switch. Other players can only when they're alone online, because the whole server goes along.
- The server has to come back up by itself after it stops (the included `start.sh` / `start.bat` do that).
- Only if `kingdomsHost` / `storyHost` are set in `config/unstablesmp.json` are players sent to a separate server, as before.

## 2.3.1: you stay the character you picked

- Pick a character while a mission is already running (right after joining, from /characters or the journal) and the mission now restarts as that character. Before, you kept Wemmbu's place and kit and your character stayed a bot until you rejoined or it died.
- The character you play is never also spawned as a bot next to you (no second Eggchan, no leftover Wemmbu stand-in).
- Party members step into their character's place, with its kit, the moment it appears in the mission.
- Works for the whole storyline: solo players, party leaders and party members.

## 2.3.0: play the beta storyline as a character

- Whoever starts a chapter **is Parrot**: Parrot's skin, his lines shown as theirs (`» [Parrot - you]`), and his gear.
- Other players get the squad: Reina, Flame, Skrilly, Lettuce, Theo, Saps, CODMaster, Billy.
- Choose anyone instead (Clown, ShoeBilly, ...): `/storybeta as <character>`, or the head button in `/storybeta`.
  - You say that character's lines and their NPC is gone.
  - You still follow the story: wander more than 110 blocks off the path and you're brought back.
- Every chapter gives its own gear (bow, invisibility, mace, elytra...). Your own items come back when the chapter ends, even if you were offline.
- New scenes: the ice boat ride, Clown's happy ghast flight back to the wall, and the horse legion's vanguard on the Nether roof.
- Click a chapter before the places exist and they build themselves first, then the chapter starts.
- All the places are rebuilt from the video's footage, nine of them now (built about 280 blocks apart):
  - **High Water**: walled half-timbered town with teal roofs, canals, farms, the sea cave with its ship.
  - **Clown's castle**: the blue-ice tunnel, gothic deepslate spires, beacons and lava trenches, the hall and library.
  - **Kingdom of the Caves**: the snowy mountain with a dark cavern city inside, the throne hall, the ice tunnel.
  - **Ntopia**: palaces with teal domes, the round cypress colonnade, the leaders' table, the muster plaza.
  - **Guardian City**: the boardwalk town, palace tower, aqueduct, causeway, beacon island and the fleet.
  - **The Nether roof**: bedrock plains, the cobblestone, obsidian and gold-roofed shelters, the orbital machine in the sky.
  - **The Amplified**: eight leaning stone monoliths (TEN, RIA, JIN) round the pigpen key, the void ravine and the white city with its capitol, spear statue and gold bridge.
  - **Treebo**: giant jungle trees with round bamboo treehouses, bamboo and rope bridges, the tavern, the festival hall in the cliff, the stone statues.
  - **The Mist**: the floating islands over the fortress, the stone hall with the wooden and gothic tunnels, the battleship in the sea ice, the grey gothic city and Ten's hut.
- Skrilly's timing book and Ten's cipher book carry the exact text seen in the video.

## 2.2.0: worlds, the SMP map, kits, cannons and the beta storyline

**One server, several worlds.** `/smpadmin` → **Worlds** lists the world folders. Each one is set to
**Story**, **Kingdoms** or **SMP**, and **Play this world** switches the server to it (safe restart). The
setting is stored in `<world>/unstablesmp-mode.txt`.

**The SMP map** (mode SMP, e.g. your 10 GB map `world`):
- The story and Kingdoms are kept out of it completely.
- **Map reset**: the first start saves a copy to `world-original`. Every `mapResetDays` (default 4), the
  map is put back to that copy. Players get warnings 5 minutes and 1 minute before the restart.
  Your panel must restart the server when it stops (Bao hosting: auto-restart on).
- **/kits**: Wemmbu, Spoke, ParrotX2, King Saps, ClownPierce. Each has full netherite gear and their
  signature weapons, and you look like the character. Spoke's Enchanted Totem pops like a totem, then
  gives Strength II, Resistance II and Regeneration III.
- **Cannons** (right-click, up to 200 blocks): Orbital Strike, Wither Cannon, Wolf Cannon, Arrow Cannon,
  Null Army Horn.
  - Cooldown: `weaponCooldownSeconds`.
  - They never fire at the arena or lobby.
  - With `smpCannonsBreakBlocks` off (the default), they hurt players but don't break the map.
- Wars, map bots and the MCP link come in the next update.

**BETA storyline (operators only): `/storybeta`.** "The Nether War" follows Parrot's video
*50,000 Player Minecraft War: Nether VS Overworld* in 8 chapters: the same events, places, people and
numbers, told in our own words.
- **The sites.** Run it in your story world. `/storybeta build` builds 8 sites in a row east of you:
  - High Water City
  - Clown's castle
  - the Kingdom of the Caves and its ice boat tunnel
  - Guardian City and the battleships
  - the Nether roof and the orbital machine
  - the Amplified (gold monoliths with the pigpen cipher, the void ravine, the stasis chambers)
  - Treebo Village with the statue
  - the floating islands, the Mist and Ten's house
- **Playing.** Pick a chapter in the menu. Everyone within 64 blocks joins.
- **The cast.** Characters are mannequins with their skins. Change names and skins in
  `world/unstablesmp-beta-cast.json` (Skrilly, Torin, Prism Marina, DTown Cat, Pajama Sammy, Ten,
  Ember Rat and Fere have no username set).
- **Voices.** Lines come with short "voice" blips, not anyone's real voice.
- **Deaths.** Dying in a beta chapter doesn't count: you're healed and sent back to the last checkpoint.
- **Ending.** When a chapter ends, everyone goes back to where they were.

## Install

**Each server's `mods/` folder:**
- `UnstableSMP-1.9.0.jar` (this). Don't add the separate Story or Kingdoms jars as well.
- Fabric API for 1.21.11
- **VexBot** 3.1.15+. The story characters and kingdom NPCs are VexBot bots.
- **Unstable Generation** 1.0.7+. The Story needs it.

**Players can join without any mods.** The story's only custom item (the Serpentbound Compass) is
swapped for a vanilla compass at build time (`tools/PatchStory.java`). The story points it at the
mission target exactly the same way. Without the mods, players miss the client-only parts: the J
journal, choice and cutscene screens, on-screen mission displays and mission music.

**For the full experience,** players install the same four jars in their own `mods/` folder (Fabric 1.21.11). The custom
screens, books and effects are client-side.

## Config: `config/unstablesmp.json` (created on first start)

```json
{
  "kingdomsHost": "play.yourserver.net",
  "kingdomsPort": 25566,
  "storyHost": "play.yourserver.net",
  "storyPort": 25565,
  "sharedDataDir": "/srv/unstable-shared",
  "requireStoryForKingdoms": false,
  "protectPartyAndAllies": true,
  "allowArenaDuels": true,
  "saveParties": true,
  "bossExtraTotemsPerPlayer": 1,
  "bossExtraTotemsMax": 6,
  "autoUpdate": true,
  "updateRepo": "Rayanboonty/3Dmodel",
  "updatePrereleases": false,
  "discordWebhook": "",
  "backupsToKeep": 20
}
```

- Use the **same file on both servers**.
- `sharedDataDir`: a folder both servers can reach. Allies and "who finished the story" are kept there so both servers agree. Leave it empty and each server keeps its own copy.
- `partyFriendlyFire` (default `true`): party members can hit each other (allies from `/allies` stay protected).
- `characterLook` (default `true`): players look like the character they play to everyone else: the
  name above the head, the tab list and the character's real skin. Only the other players' screens
  change; the server keeps the real name, so the story, commands and chat are unaffected.
- `armyPercent` (default `150`): size of story armies, crowds and reinforcement waves; `100` = the story's own numbers.
- `soldiersPerSide` (default `30`, story's own `15`): soldiers alive at once per side.
- `activeSoldiers` (default `40`, story's own `24`): soldiers fighting at once. Lower these if the server lags.
- `sidebar`, `missionTitles`, `readyCheck` (all `true`): scoreboard, mission title/results screens, party ready check.
- `objectiveBar` (`true`): players without the mod on their own game see the story objective, distance and direction in a bar at the top of the screen.
- `armyPerExtraPlayer` (default `15`): armies grow 15% per extra player in the biggest party online (max x2).
- `requireStoryForKingdoms`: `true` sends players who haven't finished the story back to it. Needs `sharedDataDir`.

## Auto-update

Servers and players' games check GitHub for a newer Unstable SMP when they start, and servers check
again every 6 hours. A newer version is downloaded and verified (size, SHA-256 checksum, and that it
really is this mod), then used from the **next restart**. Players stay on the same version as the
server without doing anything. `/smp` shows the version and whether an update is waiting.

**To publish an update:**
1. Raise the version in `fabric.mod.json` **and** `Updater.VERSION` (the build refuses if they differ).
2. Run `./build.sh ...`.
3. On the GitHub repo set in `updateRepo` (default `Rayanboonty/3Dmodel`, which must be **public**),
   create a new release and attach `UnstableSMP-x.y.z.jar`.

**Update right now from the console:** `/update` (console or op) downloads the newest release,
counts down 15 seconds in chat, then restarts the server without losing progress:
running replays are ended first (the story keeps your real inventory only in memory during a
replay), watchers get their game mode back, parties/picks are saved, a backup zip is made, and
then Minecraft's normal stop saves the world, players and story data.
- `/update check`: only download (installs on the next restart)
- `/update restart`: safe restart without checking for updates
- `/update cancel`: stop the countdown

Minecraft can't start itself again, so run the server with `server-scripts/start.sh` (Linux/macOS)
or `server-scripts/start.bat` (Windows): they start it again 10 seconds after it stops. On a
hosting panel, turn on its auto-restart / "restart on stop" option instead.

Releases marked "pre-release" are skipped unless `updatePrereleases` is `true`, so you can test on
one machine first. Turn updates off with `"autoUpdate": false`.

## Build from source

```bash
./build.sh /path/UnstableStory-1.0.39.1.jar /path/UnstableKingdoms-1.0.53.jar [/path/fabric-api.jar /path/VexBot.jar /path/UnstableGeneration.jar]
# extra jars after the first two are bundled inside (jar-in-jar)
# -> build/libs/UnstableSMP-1.9.0.jar
```

The build needs only Java 21, Mojang's servers and GitHub. Fabric's maven isn't required.
`stubs/` holds compile-only copies of the few Fabric API hooks this mod uses. They're not
packed into the jar.

## Code

| File | What it does |
|---|---|
| `PartySaver` | Saves and restores story parties (`world/unstablesmp-parties.json`) |
| `Allies` | `/ally` commands; no friendly fire for allies and party members |
| `BossScaling` | Extra boss totems for bigger parties |
| `CharacterMenu` | Character picker menu, `/characters` |
| `Menus`, `Gui`, `Skins` | `/menu`, `/storyparty`, `/allies` click menus |
| `Extras` | `/pc`, `/ac`, rejoin catch-up, Discord, backups, `/smpadmin` |
| `Updater` | Auto-update from GitHub releases |
| `Disguise` | Players look like their character (name + skin) |
| `Army` | Bigger story battles (`armyPercent` etc.) |
| `Restart` | `/update`: download + safe restart |
| `Watch` | Story watch mode: `/playnow`, no stuck spectators |
| `KitRepair` | Puts back missing VexBot kits (from Unstable Kingdoms' 709) on every start |
| `StoryMenu` | `/storymenu`: start, continue, chapters, objectives |
| `Journey` | Story → Kingdoms hand-off, `/kingdoms`, `/story` |
| `Shared` | Allies and story completion shared by both servers |
| `SmpConfig` | `config/unstablesmp.json` |

`PartySaver` reads UnstableStory's party table by reflection, so it's written for story
**1.0.39.x**. On a different story version it switches itself off and logs an error
instead of crashing.
