# Lite patch for the 2.3.3 fork (voice + AI build)

Recompiled classes swapped into that fork's jar to fit a 6 GB host.
Voice recognition (Vosk), Piper and the local/Director AI are untouched.

- Bot caps: soldiers per side 20 max (default 12), fighting soldiers 24 max (16),
  army size 100% max (75), +% per party member 25 max (5), war army 10 max (5),
  citizen bots 5 max (2), roamers 2 max (1), FFA fighters 10 max (was 40),
  story bots 70 max (was 210+). Existing configs are clamped down on load.
- Bots.spawn refuses new bots while the heap is over 80% full.
- 24/7 (KeepAlive, its own main entrypoint): an always-on spectator bot at world
  spawn (alwaysOnBot, alwaysOnBotName) so free hosts never see an empty server, and a
  memory watchdog (memoryWatchdog, memoryWatchdogPercent=90) that clears roaming map
  bots before the host kills the server for running out of memory.
- Version 2.3.3.2 (fabric.mod.json also lists dev.unstablesmp.KeepAlive under main).

Build: compile src/*.java against the fork's own classes + its nested jars,
then zip the classes into a copy of the fork jar.

## 2.3.4 - FFA is the story

- Story mode removed: Mode never runs a world as STORY any more (story worlds run as the
  FFA/SMP map), so no chapter pop-ups. The story jar stays only as a library (characters,
  kits, orbital strikes).
- Roles (new entrypoint): the character you pick is who you are. ParrotX2 = King of Nutopia,
  Saparata = King of Cindercrest, ClownPierce = King of the Nether, SpokeIsHere = Leader of
  NULL, LettuceK = Head of the LAW, Jaden_MAN = Pirate Captain, yungyx = King of the Caves;
  anyone else is a wandering pro. Every roleEventMinutes (8) something happens to you: raids
  on your kingdom with your own guard beside you, revenge raids, assassins, envoys, great wars;
  wandering pros get bounty hunters, bandits, duels and job offers. It scales up while you win
  and backs off (truce envoy) after you die twice.
- Bots know who you are: persona includes your title, whether they serve you or are at war
  with you, recent events and the last lines of your conversation. More varied built-in lines.
- Orbitals: the story's orbital rods queued strikes that never fired with the story off; the
  strike tick now runs. Fireworks: every plain rocket gets flight duration 3.
- Voices: default Piper voice is the multi-speaker libritts_r model; each bot gets its own
  speaker (and old configs on the single "ryan" voice are moved over).
- AI: localModelUrl "groq" + localModelKey uses Groq's hosted models (llama-3.3-70b-versatile).

## 2.3.5 - no made-up builds

- Campaign (the other AI's act-based storyline) is off, and its "Nutopia" (a 19x19 log box
  on coarse dirt) is never built again, even if the campaign is switched back on.
- The AI director's "build" tool is removed, so the AI model can't place invented structures.
- Nutopia stays unbuilt until a real build (schematic or world download) is available.

## 2.3.6 - The Showrunner

- The AI director's instructions are now the Showrunner prompt (showrunner-director.txt):
  episodes with hook / rising action / climax / cliffhanger, the five eras, bots with public
  goal / secret goal / breaking point kept in the chronicle, no railroading, escalation after
  about 20 quiet minutes, no invented builds, at most ~12 bots on screen.
- It is read from config/unstablesmp-director.txt (written on first start); edits apply on the
  next turn without a restart.
- Each turn ends with the 4-part report (assessment, bot directives, trigger, contingency),
  logged as [Showrunner] and saved to logs/showrunner-latest.txt. The small-model path keeps
  a one-line summary instead.
- With Groq as the model, director turns are at most every 120 s (rate limits).

## 2.3.7 - Claude as the Showrunner over MCP

- McpLink rewritten: token accepted in the path (/mcp/TOKEN) so Claude connectors (URL only,
  no headers) can connect; the Showrunner prompt is the MCP server's instructions and a
  "showrunner" MCP prompt.
- directorMcpTunnel (default on): starts a Cloudflare quick tunnel (cloudflared downloaded on
  first use) so no extra port or HTTPS is needed on the host. The https connector URL is printed
  as "[MCP] ===== Claude connector URL" and saved to config/unstablesmp-mcp-url.txt. It changes
  on every restart.
- While Claude is calling tools (last 5 min), the built-in director waits.

## 2.3.8 - /mcp command (ops)

- /mcp: shows the Claude connector URL ([COPY] and [OPEN] buttons) and whether Claude is directing.
- /mcp connect: opens the public tunnel if it's closed and posts the URL when it's ready.
- /mcp newcode: makes a new secret code (the old URL stops working).
- /mcp disconnect: closes the public tunnel.

## 2.4.0 — bots with a mind

Bots near players are no longer statues following a script:

- **Mind** (`Mind.java`)
  - Every bot gets a fixed personality, seeded from its name and title. Archetypes include schemer, loyal underdog, joker, grumpy veteran and greedy trader.
  - It has needs (energy, food, company, fun, safety), a mood, 30 memories, and a relationship score with every player (affection, hits, gifts).
  - Minds are saved to `world/data/unstablesmp_minds.json`, so bots remember you across restarts.
  - Every second a bot perceives:
    - nearby players: who is looking at it, crouching or sprinting, what they hold and their armour;
    - their title and kingdom (king or rival king);
    - other bots, mobs and dropped items;
    - the time, the weather, caves, and its own health.
  - Events reach every bot within earshot and interrupt what it's doing: hits, deaths (who killed whom, falls), TNT, griefing, joins, chat and voice.
- **217 behaviours** (`Acts.java`), chosen by how well they fit the moment, the bot's needs and its personality, with noise so bots stay unpredictable:
  - 179 a bot chooses on its own: idle life, survival and work, social with players, bot-to-bot conversations.
  - 38 reactions to events: fighting back or fleeing, grieving, revenge, flinching at explosions, gestures while being talked to.
  - Duty bots (wars, raids, summons, followers) keep their orders and only get the gestures that don't move them.
- **Body** (`Body.java`) carries the behaviours out:
  - looking smoothly, nodding, head-shaking, crouch-greeting, jumping, swinging, sprinting;
  - walking (to a player, around them, away, home, high ground) and following;
  - eating with sounds, throwing gifts at players, hitting mobs;
  - mining natural blocks with crack animation, placing torches at night, pillaring up to look out (and removing the pillar).
  - Protected areas are never touched.
- **Phrases**
  - Roughly 90 situation categories with blanks (player, title, kingdom, rival, time, item, the dead friend...).
  - Never the same line twice in a row per bot, and no line repeated server-wide within the last 80.
  - Voice and chat replies use them when no AI model is available, so no more "hm / true / sup".
- **AI thinking** (`MindThink.java`)
  - The 4 bots nearest players (configurable), plus any bot awakened with `/mind <bot> awaken`, ask the AI model every 30 s what they want to do.
  - The model sees their personality, feelings, memories, what's around and the server news. It picks a behaviour, writes the line, and sets a goal.
  - Works with the bundled local model (`LocalBrain`: llama.cpp + Qwen2.5-0.5B, started automatically), Groq, Ollama or any OpenAI-compatible URL.
- **Commands:** `/mind` (list), `/mind on|off`, `/mind <bot>`, `/mind <bot> awaken|sleep`.
- **Config:** `minds`, `mindMaxBots`, `mindThinkers`, `mindThinkSeconds`, `localModelBundled`, `localModelThreads`.

## 2.4.1 — fixes from play-testing

- **Story pop-ups and story commands are gone in every world, including Kingdoms worlds.**
  - Chapter titles, the "as Wemmbu" pop-ups and story missions are off.
  - The Kingdoms faction-mission chain is switched off once (`feature.faction_missions=false`).
  - The story commands are removed: `/story`, `/flstory`, `/storymenu`, `/campaign`, `/quest` and more. The list is `removedCommands` in the config.
- **Wemmbu's Orbital Strike Cannon works again.** The fork never registered the cannon right-click handler, so the wither, wolf, arrow and Null army cannons work again too.
- **Your character has no bot twin.** If you play SpokeIsHere, Parrot or anyone else, the bot of that person is removed while you play them.
- **Bots treat their king as king.**
  - Talk to them by voice or chat: "follow me", "everyone follow me" (the whole army in earshot obeys), "go mine", "build a base", "guard this", "go home", "go to Cindercrest", "attack X", "bow", "salute".
  - Strangers and enemies can refuse orders.
  - When the king mines, his people help. When he fights someone, his people fight with him.
- **Bots have life plans.** Over minutes they:
  - go mining;
  - build a small wooden starter house, one block at a time (8 at most server-wide);
  - travel to cities;
  - join a kingdom;
  - follow and serve their king;
  - finish trips off-screen when nobody is watching.
- **The Kingdoms royal army follows you again.** Bot minds no longer touch bots that another system controls: the army, guards, skirmishes, road groups, base crews, assassins and quest NPCs.
- **Assassins come for a reason.** They name who paid (a rival king, or someone who hates you) before attacking.
- **Bots killed by players drop everything they carried**, the mace included.
- **Voice replies are faster.**
  - Bots answer straight away instead of waiting up to 20 s for the director.
  - With Groq set up, speech-to-text uses Groq Whisper.
- **Rulers have real personalities in conversation:** Parrot, Clown, Saparata, Spoke, Lettuce, Sarge, Yungyx and Jaden.
- **One-time world preparation (`Pregen`).**
  - A Kingdoms world generates every chunk of every build, plus the land around spawn, before anyone can join.
  - Players who try to join see the progress. It resumes after a restart.
- **No instant rows of identical pre-built cannons, no fireworks in battles, no portal summons in wars.** The AI director can't place war machines either.

## 2.5.0: the real builds, NULL captures, armies that march

### The real Unstable SMP builds, merged into the world

- `UnstableSMP-builds.zip` (about 91 MB) holds 30 builds cut out of the "Unstable Recreation" map (credits: Vox, Pink, Airtxet).
  - Put it in the server's `config/unstablesmp/` folder.
- Every build was found through the map's own teleport room: the signs and command blocks under spawn give each build's name and exact coordinates.
- The builds included:

  | Group | Builds |
  |---|---|
  | Civilisations and bases | Zam Empire, Wemmbu Civ, Wemmbu & Egg Base, Pirate Civ, Spoke's Castle, Spoke's Base, Jaden's Castle, Mane's Tree, Bandit Cave, Mist Cave, Mist Civ, Parrot & Wifies Base and Cabin, Parrot Trap, Tavern, Wheat Civ, Warden Civ, Flame's Base |
  | Weapons and portals | Farlands Orbital, Law Orbital, Farlands Portal |
  | Towers, shops and prisons | Linn Tower, CoinMonkes Nautilus Shop, the LAW Prison and its Nether control tower |
  | ClownPierce | ClownPierce's Bedrock Civ |
  | Nether | ClownPierce's Nether kingdom (castle and town), Clown Vault, the Null Prison |
  | End | The End island |

- Builds go in at their coordinates from the real map, the same coordinate system the Kingdoms sites use, with these exceptions:
  - ClownPierce's Nether kingdom goes to Nether 32,624, where the Kingdoms ClownPierce code looks for his castle. Before this, the Nether was empty there.
  - The Null Prison goes to Nether -1500,-1500, because its real position is outside the Nether world border.
  - Chunks inside a Kingdoms site are skipped.
- **No cut-outs.** Around every build, and around every Kingdoms site, the ground is blended into the generated land:
  - The ramp is 24 blocks or more, longer where the height difference is big.
  - Its width wanders with noise, so the edge never follows the chunk grid.
  - The surface keeps the right blocks: grass, sand, snow, stone.
  - Trees cut by the ramp are removed so nothing floats.
  - The Kingdoms sites used to be pasted as hard rectangles, which caused the square cut-outs.
- It runs once, after the world pre-generation, while players are kept out. The kick message shows the progress.
  - Progress is saved in `world/unstablesmp-realbuilds.txt`, so a restart continues where it stopped.
- **On an existing world**, it runs at the next start and pastes over whatever is at those coordinates.
  - To leave some builds out, list them in `realBuildsSkip`.
- Tested on a real 1.21.11 server: the pasted blocks are 99.93% to 99.99% identical to the source map. The rest is gravel falling and water flowing.
- Config:

  | Setting | Default |
  |---|---|
  | `realBuilds` | true |
  | `realBuildsFile` | — |
  | `realBuildsSkip` | — |
  | `realBuildsBlendKingdoms` | true |
  | `realBuildsBlend` | 24 |
  | `realBuildsMsPerTick` | 35 |

### NULL captures

1. A Nether portal tears open next to you. NULL soldiers step out, close in and beat you down.
2. When they've got you, you're dragged through the portal into the Null Prison and the portal closes.
3. Spoke is waiting in the central tower and **speaks first**: why you're there and what he wants.
4. You answer in chat or **by voice**. Spoke hears you through speech-to-text and answers out loud in his own voice.
   - He knows the whole situation: who you are, why NULL took you, and how many times you've refused.
5. How it ends:
   - Agree to his deal and you're released where you were taken.
   - Refuse three times, or say nothing, and you're thrown in a cell with your pearls taken, like on the show. Breaking out is up to you.

- NULL always has a real reason, in this order:
  - You rule a kingdom.
  - You've been killing NULL soldiers.
  - You carry a mace, netherite or totems that Spoke wants on his side.
  - His scouts have been watching you.
- If you beat every soldier, or get 64 blocks away from the portal, the capture fails.
- If you play Spoke yourself, or you're on NULL's side, they don't come for you.
- Commands: `/null capture <player>`, `/null release <player>`, `/null status`.
- Config:

  | Setting | Default |
  |---|---|
  | `nullCaptures` | true |
  | `nullCapturesPerHour` | 0.5 |
  | `nullCaptureCooldownMinutes` | 90 |
  | `nullCaptureTalkSeconds` | 150 |
  | `nullCaptureTakesPearls` | true |

### Armies march in from their castles

- War armies no longer appear on the battlefield.
  - Each side sets out about 140 blocks away, towards its own castle, out of sight.
  - It marches in as a column three wide.
  - The general or king walks at the back.
- The battle waits until both lines have formed, up to 2 minutes.
- The pre-built cannon rows, fireworks and summon-portals stay off.
- Config: `warMarch` (default true), `warMarchDistance` (default 140).

### Map tools

`tools/mapscan` holds the scripts used on the recreation map:
- scanning every region for builds;
- reading the teleport room;
- extracting, splitting, rendering and comparing the builds.

## 2.5.1 – light, fast real-builds pass (OOM fix)

- **No more out-of-memory crash (exit 137)** on any build. Before, a whole build pack was loaded into memory at once. Now each build streams in chunk by chunk, 8x8 chunks at a time, and only that area is force-loaded.
- **Writes go straight into chunk sections.** Empty sections and blocks that are already correct are skipped. The next area is pre-generated while the current one is being pasted.
- **Memory guard:** if heap use goes over 70%, it waits for GC before opening the next part.
- **Blending** reads only the chunk positions it needs, not the whole build.
- **No bots while the world is being built.** Bot spawns are blocked, and the AlwaysOn bot is removed until the builds finish.
- **Test result:** 3 builds in about 86 s on a fresh world with a 2 GB heap, with 99.99% of blocks identical to the original map.
- **BaoHost:** set the memory flag to about `-Xmx4G` on a 6 GB plan; the JVM needs room above the heap. If the server crashes, progress resumes from where it stopped.

## 2.5.2 – the build stage always runs

- **Fixed:** when 2.5.0 ran out of memory, the error was caught and the build it was working on was saved as "done". After the crash/restart loop, every build was saved as "done", so the build stage was skipped without a word.
- **The old progress file is ignored.** Progress now goes in `world/unstablesmp-realbuilds-v2.txt`, so every build is pasted again. Pasting skips blocks that are already right.
- **A build that fails is never marked done.** It is retried up to 3 times, and again on the next restart.
- **The console always says what it's doing:** zip found with N builds, zip NOT FOUND at the absolute path, empty zip, builds already in this world, or realBuilds off.
- **New command (op only):**
  - `/realbuilds status` shows progress and whether the zip was found.
  - `/realbuilds redo` pastes every build again.

## 2.6.0 – bots that understand, hunts that make sense, real wars

**Why bots sounded robotic.** Groq retired `llama-3.3-70b-versatile`, the model the mod asked for, so every AI reply failed. Bots then fell back to small canned lists ("fair enough", "true that"), and they also made an unprompted remark every 8 seconds.
- **Model router (`Local`).** It reads the models the server actually offers and picks the best one (qwen3.8-27b, then gpt-oss-120b, then gpt-oss-20b). A configured or default model that no longer exists is replaced automatically, with a warning in the log. When a model hits its rate limit, the next one takes over.
- **New `Chat`.** One AI call reads what the player said (slang, typos, voice-recognition mistakes), decides whether the bot does something, and writes the reply. Bots can now follow requests in any wording, like "go chop some trees by the river" or "follow me to the portal". Enemies refuse, and kings are always obeyed.
- **No repeats.** Every line any bot says is remembered. A bot never repeats itself or echoes another bot, and filler is rejected and rewritten. Unprompted lines drop to at most one a minute per bot and one every 12 seconds around you.

**Hunts (`Hunts`).** A hunter no longer pops up next to you.
- The hunter sets out 70–130 blocks away, out of sight, with their own people. A king brings 6 guards and only hunts a rival ruler; anyone else brings 2 hired blades.
- Scouts warn you with the distance, the direction and the reason: a bounty, a grudge, or a war between kingdoms. The "found you" title only shows when they actually reach you.
- Nobody hunts their own side.

**Sides.** Duels and hunts only happen between rivals, so Theobald no longer fights Parrot. Theobald comes with ReinaDrop.

**Wars.** FFA bots were capped at 10, but a war needs 12 and the epic 1000-vs-1000 war needs 20, so they could never start. The cap is now `ffaMaxBots` (default 40).

**Builds.** `/builds` lists every real build with its coordinates. They sit at their real Unstable SMP coordinates, mostly far from spawn. Ops get a [tp] button.

## 2.6.1 – nothing vanishes in front of you

- **Bots never despawn in front of a real player.** `Bots.despawn` now checks first: if anyone is within 80 blocks, the bot gets off its mount and walks away, and only disappears once nobody is near. After 4 minutes it is removed anyway, in case it gets stuck. Duplicates, the keep-alive bot and failed setups still go at once (`despawnNow`).
- **Mounts stay.** When an envoy or rider scene ends, its horse or happy ghast stays in the world as an ordinary animal. Before, it was killed under the rider.
- **Riders aren't kicked for "flying".** Vanilla kicks a player, bots included, whose mount floats too long, so riders vanished the moment they went up. The mod now turns on allow-flight at start (`allowFlightForBots`, default on).
- **Scenes don't time out while you're in them.** An event's time limit only applies when no real player is within 60 blocks, with a hard limit of 3× the normal time.

## 2.7.0 – talk to anyone, researched characters, envoys that go home

- **Shift + right-click any bot to talk (`Convo`).** This works on a king, a soldier or a bandit. While you're talking, anything you type in chat goes only to that bot. He stops, faces you (a bandit lowers his sword) and answers in full sentences as his character. He asks things back, can act on what you ask, and refuses if he wouldn't do it. The conversation ends when you shift + right-click again, say bye, walk more than 16 blocks away, or stay silent for 5 minutes. It needs the AI model (Groq).
- **Researched characters (`characters.json`, `Personas`).** Each Unstable SMP character has a profile: who they are, personality, history, relationships, and how they talk. The profiles come from the Unstable Universe fan wiki and TV Tropes summaries, which are community-written. Soldiers get their faction's profile, and bandits have their own. Every prompt includes the profile. The file is copied to `config/unstablesmp/characters.json`, where you can edit it.
- **Envoys go home.** After the audience, an envoy rides or flies back to their kingdom's real site, so you can ride along. They leave the story only where no player is within 96 blocks. Before, they were deleted mid-air 46 blocks out.
- **Arachn1d** has no side any more: he was dethroned from the Kingdom of the Caves.

## 2.7.1 – joining during the build

- Ops can always join while the world is being generated or the builds are being pasted. They're told the progress, and that bots and events start once it's done.
- `joinDuringBuild: true` in `config/unstablesmp.json` lets everyone in.

## 2.7.2 – no more watchdog crash while preparing the world

- **Crash:** "A single server tick took 60.00 seconds" in `Pregen.tick`. In 1.21.11, `forceload add` loads and generates each chunk synchronously on the main thread, and on a slow host one 8x8 batch of new land took over a minute.
- **Fix:** Pregen and RealBuilds now use chunk tickets (`Tickets`). They only request the chunks, the generator threads make them in the background while the server keeps ticking, and the code waits for them to be loaded. Tested on a fresh world: 3 builds in 65 s, and no single tick came close to the limit.
- **No more `save-all` after every build** (it paused the server). Chunks are saved when they unload; one save still runs at the end.
- **`/realbuilds skip`** (op or console) stops the land pre-generation and any remaining builds right away and opens the server. `/realbuilds redo` can paste the builds later.
