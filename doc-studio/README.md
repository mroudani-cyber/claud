# doc-studio

Documentary motion graphics rendered from code: a virtual camera with a real lens (depth of field, rack focus, 180-degree motion blur), film finish, designed transitions and synthesised sound. No After Effects, plugins or stock.

```
npm install
node render.js reel --stills 4,12,30   # check frames, 960x540
node render.js reel --preview          # rough MP4
node render.js reel                    # 1080p30 MP4 in out/reel/
```

A stopped render resumes where it left off; delete `out/<film>/frames` or pass `--force` after changing a film.

| file | what it does |
|---|---|
| `engine/engine.js` | renderer, lens and motion blur, transitions, film looks |
| `engine/rig.js` | camera moves and easing |
| `engine/props.js` | paper, wood, cards, cutouts, type, routes, dust, source tags |
| `engine/sound.js` | sound effects, beds, reverb, mix |
| `films/reel/` | the demo reel: `timeline.js` is the edit, `film.js` the scenes |

The editing rules live in `.claude/skills/documentary-editor/SKILL.md`.

Reel sources: Minecraft 350 million copies (Guinness World Records, citing Mojang, 2025); D-Day 156,000 troops including airborne (Council on Foreign Relations: 156,115); population milestones (United Nations). Coastlines: Natural Earth. The creator, post and newspaper are fictional.

## Web studio

`node web/build.mjs` collects a browser version into `out/web`: play, scrub, edit the on-screen words, add a voice-over, export MP4 or audio. It renders on the viewer's graphics card, so it is far faster than the command line on a machine without one. Host the folder with any static server.
