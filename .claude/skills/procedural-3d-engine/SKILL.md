---
name: procedural-3d-engine
description: Builds complete, interactive 3D scenes with custom procedural meshes, canvas-generated PBR textures, studio lighting, post-processing, and real-time 3D rigid-body physics using Three.js and Cannon-ES—without external 3D modeling apps or asset files.
---

# Procedural 3D Engine (Meshes, PBR Textures & Physics)

## Core Rules
- **Zero External Assets:** Never reference external `.glb`, `.gltf`, `.obj`, `.hdr`, or `.png`/`.jpg` files. Generate all geometry, textures, and environments mathematically in code.
- **Single-File Output:** Default to a self-contained `index.html` using ES Module import maps so the user can open or serve it immediately with zero build step, unless a project is already present. When the page must work offline (APK, PWA), vendor the modules next to the page and map them locally.
- **Physics-Visual Sync:** Every dynamic physical body must map 1:1 to a Three.js mesh, updating `position` and `quaternion` every frame inside a fixed-timestep simulation loop.

## Stack & Import Map
Pin exact versions (bare `https://esm.sh` without a package path loads nothing):
```html
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.min.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/",
    "cannon-es": "https://cdn.jsdelivr.net/npm/cannon-es@0.20.0/dist/cannon-es.js"
  }
}
</script>
```
Offline variant: `"three": "./vendor/three.module.min.js"`, `"three/addons/": "./vendor/addons/"`.

## 1. Procedural Mesh Generation
- **Lathed Objects:** `THREE.LatheGeometry(points, segments)` for vases, pillars, chess pieces, housings.
- **Extruded Shapes:** `THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: true, bevelThickness, bevelSize })`.
- **Organic / Terrain Meshes:** Displace `PlaneGeometry` / `IcosahedronGeometry` vertices with multi-octave noise, then `geometry.computeVertexNormals()`.
- **Compound Assemblies:** Group sub-meshes into a `THREE.Group()` for multi-part objects.

## 2. Procedural PBR Textures (HTML5 Canvas)
- **Albedo (`map`):** noise, streaks or patterns on a 512–1024 px canvas; `texture.colorSpace = THREE.SRGBColorSpace`.
- **Roughness (`roughnessMap`):** grayscale canvas, dark = glossy, light = matte.
- **Bump (`bumpMap`):** high-contrast grayscale noise, `bumpScale` ≈ 0.02.
- **Tiling:** `wrapS = wrapT = THREE.RepeatWrapping`, `repeat.set(x, y)`.

## 3. Studio Lighting & Environment
- `PMREMGenerator` + `RoomEnvironment` → `scene.environment`.
- Key `DirectionalLight` (`castShadow`, `shadow.mapSize` 2048 desktop / 1024 mobile, `shadow.bias = -0.0005`), rim light, `HemisphereLight` fill.
- `shadowMap.type = THREE.PCFSoftShadowMap`, `toneMapping = THREE.ACESFilmicToneMapping`, exposure ≈ 1.1.

## 4. Real-Time 3D Physics (`cannon-es`) — when the scene has dynamic bodies
- `new CANNON.World({ gravity: new CANNON.Vec3(0, -9.82, 0) })`, `SAPBroadphase`, `allowSleep = true`.
- `CANNON.ContactMaterial` pairs with explicit friction/restitution; colliders matching the meshes.
- Raycast to pick or spawn; `world.step(1 / 60, deltaTime, 3)` before rendering.

## 5. Mandatory Controls & Polish
- `OrbitControls` with `enableDamping = true`.
- Minimal HUD with the controls.
- Resize handler updating `camera.aspect` and `renderer.setSize`.
- Mobile: cap `setPixelRatio(Math.min(devicePixelRatio, 1.75))`, stop the loop when the view is closed.
