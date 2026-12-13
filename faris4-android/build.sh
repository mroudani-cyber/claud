#!/usr/bin/env bash
# Builds Faris4.apk from ../faris4-app without Gradle.
# Needs: JDK 17+, Android SDK with platforms;android-34 and build-tools;34.0.0.
#   ANDROID_SDK=/path/to/sdk  KEYSTORE=/path/release.jks  KS_PASS=...  ./build.sh
set -euo pipefail
cd "$(dirname "$0")"
SDK=${ANDROID_SDK:?set ANDROID_SDK to your Android SDK folder}
BT=$SDK/build-tools/34.0.0
JAR=$SDK/platforms/android-34/android.jar
KEYSTORE=${KEYSTORE:-$HOME/.faris4/release.jks}
KS_PASS=${KS_PASS:?set KS_PASS (keystore password)}
OUT=build; rm -rf $OUT; mkdir -p $OUT/assets/www/fonts $OUT/classes $OUT/gen $OUT/dex

# 1. web app -> assets (fonts served locally so the app works offline)
cp ../faris4-app/icon.svg ../faris4-app/3d.js $OUT/assets/www/
cp -r ../faris4-app/vendor ../faris4-app/assets $OUT/assets/www/
cp fonts/* $OUT/assets/www/fonts/
python3 - <<'PY'
import re
s=open('../faris4-app/index.html',encoding='utf-8').read()
s=re.sub(r'<link rel="preconnect"[^>]*>\n','',s)
s=re.sub(r'<link href="https://fonts.googleapis.com[^>]*>','<link rel="stylesheet" href="fonts/fonts.css">',s)
s=s.replace('<link rel="manifest" href="manifest.webmanifest">\n','')
assert 'fonts.googleapis' not in s
open('build/assets/www/index.html','w',encoding='utf-8').write(s)
PY

# 2. resources + manifest
$BT/aapt2 compile --dir res -o $OUT/res.zip
$BT/aapt2 link -I $JAR --manifest AndroidManifest.xml -A $OUT/assets \
  --java $OUT/gen -o $OUT/unsigned.apk $OUT/res.zip

# 3. code
javac -nowarn -source 8 -target 8 -Xlint:-options -classpath $JAR -d $OUT/classes \
  $(find src $OUT/gen -name '*.java')
$BT/d8 --release --lib $JAR --min-api 24 --output $OUT/dex $(find $OUT/classes -name '*.class')
(cd $OUT/dex && zip -q -j ../unsigned.apk classes.dex)

# 4. align + sign
if [ ! -f "$KEYSTORE" ]; then
  mkdir -p "$(dirname "$KEYSTORE")"
  keytool -genkeypair -keystore "$KEYSTORE" -storepass "$KS_PASS" -keypass "$KS_PASS" \
    -alias faris4 -keyalg RSA -keysize 3072 -validity 10000 -dname "CN=Faris 4" >/dev/null 2>&1
fi
$BT/zipalign -p -f 4 $OUT/unsigned.apk $OUT/aligned.apk
$BT/apksigner sign --ks "$KEYSTORE" --ks-pass pass:$KS_PASS --ks-key-alias faris4 --out Faris4.apk $OUT/aligned.apk
$BT/apksigner verify --print-certs Faris4.apk | head -3
ls -l Faris4.apk
