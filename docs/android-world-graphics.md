# Android High world detail

The Android High (SDR) build adds grass/soil variation, near-distance asphalt aggregate, warmer daylight with cooler shaded faces, a soft player contact shadow and a procedural sky gradient with cloud wisps. The grass and road work reuse existing textures. The sky and shadow do not require new asset downloads. Low and graphics recovery retain the original lighting and materials.

[Emulator A/B run](https://github.com/vishwajeetguru/khakata-game-apk/actions/runs/50753697557): both diagnostic apps rendered at 627×352 on Android 14 / SwiftShader. Native screenshots at the village gate and Akola used identical camera coordinates in each pair. Both scenes continued drawing. Low switched detail off and measured 390×219; switching back to High restored detail and 627×352. Reference files: `village-detail.png` and `city-detail.png` inside the before and high artifacts. Moving NPCs can differ between shots.

This pass only adapts the pinned Android game pixels/materials; it does not add HDR, change browser game source, publish a new APK, or establish physical-phone FPS and thermal performance.
