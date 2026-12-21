# KHAKATA Android in-app updates

## Player experience
- Install the new `in.khakata.game.android` channel once. It is a different app from both older preview packages. Do not uninstall either old preview if it holds progress; storage does not automatically move to the new package.
- On a cold start the app checks the stable feed in the background. An available update appears in a native dialog. Pause → Graphics & Camera → Check for updates also checks on demand.
- **Update** downloads the APK in the app. Android asks permission to install from this app if necessary and shows its native install confirmation. Installation is not silent. A new APK is still transferred; the player no longer has to download it manually or visit the README.
- Normal updates offer **Later**. A verified newer feed can mark a minimum supported build, showing **Update required** or **Exit game** for lower builds. A missing/network-failed feed never blocks offline play. In-place updates keep the app package, signer, WebView storage origin and existing save files.

## Publisher checklist
1. Establish and back up one owner-controlled signing identity for `in.khakata.game.android` before distributing its first APK. Keep the keystore and password in the owner's controlled secret storage. Do not post them in chat, commit them, upload them as workflow evidence, or reuse the disposable test signer.
2. Build with `scripts/build-apk.sh` against the exact `upstream.lock`, setting the authorized signing key privately. Keep the same Android package, signer, and storage origin. Increase Android `versionCode` for each usable update. If rolling back code, ship it as another higher version.
3. Publish and anonymously verify the release asset, for example `KHAKATA-Android-0.3.1.apk` under tag `v0.3.1`. Verify the hash, bytes, APK signing certificate, and an in-place installation over a disposable save before changing the feed.
4. Only after that, update `android-update-channel:updates/stable.json`. Set `minSupportedVersionCode` to the current floor (or raise it intentionally for a required update). Publishing an APK alone does not turn on the update prompt.

Illustrative manifest; substitute the actual byte count and digest from the published APK:

```json
{
  "schema": 1,
  "packageName": "in.khakata.game.android",
  "versionCode": 2,
  "versionName": "0.3.1",
  "minSupportedVersionCode": 1,
  "apkBytes": 50000000,
  "sha256": "replace with actual sha256 digest",
  "apkUrl": "https://github.com/vishwajeetguru/khakata-game-apk/releases/download/v0.3.1/KHAKATA-Android-0.3.1.apk"
}
```

The fixed HTTPS feed is owned by the project. Native code restricts release and redirect hosts, bounds downloads, verifies bytes and SHA-256, checks the expected package and version, and compares the APK signer to the installed signer before passing a verified file to Android. Android then verifies installation itself. No external page is loaded into the game WebView. The CI test uses a disposable signer and a disposable data marker and must not publish its APKs.
