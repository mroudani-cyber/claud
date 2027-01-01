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
| `web/js/track.js` | Camera frames to smoothed face and body movement (MediaPipe, on the device) |
| `web/js/rbx/` | Reads Roblox models, meshes, clothes and face rigs, and builds the character |
| `web/js/stage.js` | The live 3D view, framing and backgrounds |
| `web/js/app.js`, `ui.js`, `store.js` | Screens, navigation, saved state |
| `web/js/cosmetics.js` | Profile frames, effects, themes, app icons |
| `android/` | The Android app: serves `web/`, camera permission, saving and sharing, launcher icons |
| `tools/serve.mjs` | Development server. Its `/rbx` relay has to match `relay()` in `MainActivity.java` |

## What is not there yet

- **Roblox sign-in.** Characters come from a public username, which does not prove the account is yours. Roblox serves many community-made items only to signed-in users. Those are left out or replaced by a close match, and the app lists which. Fixing this needs a registered Roblox OAuth app and Roblox's permission.
- **A server.** Posts, hubs, messages and comments stay on one phone. Other people's content, calls and reporting need accounts and a backend.
- **Payments.** Prices are shown, but unlocking is free until Google Play Billing is connected.
