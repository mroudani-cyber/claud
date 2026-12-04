#!/usr/bin/env bash
# Builds Unstable SMP without Gradle/Loom (Fabric's maven isn't needed):
#   1. downloads the 1.21.11 server jar from Mojang + intermediary mappings from GitHub
#   2. remaps the server jar to intermediary names (the names the mods are built against)
#   3. compiles src/ against it, the two original mods and compile-only Fabric API stubs
#   4. packs one jar with both original mods nested inside (Fabric jar-in-jar)
#
# Usage: ./build.sh <UnstableStory.jar> <UnstableKingdoms.jar> [more mod jars to bundle...]
#   e.g. also fabric-api, VexBot and Unstable Generation, so the server needs only this one jar.
set -euo pipefail
STORY=$(realpath "$1"); KINGDOMS=$(realpath "$2")
HERE=$(cd "$(dirname "$0")" && pwd)
# Updater.VERSION must equal fabric.mod.json's version, or players would re-download the same update forever.
V_JSON=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["version"])' "$HERE/src/main/resources/fabric.mod.json")
V_CODE=$(grep -o 'VERSION = "[^"]*"' "$HERE/src/main/java/dev/unstablesmp/Updater.java" | cut -d'"' -f2)
[ "$V_JSON" = "$V_CODE" ] || { echo "Version mismatch: fabric.mod.json=$V_JSON Updater.VERSION=$V_CODE"; exit 1; }
W="$HERE/build/work"; OUT="$HERE/build/libs"
mkdir -p "$W" "$OUT"
cd "$W"

if [ ! -f server-intermediary.jar ]; then
  VURL=$(curl -s https://piston-meta.mojang.com/mc/game/version_manifest_v2.json | python3 -c 'import sys,json;print([v["url"] for v in json.load(sys.stdin)["versions"] if v["id"]=="1.21.11"][0])')
  SURL=$(curl -s "$VURL" | python3 -c 'import sys,json;print(json.load(sys.stdin)["downloads"]["server"]["url"])')
  curl -s -o bundler.jar "$SURL"
  rm -rf ex && mkdir ex && (cd ex && unzip -qo ../bundler.jar 'META-INF/versions/*' 'META-INF/libraries/*')
  mkdir -p libs && find ex/META-INF/libraries -name '*.jar' -exec cp {} libs/ \;
  curl -sL -o inter.tiny https://raw.githubusercontent.com/FabricMC/intermediary/master/mappings/1.21.11.tiny
  for a in asm asm-commons asm-tree; do curl -s -o "tool-$a.jar" "https://repo1.maven.org/maven2/org/ow2/asm/$a/9.8/$a-9.8.jar"; done
  TCP="tool-asm.jar:tool-asm-commons.jar:tool-asm-tree.jar"
  mkdir -p remap && javac -d remap -cp "$TCP" "$HERE/tools/Remap.java"
  java -cp "$TCP:remap" Remap inter.tiny ex/META-INF/versions/1.21.11/server-1.21.11.jar server-intermediary.jar
fi

CP="server-intermediary.jar:$STORY:$KINGDOMS:$(ls libs/*.jar | tr '\n' ':')"
rm -rf stubs classes pack && mkdir -p stubs classes pack/META-INF/jars
javac -nowarn -d stubs -cp "$CP" $(find "$HERE/stubs" -name '*.java')
javac -nowarn --release 21 -d classes -cp "$CP:stubs" $(find "$HERE/src/main/java" -name '*.java')
cp -r classes/* pack/
cp "$HERE/src/main/resources/fabric.mod.json" pack/
# Extra mods to bundle (jar-in-jar): copy them in and list them in fabric.mod.json.
for extra in "${@:3}"; do
  cp "$extra" "pack/META-INF/jars/$(basename "$extra")"
  python3 - "pack/fabric.mod.json" "$(basename "$extra")" <<'PY'
import json, sys
p, name = sys.argv[1], sys.argv[2]
d = json.load(open(p))
d.setdefault("jars", []).append({"file": "META-INF/jars/" + name})
json.dump(d, open(p, "w"), indent=2)
PY
  echo "Bundled $(basename "$extra")"
done
# Story without its one custom item, so players can join without the mod (see tools/PatchStory.java).
TCP="tool-asm.jar:tool-asm-commons.jar:tool-asm-tree.jar"
mkdir -p patch && javac -nowarn -d patch -cp "$TCP" "$HERE/tools/PatchStory.java"
java -cp "$TCP:patch" PatchStory "$STORY" pack/META-INF/jars/UnstableStory-1.0.39.1.jar
cp "$KINGDOMS" pack/META-INF/jars/UnstableKingdoms-1.0.53.jar
rm -f "$OUT/UnstableSMP-$V_JSON.jar"
(cd pack && zip -qr0 "$OUT/UnstableSMP-$V_JSON.jar" .)
echo "Built $OUT/UnstableSMP-$V_JSON.jar"
