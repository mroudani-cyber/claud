#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export DEVELOPER_DIR=${DEVELOPER_DIR:-$(ls -d /Applications/Xcode*.app | sort -V | tail -1)/Contents/Developer}
SDK=$(xcrun --sdk iphoneos --show-sdk-path)
echo "Xcode: $DEVELOPER_DIR"; echo "SDK: $SDK"
CC=(xcrun --sdk iphoneos clang -target arm64e-apple-ios27.0 -isysroot "$SDK" -O2 -Wall -fobjc-arc -Lsrc)
mkdir -p out
"${CC[@]}" -Wextra -Wno-unused-parameter -dynamiclib -install_name /usr/local/lib/liboneios-passcode.dylib \
  src/ikernel-passcode/passcode.m src/ikernel-passcode/store.m -framework Foundation -o out/liboneios-passcode.dylib
"${CC[@]}" -Wno-deprecated-declarations -dynamiclib -install_name /usr/local/lib/liboneios-faceid.dylib \
  src/ikernel-faceid/faceid.m -lMobileGestalt -framework Foundation -framework UIKit -framework QuartzCore \
  -framework CoreGraphics -o out/liboneios-faceid.dylib
"${CC[@]}" -Wno-deprecated-declarations src/ikernel-faceid/faceunlockd.m -framework Foundation \
  -o out/oneios-faceunlockd
# The sound driver (GPL-3.0-or-later): iDroid's, with the earpiece and the four microphone channels added.
D=out/iDroidAudio.driver; mkdir -p $D; cp src/audio/Info.plist $D/
H=$(mktemp -d); mkdir -p $H/CoreAudio
for h in AudioServerPlugIn.h AudioHardwareBase.h; do  # public, but only in the macOS SDK
  ln -s "$(xcrun --sdk macosx --show-sdk-path)/System/Library/Frameworks/CoreAudio.framework/Headers/$h" $H/CoreAudio/$h
done
xcrun --sdk iphoneos clang -target arm64e-apple-ios27.0 -isysroot "$SDK" -idirafter $H -O1 -Wall -Wno-unused-parameter \
  -Wno-unused-result -bundle -framework CoreFoundation -framework CoreAudio -lobjc src/audio/idroid_audio.c \
  -o $D/iDroidAudio
sign() { codesign --force --sign - --pagesize 4096 --timestamp=none "$@"; }
sign --identifier org.oneios.Passcode out/liboneios-passcode.dylib
sign --identifier org.oneios.FaceID out/liboneios-faceid.dylib
sign --identifier org.oneios.FaceUnlock --entitlements src/ikernel-faceid/entitlements.plist out/oneios-faceunlockd
sign --identifier dev.idroid.audio $D/iDroidAudio
for f in out/lib* out/oneios-faceunlockd $D/iDroidAudio; do codesign -dvv --entitlements - "$f"; done
file out/*
for f in out/lib* out/oneios-faceunlockd $D/iDroidAudio; do otool -L "$f"; done
