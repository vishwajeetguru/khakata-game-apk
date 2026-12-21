# KHAKATA V66 Android QA

## Builds and environment

- Published artifact: [V66 preview](https://github.com/vishwajeetguru/khakata-game-apk/releases/tag/v0.1.0-v66-preview), SHA-256 `6f1bae72535338967c5a2276dbdc9d31c2a4010bf671da05b66599547538a4ae`.
- Browser source: [V66, 6a90417](https://github.com/vishwajeetguru/khakata-game/tree/6a90417a3470c05a2936ea986089be638920b17f). Android preserves the bundled game; it is not a hosted browser shortcut.
- Android 14 x86_64 AOSP, WebView 113, 960×540 physical / 640×360 CSS landscape, SwiftShader. UI and runtime tests, not certification for retail Android hardware, GPU speed, display HDR, heat or multitouch hardware.
- [Release APK run](https://github.com/vishwajeetguru/khakata-game-apk/actions/runs/50744331177) installed the exact signed public APK. It opened with airplane mode set and Wi-Fi/mobile data switched off. The public app has no network permission. The first run was still loading at 45 s and had rendered the village by the 60 s screenshot; do not extrapolate that time to phones.
- [Baseline versus candidate](https://github.com/vishwajeetguru/khakata-game-apk/actions/runs/50745134862) used isolated diagnostic copies: stock game bytes unchanged, or exactly three Android presentation/input files changed. The diagnostic native launcher enabled local WebView inspection on a disposable emulator; no diagnostic APK is published. JSON assertions are the test results: a green GitHub job only means the test suite collected data.

## What is verified

| Flow | Result and scope |
| --- | --- |
| Installer, launch, landscape, renderer | Published APK installed, village rendered; diagnostic verified WebGL2 and High SDR profile. No application crash in the release smoke-test interval. |
| Move, Look and simulated multitouch | Actual WebView touch dispatch moved the player, changed the camera, and tested pointer cancellation and combined release on stock and candidate. One distinct native ADB swipe left the stock Look knob deflected and the next minimap touch did not open the atlas; this exact hardware/input sequence is not certified fixed. |
| Minimap and Pause menu Map | Both opened the atlas from clean stock gameplay. Android Back closed it. The full atlas offered categories, zoom and fast-travel entry points; a real waypoint/travel was not asserted in these runs. |
| Pause and app lifecycle | Native Back opened and closed Pause during play; Android Home and reopening resumed the existing task. Low SDR stayed selected after force-stop/relaunch. |
| Face View and Dismiss Eagle | Reproduced: the stock Face View button overlapped Dismiss Eagle and blocked the Dismiss center. The Android candidate separated both and each center was hittable. |
| Akola and world data | Diagnostic loaded 83 city buildings, 14 roads and 23 traffic entries, observed a train, 50 NPCs and working traffic signal phases. Diagnostic placement at z=408 reached the area beyond the old cutoff. This was not a full drive from the village or a saved-checkpoint regression. |
| Context and missing proof | A scripted car attempt did not establish that it entered a driven vehicle. The taxi/animal checks did not certify those flows; some extra assertions used private JS variables and are invalid as user-flow failures. Do not interpret an assertion harness error as a product bug. |

## Focused candidate retest

[Final candidate run](https://github.com/vishwajeetguru/khakata-game-apk/actions/runs/50745938888) passed all nine assertions. Measured Resume at 44 CSS px, verified a real tap closed Pause, and confirmed its amber background. Confirmed Face View is in the On foot editor, all three preview modes are present, and saving 110% Move size wrote the setting and closed the editor. Both Face View and Dismiss Eagle accepted real touch events. First-/third-person transitions were asserted through built-in game diagnostics. Pause → Map opened by touch and closed via Escape (Android Back mapping separately verified on the actual release).

The motorcycle was mounted using a diagnostic fixture, not through organic boarding. Boost/Brake/Horn appeared in that context, and touching Get out exited the stopped motorcycle. This does not certify braking movement, horn audio, traffic driving or the car/passenger path. DSLR opened and closed; neither shutter export nor file save was asserted. 50 NPCs, road/city, train, horse rig, shops and timed signal states were present; this is not an end-to-end play-through of those features.

## Android-only control changes on this branch

1. Joystick up, cancel and lost capture are handled at window capture phase and matched to the owning pointer. The input state is cleared before releasing capture; blur, background visibility and page hide also reset the input.
2. Face View is moved into the touch HUD and appears in the On foot layout editor. Existing saved Move/Look settings are preserved; the new entry receives its default values.
3. Pause Resume gets a high-contrast amber button with a minimum 44 CSS-pixel height and a visible keyboard focus outline. This is a visual repair; the old Resume button was enabled.
4. Staging and verification share exact, fail-closed byte adaptations for the pinned browser revision. Nothing changed in the browser repo or the published APK.

## Play-through still required before calling the port complete

- Two Android phones: Wi-Fi/mobile-off cold boot; low-memory and long sessions; safe-area clearance; audio interruption; swipe cancellation, two fingers, multitouch hardware and overlays. Compare measured frame times only on phones.
- Controls: start stock, try Walk/Run/Jump and landing-roll direction, indoor exits, first/third/Face, customized size/opacity/visibility/layout across a force-stop, and different landscape aspect ratios.
- Vehicles: motorbike, cycle, scooter, rickshaw driver/passenger, city taxi, bus, tractor/trailer, truck, horse and boat where present. Confirm seat chooser, move/turn/boost/brake/horn, stopping and exit, traffic and collision, passenger destination, stops/bell and in-vehicle camera. Drive village to Akola and reload a position past the former South Avenue limit.
- Map: pin/filter/zoom/fast travel, hint overlays, Back and safe arrival. Check the school pickup, inventory and Home storage, doorbell/interior, emotes, prayer, NPC talk/actions, companion/eagle flight and avatar changes separately.
- World: weather/day-night/wet roads, train, region entrances, bazaar/stall audio, Mahadev and Hill Mandir, salon controls with approved local content only. Photo framing and file export to Gallery are separate; audio fidelity and recording need device checks. Remaining arcade mechanics are not covered by this test suite.
- Install a signed update over a disposable v1 save before release. Preserve the package, certificate and storage origin; increase versionCode. If reverting, publish the previous code with a higher version and the same signer rather than asking users to uninstall.
