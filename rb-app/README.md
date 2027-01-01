# RB App

Your camera tracks your face and body and moves your own Roblox character, live. Record it, post it, and dress up your profile. Unofficial: not made, endorsed or sponsored by Roblox.

The app ships with no content. Everything in it is made by the person using it.

## Run it

    node tools/serve.mjs 4800        # then open http://localhost:4800

Android (needs JDK 17+, the Android SDK and Gradle 8.9+):

    cd android && gradle assembleRelease   # app/build/outputs/apk/release/app-release.apk

The release build is signed with the local debug key so it can be sideloaded. Use your own key for Google Play.

## Where things are

| Path | What it does |
| --- | --- |
| `web/js/track-core.js`, `track-worker.js` | Runs the face, body and outline models (MediaPipe) on the device, in a worker. The face leads; slow phones look at the body less often; a graphics chip that returns nothing is swapped for the processor |
| `web/js/track.js` | Turns model output into character movement: joint limits, collisions, flips, lost-view recovery |
| `web/js/ar.js` | Removes you from the picture and fills in the room behind you |
| `web/js/stage.js` | The live 3D view, framing and backgrounds |
| `web/js/rbx/` | Reads Roblox models, meshes, clothes and face rigs, and builds the character |
| `web/js/fx.js` | Springs, the press response of every button, glass that takes its tint from what is behind it |
| `web/js/app.js` | Home, camera, shop, plans, settings, welcome, dock |
| `web/js/profile.js`, `hubs.js`, `looks.js` | Profiles and their editor; hubs and rooms; themes, density, typing style |
| `web/js/pick.js`, `emoji.js`, `voice.js` | Colour, emoji and picture pickers; voice filters |
| `web/js/art.js`, `web/emoji/` | 3D and animated emoji, frames and banners made from them. Built by `tools/gen-emoji.py`; licences in `web/emoji/LICENSES.txt` |
| `web/js/cosmetics.js` | Frames, effects, name colours, name styles, themes, app icons |
| `web/js/ui.js`, `store.js` | Navigation, sheets, shared parts, saved state |
| `android/` | The Android app: serves `web/`, camera permission, saving and sharing, launcher icons |
| `tools/serve.mjs` | Development server. Its `/rbx` relay has to match `relay()` in `MainActivity.java` |

## What is not there yet

- **Roblox sign-in.** Characters come from a public username, which does not prove the account is yours. Roblox serves many community-made items only to signed-in users. Those are left out or replaced by a close match, and the app lists which. Fixing this needs a registered Roblox OAuth app and Roblox's permission.
- **A server.** Posts, hubs, messages and comments stay on one phone. Other people's content, calls and reporting need accounts and a backend.
- **Payments.** Prices are shown, but unlocking is free until Google Play Billing is connected.
