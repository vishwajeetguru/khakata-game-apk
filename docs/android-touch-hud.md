# Android single-stick HUD QA

The Android candidate has a left Move joystick and right-side world drag for camera look. The drag begins only on the game surface, not on a button; mute, map, settings, riding and photo dialogs keep ownership of their own touches. Punch, Block, Jump, Actions and Face View have separate, accessible icon buttons. Map is on the far right and Photo has its own placement. Settings → Controls → Customize mobile controls supports On foot, Driving and Eagle previews, draggable controls, size, opacity, visibility, reset and save. Existing layout customizations migrate; unrelated game saves are unchanged.

[Android 14 run and screenshot artifacts](https://github.com/vishwajeetguru/khakata-game-apk/actions/runs/50747673844). This is an emulator candidate and does not replace the public V66 APK.

## Vehicle coverage

- The camera sweep found distinct first- and third-person views for **20 parked instances** across motorcycles, scooters and bicycles, including hill parking variants. This proves camera state in diagnostic mounts, not 20 complete road trips.
- Actual touch reached the seat chooser and seated the player on the village bus, both tractors, and the Mahadev taxi. The two camera angles differed in each. Those checks did not certify stop-and-exit for all four.
- Auto driver, auto passenger, horse and five of the prompted city-vehicle fixtures produced distinct camera perspectives. Seven remaining city attempts did not enter a controllable vehicle under the fixture; they remain unverified, not passed.
- Motorcycle Get out worked when stopped. Boat touch entry reached the boat pilot. In the final retest, its Return to ghat control was visible and touch returned the player to shore. Run/Brake/Horn are not shown while rowing. Train is observed world traffic, not a boardable vehicle.

The emulator verified Move and world-camera swipe at the same time, touch cancellation, Map immediately after a swipe, Photos opening/closing, and saving a resized Move control. It does not measure phone GPU, battery or thermal performance.

## High SDR from launch

[Matched camera comparison and graphics regression test](https://github.com/vishwajeetguru/khakata-game-apk/actions/runs/50748881305). On Android 14 / SwiftShader the previous Android High implementation rendered **390 × 219**; the new first observed playable High frame renders at **627 × 352**. The camera probe returned identical coordinates in both runs. Use the native `native-ready.png` captures to compare the village at spawn; the WebView-only `village-ground.png` capture omits the GPU surface, and the NPCs in the native captures move at slightly different times. This is about **2.58× as many rendered pixels**, not 2.58× FPS. Explicitly choosing Low returned to 390 × 219; choosing High restored 627 × 352. The new High baseline is selected before the game draws. Faster hardware can reach a bounded higher resolution after stable frames, but the upper tier is not certified on a physical phone. SDR, not display HDR.

This revision adds no textures, models, media or asset pack downloads; the previously released APK is approximately 49.7 MB. The loader and built-in recovery remain available. If a smaller first download is needed, prototype an opt-in, versioned pack for deferred city detail before removing anything from the offline base. The currently deferred city-building assets account for approximately 5.16 MB of the released archive; moving them to a pack requires cache/integrity/update handling and a separate offline acceptance test. No pack is implemented by this revision.
