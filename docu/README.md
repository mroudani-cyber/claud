# Documentary channel engine

Full motion-graphics documentaries (16:9, 1920×1080), built as code and rendered frame-accurately.

## Episode pipeline
1. **Script** (`script.json`): one line per narration segment, fact-checked. Pilot: WWII Part 1, *The Invasion of Poland*.
2. **Voice**: Kokoro TTS (`gen.py`, voice `bm_george`, speed 0.93). Model files from github.com/thewh1teagle/kokoro-onnx releases (`kokoro-v1.0.onnx`, `voices-v1.0.bin`).
3. **Word timings**: Groq whisper-large-v3 word timestamps → `timing.json` (segment start times + word times). Every visual beat is keyed to a word.
4. **Scenes** (`ww2.html` + `ww2.css`): one page with a pure `seek(t)`:
   - Map engine: d3-geo Mercator drawn to a 2600×1700 canvas each frame; camera = (lon, lat, zoom, tilt, roll) keyframes; CSS 3D tilt + depth-of-field copy (blurred canvas masked to the far edge) + two parallax cloud layers.
   - Historical borders: aourednik/historical-basemaps `world_1938.geojson` (political fills/borders), coastline from world-atlas `land-50m` (no modern borders drawn), accurate shapes for Austria/Czechia/Slovakia from world-atlas 50m.
   - Elements: tapered invasion arrows that grow along smoothed paths, NATO-style unit counters (armour/infantry), Stuka flights with strike blasts, pins, Cinzel labels, radial-reveal territory fills, dashed demarcation lines, half-plane partition fills.
   - Paper-desk document scenes on a dark war-room table (treaties that tear, newspapers that spin in, stamps that drop with camera jolts, signatures that write on).
   - Title/chapter cards, date HUD, film grain, vignette, grade.
5. **Render**: `rend.js page out f0 f1` (2 sub-frames, 180° shutter), run 3 workers in parallel, then `ffmpeg -framerate 60 -i %06d.jpg -vf "tmix=frames=2,framestep=2" -r 30`.
6. **Sound** (`audio.py`): procedural score (string drones per section, tension pulse, timpani on cards), synced SFX (typewriter, ship guns, whooshes, stamps, tear, pen, Stuka sirens + blasts), voice on top, music ducked, loudnorm −14 LUFS.

Rights: maps/data are open (historical-basemaps, Natural Earth via world-atlas); voice is generated; score and SFX are synthesized. No third-party footage.
