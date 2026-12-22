#!/bin/bash
# release.sh <out dir> : builds the APK, the Windows game and its setup file.
# Signing: KEYSTORE (file) and KEYPASS (file with the password); alias "island". Keep both: updates must be signed with the same key.
source "$(dirname "$0")/../env.sh"; O=$1; mkdir -p "$O"; set -e
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH=$KEYSTORE GODOT_ANDROID_KEYSTORE_RELEASE_USER=island GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=$(cat "$KEYPASS")
$GD --headless --path "$KI/game" --export-release Windows "$O/KnightIsland.exe"
$GD --headless --path "$KI/game" --export-release Android "$O/KnightIsland.apk"
makensis -V2 -DOUT="$O" -DICO="$KI/game/icons/game.ico" "$KI/pipeline/setup.nsi"
