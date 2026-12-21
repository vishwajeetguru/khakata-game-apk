# Android single-stick HUD QA

The Android candidate has a left Move joystick and right-side world drag for camera look. The drag begins only on the game surface, not on a button; mute, map, settings, riding and photo dialogs keep ownership of their own touches. Punch, Block, Jump, Actions and Face View have separate, accessible icon buttons. Map is on the far right and Photo has its own placement. Settings → Controls → Customize mobile controls supports On foot, Driving and Eagle previews, draggable controls, size, opacity, visibility, reset and save. Existing layout customizations migrate; unrelated game saves are unchanged.

[Android 14 run and screenshot artifacts](https://github.com/vishwajeetguru/khakata-game-apk/actions/runs/50747673844). This is an emulator candidate and does not replace the public V66 APK.

## Vehicle coverage

- The camera sweep found distinct first- and third-person views for **20 parked instances** across motorcycles, scooters and bicycles, including hill parking variants. This proves camera state in diagnostic mounts, not 20 complete road trips.
- Actual touch reached the seat chooser and seated the player on the village bus, both tractors, and the Mahadev taxi. The two camera angles differed in each. Those checks did not certify stop-and-exit for all four.
- Auto driver, auto passenger, horse and five of the prompted city-vehicle fixtures produced distinct camera perspectives. Seven remaining city attempts did not enter a controllable vehicle under the fixture; they remain unverified, not passed.
- Motorcycle Get out worked when stopped. Boat entry reached the boat pilot; an initial contextual HUD probe exposed a separate bug. The next candidate corrected detection and is retesting Return to ghat. Train is observed world traffic, not a boardable vehicle.

The emulator verified Move and world-camera swipe at the same time, touch cancellation, Map immediately after a swipe, Photos opening/closing, and saving a resized Move control. It does not measure phone GPU, battery or thermal performance.
