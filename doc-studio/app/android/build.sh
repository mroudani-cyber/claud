# sh build.sh SDKDIR OUT.apk   (SDKDIR holds bt/<build tools> and pf/android.jar; the signing key stays out of the repository)
set -e; [ $(wc -c < "$(dirname "$0")/../../shorts10/assets/app.key") -ge 64 ]; cd "$(dirname "$0")"; B=$(ls -d $1/bt/*|head -1); J=$1/pf/android.jar; T=$(mktemp -d); K=${KEY:-../../shorts10/assets/mccase.jks}
[ -f $K ] || keytool -genkeypair -keystore $K -storepass mccase-local -alias k -keyalg RSA -keysize 2048 -validity 12000 -dname "CN=MC Case"
mkdir -p $T/as $T/g; python3 page.py $T/as/index.html; echo "package com.mccase.studio;class Key{static final String K=\"$(cat ../../shorts10/assets/app.key)\";}" > $T/g/Key.java
$B/aapt2 compile --dir res -o $T/r.zip; $B/aapt2 link -A $T/as -I $J --manifest AndroidManifest.xml -o $T/a.apk $T/r.zip
javac -parameters -nowarn -source 8 -target 8 -bootclasspath $J -d $T/c src/com/mccase/studio/*.java $T/g/Key.java; $B/d8 --min-api 23 --lib $J --output $T $(find $T/c -name '*.class')
(cd $T; zip -qj a.apk classes.dex); $B/zipalign -f 4 $T/a.apk $T/b.apk; $B/apksigner sign --ks $K --ks-pass pass:mccase-local --out $2 $T/b.apk; $B/apksigner verify --print-certs -v $2 | head -5; $B/aapt dump badging $2 | grep -E "^package|label=|sdkV|targetS"; rm -rf $T
