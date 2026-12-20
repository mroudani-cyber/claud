# Path-traced build (ThreeRT hybrid ray tracing)

The normal game (`npm run package:win`) runs in Electron, which is Chromium. Chromium's
WebGPU cannot reach ray-tracing hardware, so there the best preset is **Ultra**:
ray-marched global illumination (SSGI), screen-space reflections, TRAA and 4K cascaded
shadows.

Real ray tracing comes from [ThreeRT](https://github.com/meshy-dev/ThreeRT)'s hybrid host.
It is a native wgpu runtime: three.js r187 still draws the frame, and a compute pass with
hardware ray queries replaces shadows, AO, bounce light and reflections. The game needs
no code changes for it. `src/graphics.js` detects the host, the **Path traced** preset
unlocks, and it becomes the default. In that preset the screen-space AO and reflection
passes are switched off, because the host traces them.

## Build it (Windows, on your own PC)

You need:

- an RTX, RDNA2+ or Arc GPU with a current driver;
- Node 24;
- Rust (rustup);
- Visual Studio Build Tools with "Desktop development with C++".

```bat
git clone https://github.com/meshy-dev/ThreeRT
cd ThreeRT
npm ci
node cli/threert.ts build desktop --renderer hybrid --project ..\claud\gun-knight-locomotion-test\game --entry src/main.js --assets public --quality balanced --bundler esbuild
```

The output goes to `game\.threert\desktop`. Run `threert-hybrid.exe` there. Its startup line
should read `hardware ray queries: true`. In the app:

- **F6** compares raster with traced lighting;
- **F8** cycles reflection paths;
- **F10** opens the game's own graphics menu.

## Limits (from ThreeRT's own documentation)

ThreeRT's desktop adapter does not do audio, persistent saves or gamepads. The game
handles that:

- foley is silent;
- graphics choices last for the session only;
- keyboard and mouse work.

Rapier physics is WebAssembly. ThreeRT does not list WebAssembly as supported, so if its
JS engine refuses it, the build will not start. That could not be tested here: building
needs Windows, MSVC and RT hardware. If it fails, send me the console output from
`threert-hybrid.exe`.
