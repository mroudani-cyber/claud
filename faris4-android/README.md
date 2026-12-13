# Faris 4 — Android app

Native Android shell (WebView) around `../faris4-app`, fully offline:
the web app, its fonts and icon are packed into the APK and served from a
private `https://app.faris4.local` origin, so WebCrypto and storage work.

- `Faris4.apk` — signed build, Android 7.0+ (minSdk 24, targetSdk 34)
- `build.sh` — rebuilds it without Gradle (aapt2, javac, d8, apksigner)

```bash
ANDROID_SDK=~/Android/Sdk KEYSTORE=~/faris4-release.jks KS_PASS=... ./build.sh
```

Updates must be signed with the same keystore, or Android refuses to
install them over the existing app (uninstalling erases the app's data).
