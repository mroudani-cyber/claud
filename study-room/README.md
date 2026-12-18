# The Study

A single-player game: a Victorian study, built from real scanned assets and lit physically. You walk around it in first person (or third), as a motion-captured woman with simulated strand hair, flesh and skirt. Everything light enough to move is a physics object: you can knock over the books, the candelabra and the tea set, shove the chairs and the coffee table, and brush the plants aside. Walk into furniture and your body reacts to the knock; elbows and knees are pushed off edges instead of passing through.

## Download (Windows)

GitHub Actions builds the game on every push (`.github/workflows/the-study-windows.yml`).
1. Open the latest **The Study - Windows build** run under the repository's Actions tab.
2. Download the `TheStudy-win64` artifact.
3. Unzip it and run `TheStudy.exe`.

It needs a GPU with WebGPU support (Direct3D 12). Any recent NVIDIA, AMD or Intel GPU with a current driver works. On laptops, the game asks for the high-performance GPU.

## Controls

| Key | Action |
| --- | --- |
| WASD + mouse | Walk and look (Shift runs, Ctrl creeps) |
| E | Sit in the nearest chair / stand up |
| V | First-person / third-person camera (mouse wheel zooms in third person) |
| G, 1–9 | Motion-captured moves (wave, dance, stretch, jump…) |
| P | Photo mode (path traced) |
| Esc | Menu and settings |

## Graphics settings

Settings has four tabs:
- **Display**: window mode, resolution, VSync, frame cap, FOV.
- **Graphics**:
  - renderer (raster, hybrid or path traced);
  - render scale with AMD FSR 1 upscaling;
  - TRAA, SMAA or FXAA anti-aliasing;
  - shadows;
  - SSR, SSGI, GTAO, sun shafts and bloom;
  - hair strand count.
- **Path tracing**: bounces, samples, the Intel OIDN AI denoiser, volumetric dust.
- **Controls**.

NVIDIA DLSS needs a native DirectX or Vulkan build, so a WebGPU game can't use it. FSR 1 runs on NVIDIA cards instead.

## Build from source

```bash
cd study-room/game && npm ci --legacy-peer-deps
```

```bash
npm start              # desktop app (Electron)
```

```bash
npm run package:win    # Windows build in dist/
```

```bash
npm run serve          # or play in a WebGPU browser at http://127.0.0.1:7777/
```

`study-room/tools` holds the Blender pipeline that builds the room and the character. The game ships its output in `game/public/assets`.

## Credits

- Furniture, textures and HDRI: [Poly Haven](https://polyhaven.com) (CC0).
- Character body: [MakeHuman / MPFB2](https://static.makehumancommunity.org/mpfb.html) system assets (CC0).
- Motion capture: [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu), from the "CMU Ecstasy Motion BVH Poser Friendly" release (free for commercial use).
- Rendering: three.js WebGPU, three-gpu-pathtracer, Intel Open Image Denoise (oidn-webgpu). Physics: Rapier.
