# KHAKATA · Android

## Download for Android: Stability preview

**[Download KHAKATA Stability APK · v0.3.0-stability-preview](https://github.com/vishwajeetguru/khakata-game-apk/releases/download/v0.3.0-stability-preview/KHAKATA-Stability-0.3.0-preview.apk)** · Android 8.0+ · No GitHub sign-in needed

- New compatibility test build. Start in **Balanced**. It targets up to 30 FPS, uses a smaller render buffer, and does not offer fixed 1080p. **High** is optional for the current session.
- This installs as **KHAKATA Stability**, beside existing previews. Do not uninstall older apps or clear their data if you want to keep their saves; saves do not transfer.
- Android emulator tested; not verified on a physical OPPO Reno 2Z. If the phone has already hung or shut down with the Full HD preview, do not retry that older Full HD build. Stop testing if the phone heats up or hangs. [Stability release notes and checksum](https://github.com/vishwajeetguru/khakata-game-apk/releases/tag/v0.3.0-stability-preview)

## Older Full HD preview

**[Download KHAKATA Full HD APK · v0.2.0-full-hd-preview (~50 MB)](https://github.com/vishwajeetguru/khakata-game-apk/releases/download/v0.2.0-full-hd-preview/KHAKATA-Full-HD-0.2.0-preview.apk)** · Android 8.0+ · No GitHub sign-in needed

- **Already have KHAKATA Full HD?** You don't need to download or reinstall this APK. It's the same preview.
- **Installing Full HD for the first time?** Open the downloaded APK on your Android phone and tap **Install**. Keep the original **KHAKATA** installed: Full HD is a separate preview, and your original save does not transfer.
- In the preview, choose **Pause → Graphics & Camera → Full HD 1080p** for native 1920×1080 SDR rendering. Choose **High** if your phone struggles.
- No additional asset download is required. [Full HD tests and screenshots](https://github.com/vishwajeetguru/khakata-game-apk/blob/android/control-polish/docs/android-full-hd.md) · [Release notes and checksum](https://github.com/vishwajeetguru/khakata-game-apk/releases/tag/v0.2.0-full-hd-preview)

## In-app updates: not released yet

The preview APKs do **not** include in-app updates. When the signed update-enabled APK is published, its direct download will replace the top link on this page. You'll install that new app once, then use **Update** inside the game for future releases. Preview saves do not transfer to the new app; keep your preview installed if you want to keep playing that save.

## Original V66 Android preview (older build)

**[Download original KHAKATA APK · v0.1.0-v66-preview (~50 MB)](https://github.com/vishwajeetguru/khakata-game-apk/releases/download/v0.1.0-v66-preview/KHAKATA-0.1.0-v66-preview.apk)** · Existing original-app saves stay here.

The Android previews bundle the existing [KHAKATA browser game](https://github.com/vishwajeetguru/khakata-game) at V66. The browser release is independent. You need Android System WebView with WebGL2 support. Open the downloaded APK in Android and follow its install prompt. This is a sideloadable preview, not a Play Store release. If the app reports a graphics issue, try its offered Mobile Safe recovery or update Android System WebView.

## Graphics and build notes

For every APK release, show the exact GitHub release tag in the README download label and link directly to that tag’s APK. Keep the current recommended build first and older builds clearly marked.

The Full HD preview adds the single-stick Android HUD, High world-material effects and a true 1920×1080 option. The [release workflow](https://github.com/vishwajeetguru/khakata-game-apk/blob/release/full-hd-preview/.github/workflows/publish-full-hd-preview.yml) packages it under a separate Android identity so it will not replace the original app. Mobile HDR output and physical-phone FPS/thermals are not certified. The build instructions below describe the **original** V66 package from this branch; use the linked release workflow to see how the Full HD preview is built.

## Build from the exact browser source

Requirements: JDK 17+, Python 3, Bash, zip, Android SDK Platform 35 and Build Tools 35.0.0. Use a clean checkout of the commit in `upstream.lock`. The build verifies that the upstream JS is identical to its ordered source sections before staging. It bundles `index.html`, `assets/`, and the runtime under `src/`, verifies entry references and compares every packaged runtime file to the upstream copy. The resolution change is the only runtime patch.

```sh
git clone https://github.com/vishwajeetguru/khakata-game.git ../khakata-game
git -C ../khakata-game checkout --detach "$(cat upstream.lock)"
# Set ANDROID_HOME, KHAKATA_KEYSTORE, and KHAKATA_KS_PASS privately.
# KHAKATA_KEY_ALIAS defaults to khakata-preview.
scripts/build-apk.sh ../khakata-game
```

Optional direct tool paths: `ANDROID_PLATFORM_JAR`, `ANDROID_BUILD_TOOLS`. `ECJ_JAR` can substitute for javac. Signing material is never checked in. Keep the same signing key for in-place APK updates.

## Runtime and scope

- A landscape, immersive Android Activity hosts the bundled game through a read-only synthetic HTTPS origin. Network permission, WebView file/content access, and external navigation are absent. DOM storage keeps the game's saves within the app. Byte-range responses for bundled audio/video support native seeking.
- This is the public V66 runtime, not a remake. No private images, recordings, missing third-party music, or assets excluded upstream were added. This build is a single download with the content included; a smaller launcher and separate optional high-res packs would be a later delivery change.
- Photo framing remains in the game. Saving a web-generated screenshot into Android Gallery requires a dedicated Android export path and is not verified in this preview. Phone integration, native HDR, Play Store signing, and browser-to-APK save migration are not claimed.

## Android playtest (physical phone)

1. With Wi-Fi/mobile data off, cold open and reach the starting village. Rotate both landscape ways; check controls and system-bar clearance.
2. Walk and look; enter a vehicle, drive and exit. Open the map and test the village → Akola route. In Akola, cross the old South Avenue limit without snapback.
3. Check day/night, rain, High/Low, movement controls, settings, and saving across process restart. Record FPS/heat on High for 10 minutes on both a middle-tier and a high-end phone. If High is unstable, try Low or Mobile Safe.
4. Verify audio focus/background-resume, Android Back, touch layout, and existing browser behavior separately. Gallery export and any other OS-specific edge require targeted follow-up.
