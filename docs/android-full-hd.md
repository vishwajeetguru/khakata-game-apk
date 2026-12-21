# Full HD Android graphics mode

**Pause → Graphics & camera → Preset quality → Full HD 1080p** selects a fixed 1920 × 1080 SDR scene target and canvas drawing buffer. Display fit preserves the 16:9 scene ratio. Normal High remains available for less GPU load. The selection is saved in the app. Emergency WebGL recovery can disable the mode and use the smaller target. No new model or texture archive is required.

[Android 14 emulator verification and original PNGs](https://github.com/vishwajeetguru/khakata-game-apk/actions/runs/50755322180): before was 627 × 352 at the village gate; after was 1920 × 1080 in both scene target and canvas at identical camera coordinates, with a 1920 × 1080 native screen capture. Moving the test character to Akola kept the same measured Full HD target. High → Full HD → High → Full HD switching passed. The screen capture came from Android, not a CSS resize or an upscaled PNG.

Full HD enables additional terrain and asphalt material detail. It does not change the source character, foliage, architecture or vehicle meshes into photorealistic assets. This is not HDR or a phone FPS test. Public release and browser source are unchanged.
