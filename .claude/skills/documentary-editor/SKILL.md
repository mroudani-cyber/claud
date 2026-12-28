---
name: documentary-editor
description: Edit documentary-style videos and motion graphics (YouTube exposés, gaming, Minecraft, news, society, world wars, history, data stories) with a virtual camera, rack focus, lens blur, motion blur, designed transitions and sound, rendered to MP4 with doc-studio. Use whenever the user asks for a documentary, video essay, intro, map animation, evidence board, or "edit this like..." video.
---

# Documentary editor

Engine: `doc-studio/` (Three.js in headless Chromium + ffmpeg). Reference film: `doc-studio/films/reel/`.
Read `films/reel/film.js` before building: it holds one working example of every genre below.

## Workflow
1. **Story first.** One sentence: who, what changed, why it matters. Ask only for what is missing: topic, length, 16:9 or 9:16, voice-over or not, and any footage they own.
2. **Fact sheet.** Every date, number and quote gets a source, checked by search, before it goes on screen. Two sources disagree: say what the number covers or drop it.
3. **Beat sheet** in `films/<name>/timeline.js`: scene starts, cuts and every sound cue as data.
4. **Build** `films/<name>/film.js`, scene by scene. Check with `node render.js <name> --stills 1,4.5,9`.
5. **Look at the stills.** Fix framing, overlaps, readability. Check the middle of every transition and the first and last frame of each scene.
6. **Render** `node render.js <name>` in the background, then check frames from the finished MP4 and its loudness. Send the MP4.

**Fast path:** the web studio (`node web/build.mjs`, publish `out/web`) renders on the user's own graphics card. In the cloud, send a `--preview` (720p, ~8 min per 50 s) before a full 1080p render. Audio is always mixed separately in seconds and merged at the end.

First run: `cd doc-studio && npm install`.

## Structure
- 0-5 s: a question or a contradiction, never a logo. Show the one detail that does not fit.
- Every 20-40 s: a new question before the last is fully answered.
- Something changes every 2-4 s: a move, a cut, a highlight, a number. Then hold still on the most important line; the contrast is what makes it land.
- End by reframing the opening image.

## Camera
- One camera per scene, driven by `rig()`. Moves add together like parented nulls, so **start the next move 0.1-0.5 s before the last one ends**. That overlap is what makes it feel like one continuous shot.
- Easing: `ease.cam` = After Effects keyframe velocity 0, influence 65% on both keys. Use 70-80 for reveals. Never linear, except inside whip pans and ink.
- `settle` keeps the camera gliding after it arrives. No dead stops.
- Moves take 1.8-3 s. Text and cards arrive in 0.4-0.6 s with `ease.out`.
- Spread layers in Z. Same plane = no parallax = looks like a slideshow. Aim for: foreground blur, subject, background, dust.
- Lens: 24-30 mm for sets, 32-45 for reading, 50+ for detail. Width of view at distance d is `36/mm * d`. Compute it, do not guess.

## Focus, blur, finish
- `blur` is lens radius: 0.05-0.12 on tabletop scale, 0.2-0.4 for big sets, 0 on a screen that must be crisp.
- Always set `focus` to the real distance to the subject, and move it with the camera. Rack focus = change `focus` alone over 0.5-1 s, always *to* the thing the narration is naming.
- Motion blur is a 180-degree shutter and automatic; the sample count rises with speed.
- `look`: `crime`, `archive`, `game`, `clean`. Each sets halation, mist, fringing, grain, vignette, tint. Keep fringing low; if text shows double edges it is too high.

## Transitions (motivated, never random)
| kind | use | dur |
|---|---|---|
| `push` | fly through a detail into its meaning | 0.7 |
| `wipe` | an object crosses the lens, same place or same thread | 0.9 |
| `ink` | jump in time, war, history | 1.5-1.8 |
| `whip` | energy, "meanwhile" | 0.35-0.45 |
| still-to-screen | scene becomes a monitor, photo or page (`studio.still`) | - |
| hard cut | the default. Use it most | 0 |

## Genre recipes
- **Exposé / internet:** cutout subject popping out of a photo, dark-red wall, posts as cards, highlighter over the exact words, red circle on the timestamp, string between pins, glowing verdict line. Source tag bottom left on every clip.
- **Gaming / Minecraft:** build the world as geometry (`game()`), golden hour, low truck through flowers, crane up to a number standing in the landscape. Use the user's own footage or original textures, not ripped assets.
- **War / history:** real coastlines (`world-atlas`) on a paper map lying on a table, low tilted camera, routes that draw themselves, flags on pins, drums, smoke. Modern borders are wrong for old wars: draw coastlines only, or source the period borders. Dignified, no gore.
- **News / society:** travel along the chart with the camera tied to the line's tip, milestones as standing numbers, pull back for the whole shape. Honest axes.
- **Business / person:** desk of objects, documents, photo cards, money as one big counter.

## Sound (`engine/sound.js`)
Drone or pad under everything. Whoosh starts ~0.3 s before the move peaks. Hit exactly on the landing frame; it ducks the bed. Riser ends on the cut. Start the next scene's bed ~0.3 s early (J-cut). Small foley (paper, marker, shutter, ticks) on every graphic. Silence before the biggest line. Aim for about -14 LUFS for YouTube, under narration keep the bed near -30.

## Made by a person, not a machine (the owner's fixed rules)
Before every video: study at least ten professional documentary videos (YouTube, TikTok). Take what is reachable without going around a bot check, measure it with `doc-studio/study/measure.py`, add a line per video to `doc-studio/study/log.md`, and say honestly how many were really seen.

Viewers call it AI because of small mistakes. Every one of these is checked before anything is sent:
- **Picture**: does it look like something somebody recorded? A hand on a mouse overshoots, corrects and rests; a camera floating smoothly through everything does not. One idea per shot. Nothing glows, wobbles or shines without a reason.
- **Alignment**: labels share one edge, belong to the thing beside them, and move with it (draw them on the same plane). Nothing cut off, covered or overlapping. No edge of the built world in view.
- **Cuts**: on the word or the note, to the frame. A transition carries something over: a turn, a shape, a direction.
- **Voice**: whole paragraphs in one take, melody of 3 semitones or more, words not all equally loud, uneven pauses, no pause that is only empty. Never two takes with a different room side by side.
- **Sound edits**: no clicks, no breath cut in half, no stray noise, room stays the same through a pause.
- **Music**: chosen for the story, its rise or note lands on the title; stays under the voice.
- **Pronunciation**: every name checked by ear and transcript. "Wifies" is said WHY-fize (it ends in "eyes"), never "Wi-Fi". Numbers and years are written out as they are spoken.
- **Words on screen**: few, short facts, right spelling, one colour. Titles say what the film is.
- **Introduction**: the first second already shows the story; voice, picture and music meet on the title.

## Lines not to cross
- Accusations about real people: documented, sourced, on screen, and phrased as what the source says. "Alleged" where it is alleged. Never invent posts, quotes, screenshots or statistics; label reconstructions and fictional examples in frame. No private individuals, addresses or pile-ons.
- Learn from other channels' technique; do not copy their script, structure or footage. Credit sources in the description.
- Use only footage, music and images the user owns, licensed or public domain. Say which.
