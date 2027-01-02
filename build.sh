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
  -framework AVFoundation -framework Vision -framework CoreMedia -framework CoreVideo -framework CoreGraphics \
  -o out/oneios-faceunlockd
sign() { codesign --force --sign - --pagesize 4096 --timestamp=none "$@"; }
sign --identifier org.oneios.Passcode out/liboneios-passcode.dylib
sign --identifier org.oneios.FaceID out/liboneios-faceid.dylib
sign --identifier org.oneios.FaceUnlock --entitlements src/ikernel-faceid/entitlements.plist out/oneios-faceunlockd
for f in out/lib* out/oneios-faceunlockd; do codesign -dvv --entitlements - "$f"; done
file out/*
for f in out/lib* out/oneios-faceunlockd; do otool -L "$f"; done
