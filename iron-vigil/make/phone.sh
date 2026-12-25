#!/bin/bash
# phone.sh : builds the telephone version. Data from phone.py ( worlds, people ) and texphone.gd ( sheets ) lie in $W/apk/g already; new code, sounds and pictures are brought over, then all is packed and signed
#   KEY folder: release.keystore and pw, both kept out of this repository
source "$(dirname "${BASH_SOURCE[0]}")/../env.sh"; cd "$(dirname "${BASH_SOURCE[0]}")/../game"; G=$W/apk/g; K=${KEY:-/tmp/claude-0/s/690573811639/scratchpad/key}
rm -rf $G/src; mkdir $G/src; cp -r sh fx type snd main.tscn mats.json vo.json $G/; cp folk/gait.json $G/folk/; cp bin/libcling.android.arm64.so bin/libcling.linux.so bin/cling.gdextension $G/bin/; sed -i '/windows/d' $G/bin/cling.gdextension
todo=main.gd; while [ -n "$todo" ]; do next=""; for f in $todo; do [ -f $G/src/$f ] && continue; cp src/$f $G/src/; next="$next $(grep -ohE 'res://src/[a-z0-9_]+\.gd' src/$f | sort -u | xargs -r -n1 basename)"; done; todo=$(echo $next); done
sed -i 's/const int N = 34;/const int N = 20;/' $G/fx/day.gdshader
cd $G; [ -L tex/c ] && { rm tex/c; mv $W/apk/astc tex/c; }
timeout 200 $GD --headless --path . --import 2>&1 | grep -i "error" | head
export GODOT_ANDROID_KEYSTORE_RELEASE_PATH=$K/release.keystore GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD="$(cat $K/pw)"; export GODOT_ANDROID_KEYSTORE_RELEASE_USER=$(keytool -list -keystore $K/release.keystore -storepass "$(cat $K/pw)" 2>/dev/null | grep PrivateKeyEntry | cut -d, -f1)
$GD --headless --path . --export-release Android $W/apk/IronVigil.apk 2>&1 | grep -i "error" -A2 | head; ls -la $W/apk/IronVigil.apk
