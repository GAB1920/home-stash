#!/bin/bash
# Builds and signs Home Stash without Gradle: aapt2 -> javac -> d8 -> zipalign -> apksigner.
# Needs Java 17+ and the Android SDK (build-tools 35.0.0, platform android-35).
#   ANDROID_SDK      SDK folder (default: Homebrew's android-commandlinetools)
#   HOMESTASH_KS_PASS  signing key password (default: homestash)
# Keep android/homestash.keystore safe: updates only install over the app if signed with the same key.
set -euo pipefail
cd "$(dirname "$0")"
SDK=${ANDROID_SDK:-/opt/homebrew/share/android-commandlinetools}
BT=$SDK/build-tools/35.0.0
JAR=$SDK/platforms/android-35/android.jar
PASS=${HOMESTASH_KS_PASS:-homestash}
rm -rf build && mkdir -p build/flat build/gen build/classes build/dex
python3 build-assets.py
"$BT/aapt2" compile --dir res -o build/flat/
"$BT/aapt2" link -o build/base.apk -I "$JAR" --manifest AndroidManifest.xml \
  --java build/gen -A assets build/flat/*.flat
javac --release 17 -nowarn -classpath "$JAR" -d build/classes $(find src build/gen -name '*.java')
"$BT/d8" --release --min-api 29 --lib "$JAR" --output build/dex $(find build/classes -name '*.class')
cp build/base.apk build/unsigned.apk
(cd build/dex && zip -q -j ../unsigned.apk classes.dex)
"$BT/zipalign" -f -p 4 build/unsigned.apk build/aligned.apk
[ -f homestash.keystore ] || keytool -genkeypair -keystore homestash.keystore -alias homestash \
  -keyalg RSA -keysize 2048 -validity 10000 -storepass "$PASS" -keypass "$PASS" \
  -dname "CN=Home Stash" >/dev/null 2>&1
"$BT/apksigner" sign --ks homestash.keystore --ks-pass "pass:$PASS" --out HomeStash.apk build/aligned.apk 2>/dev/null
"$BT/apksigner" verify HomeStash.apk 2>/dev/null && echo "Built android/HomeStash.apk"
echo "Install on a connected phone:  adb install -r android/HomeStash.apk"
