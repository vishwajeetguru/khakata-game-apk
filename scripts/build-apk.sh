#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
cd "$root"
upstream=${1:?usage: scripts/build-apk.sh /path/to/upstream-checkout}
upstream=$(realpath -- "$upstream")
sdk=${ANDROID_HOME:-${ANDROID_SDK_ROOT:-}}
jar=${ANDROID_PLATFORM_JAR:-${sdk}/platforms/android-35/android.jar}
tools=${ANDROID_BUILD_TOOLS:-${sdk}/build-tools/35.0.0}
for p in "$jar" "$tools/aapt2" "$tools/d8" "$tools/zipalign" "$tools/apksigner"; do
  if [[ ! -f "$p" ]]; then printf 'Missing Android tool: %s\n' "$p" >&2; exit 2; fi
done
mkdir -p build
work=$(mktemp -d "$root/build/apk.XXXXXX")
mkdir -p "$work/assets/web" "$work/res/drawable" "$work/classes" "$work/dex"
cp -R android/res/. "$work/res/"
python3 scripts/stage_game.py "$upstream" "$work/assets/web" > "$work/packaging.json"
cp "$work/assets/web/assets/khakata-touch-icon.png" "$work/res/drawable/khakata_icon.png"
"$tools/aapt2" compile --dir "$work/res" -o "$work/res.zip"
"$tools/aapt2" link -I "$jar" --manifest android/AndroidManifest.xml -A "$work/assets" \
  -0 mp3 -0 ogg -0 opus -0 wav -0 mp4 -0 webm "$work/res.zip" -o "$work/unsigned.apk"
mapfile -d '' sources < <(find android/src -name '*.java' -print0)
if [[ -n "${ECJ_JAR:-}" ]]; then
  java -jar "$ECJ_JAR" -proc:none -source 8 -target 8 -bootclasspath "$jar" -d "$work/classes" "${sources[@]}"
else
  javac -source 8 -target 8 -bootclasspath "$jar" -d "$work/classes" "${sources[@]}"
fi
(cd "$work/classes" && zip -q -r "$work/classes.jar" .)
"$tools/d8" --lib "$jar" --min-api 26 --output "$work/dex" "$work/classes.jar"
(cd "$work/dex" && zip -q "$work/unsigned.apk" classes.dex)
"$tools/zipalign" -f 4 "$work/unsigned.apk" "$work/aligned.apk"

# Never store a private signing key in source control. A stable preview key allows in-place preview updates.
keystore=${KHAKATA_KEYSTORE:?Set KHAKATA_KEYSTORE to your Android preview or release keystore path}
alias=${KHAKATA_KEY_ALIAS:-khakata-preview}
: "${KHAKATA_KS_PASS:?Set KHAKATA_KS_PASS in the environment}"
out="$work/KHAKATA-0.1.0-v66-preview.apk"
"$tools/apksigner" sign --ks "$keystore" --ks-key-alias "$alias" --ks-pass env:KHAKATA_KS_PASS --out "$out" "$work/aligned.apk"
"$tools/apksigner" verify --verbose "$out"
"$tools/zipalign" -c 4 "$out"
"$tools/aapt2" dump badging "$out" | grep -E "^package:|^sdkVersion:|^targetSdkVersion:|^launchable-activity:"
cp "$out" "$root/build/"
cp "$work/packaging.json" "$root/build/"
python3 scripts/verify_apk.py "$root/build/$(basename "$out")" "$upstream"
(cd "$root/build" && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
printf '\nAPK: %s\n' "$root/build/$(basename "$out")"
