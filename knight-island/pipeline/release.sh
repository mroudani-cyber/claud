#!/bin/bash
# release.sh <out dir> : builds the APK (also in two parts), the Windows game and its two setup files.
# Signing: KEYSTORE (file) and KEYPASS (file with the password); alias "island". Keep both: updates must be signed with the same key.
source "$(dirname "$0")/../env.sh"; O=$1; mkdir -p "$O"; set -e
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH=$KEYSTORE GODOT_ANDROID_KEYSTORE_RELEASE_USER=island GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD=$(cat "$KEYPASS")
$GD --headless --path "$KI/game" --export-release Windows "$O/KnightIsland.exe"
# the phone carries the City's walls at half the size (pipeline/scans_small.py); the full ones come back whatever happens
C=$KI/game/city; [ -f "$O/scan2/scan.json" ] || python3 -I "$KI/pipeline/scans_small.py" "$C/scan" "$O/scan2"
back() { if [ -d "$O/scan4" ]; then rm -rf "$C/scan"; mv "$O/scan4" "$C/scan"; fi; }; trap back EXIT
mv "$C/scan" "$O/scan4"; cp -r "$O/scan2" "$C/scan"
$GD --headless --path "$KI/game" --export-release Android "$O/KnightIsland.apk"
back; trap - EXIT
CUT=$(python3 -I "$KI/pipeline/halves.py" "$O/KnightIsland.exe" "$O"); W() { makensis -V2 -DOUT="$O" -DSIZE=$(stat -c %s "$O/KnightIsland.exe") -DICO="$KI/game/icons/game.ico" "$KI/pipeline/$1.nsi"; }
W setup & N1=$!; W setup2 & N2=$!  # the slow ones; the APK is packed beside them
# the APK again with its textures zipped, aligned and signed
BT=$ANDROID_HOME/build-tools/35.0.0; python3 "$KI/pipeline/pack_apk.py" "$O/KnightIsland.apk" "$O/p.apk"; $BT/zipalign -f -P 16 4 "$O/p.apk" "$O/KnightIsland.apk"; rm "$O/p.apk"
$BT/apksigner sign --ks "$KEYSTORE" --ks-key-alias island --ks-pass file:"$KEYPASS" --v4-signing-enabled false "$O/KnightIsland.apk"; $BT/apksigner verify "$O/KnightIsland.apk"
wait $N1; wait $N2; rm -f "$O/part1" "$O/part2" "$O/KnightIsland.apk.idsig"
# the APK in two parts: a stored zip cut in two (7-Zip and ZArchiver open the .001)
(cd "$O"; rm -f KnightIsland-APK.zip*; zip -0 -q KnightIsland-APK.zip KnightIsland.apk; split -b 400000000 -d -a 3 --numeric-suffixes=1 KnightIsland-APK.zip KnightIsland-APK.zip.; rm KnightIsland-APK.zip)
