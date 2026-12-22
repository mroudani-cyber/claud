#!/bin/bash
# release.sh <out dir> : builds the APK, the Windows game and its setup file.
# Signing: KEYSTORE (file) and KEYPASS (file with the password); alias "island". Keep both: updates must be signed with the same key.
source "$(dirname "$0")/../env.sh"; O=$1; mkdir -p "$O"; set -e
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH=$KEYSTORE GODOT_ANDROID_KEYSTORE_RELEASE_USER=island GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=$(cat "$KEYPASS")
$GD --headless --path "$KI/game" --export-release Windows "$O/KnightIsland.exe"
$GD --headless --path "$KI/game" --export-release Android "$O/KnightIsland.apk"
makensis -V2 -DOUT="$O" -DICO="$KI/game/icons/game.ico" "$KI/pipeline/setup.nsi" & NSIS=$!  # the slow one; the APK is packed beside it
# the APK again with its textures zipped, aligned and signed
BT=$ANDROID_HOME/build-tools/35.0.0; python3 "$KI/pipeline/pack_apk.py" "$O/KnightIsland.apk" "$O/p.apk"; $BT/zipalign -f -P 16 4 "$O/p.apk" "$O/KnightIsland.apk"; rm "$O/p.apk"
$BT/apksigner sign --ks "$KEYSTORE" --ks-key-alias island --ks-pass file:"$KEYPASS" --v4-signing-enabled false "$O/KnightIsland.apk"; $BT/apksigner verify "$O/KnightIsland.apk"
wait $NSIS
