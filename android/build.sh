#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
sdk="${ANDROID_HOME:?Set ANDROID_HOME}"
export PATH="$sdk/build-tools/35.0.0:$PATH"
jar="$sdk/platforms/android-35/android.jar"
out="$(mktemp -d)"
trap 'rm -rf "$out"' EXIT
mkdir -p "$out/classes" "$out/res/drawable"
cp ../frontend/public/krishimitra-logo.png "$out/res/drawable/farmer.png"
aapt2 compile --dir "$out/res" -o "$out/resources.zip"
aapt2 link -I "$jar" --manifest AndroidManifest.xml -o "$out/base.apk" "$out/resources.zip"
javac --release 8 -cp "$jar" -d "$out/classes" MainActivity.java
d8 --lib "$jar" --min-api 24 --output "$out" "$out/classes/app/krishimitra/fielddemo/MainActivity.class"
(cd "$out" && zip -q base.apk classes.dex)
zipalign -f 4 "$out/base.apk" "$out/aligned.apk"
keytool -genkeypair -keystore "$out/test.p12" -storepass android -keypass android -alias demo -keyalg RSA -keysize 2048 -validity 365 -dname 'CN=KrishiMitra Test'
apksigner sign --ks "$out/test.p12" --ks-pass pass:android --out KrishiMitra.apk "$out/aligned.apk"
apksigner verify --verbose KrishiMitra.apk
aapt dump badging KrishiMitra.apk | grep 'launchable-activity'
