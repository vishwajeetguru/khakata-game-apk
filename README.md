# KHAKATA · Android

**[Download KHAKATA APK for Android (~50 MB)](https://github.com/vishwajeetguru/khakata-game-apk/releases/download/v0.1.0-v66-preview/KHAKATA-0.1.0-v66-preview.apk)** · V66 signed preview · Android 8.0+

Standalone, sideloadable Android preview of the existing [KHAKATA browser game](https://github.com/vishwajeetguru/khakata-game), built from its V66 Movement Fixes release. Android and browser releases are independent: this repository owns APK packaging, while the browser repository owns the world and game logic.

## Install the preview

1. Tap the direct APK link above on your Android phone. A GitHub account is not required.
2. Open the downloaded APK and follow Android's install prompt for your browser if needed. This is a preview build, not a Play Store release.
3. Open **KHAKATA**. The app uses landscape and bundles the web runtime and public game assets. No browser or Internet connection is required for the shipped core game.
4. If a rendering issue stops the game, use **Retry in Mobile Safe** if offered. Update Android System WebView/Chrome if the game reports unavailable WebGL2.

Minimum Android 8.0; a functional hardware-accelerated WebGL2 implementation in Android System WebView is required in practice. Hardware/FPS/thermal validation on a real Android phone is required before production distribution. The APK uses a preview signing identity, not a Play release key. Do not uninstall casually: app-local saves are not synced with the browser.

## High graphics

Android starts with the upstream mobile boot budget and shows its existing graphics settings. When **High** passes the upstream frame-stability checks, the package raises the mobile warm render ceiling from 176,000 to 270,000 pixels (about 53% more permitted render pixels, not a measured FPS or GPU claim), and the pixel-ratio cap from 0.78 to 0.96. The existing slow-frame/thermal-sensitive resolution fallback and Mobile Safe mode remain intact. The device and screen geometry determine the actual framebuffer size.

This is still a hardware-accelerated **WebGL2/SDR** renderer. The V66 code intentionally does not allocate mobile HDR color buffers. HDR display output, a Vulkan renderer, and identical texture/render density across arbitrary phones are not part of this preview. Do not infer console-quality or native HDR from APK packaging. Desktop/browser graphics are unchanged.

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
