# Tideworks · After Rain

[![After Rain. A harbour film by MixonUP.](media/after-rain/cover.jpg)](https://mixonup.github.io/tideworks/)

**One minute on Meridian Quay after the rain.** A covered walk opens onto a canal where a brass tide wheel turns above its reflection. Beyond the bridge, the last aerial post of the evening crosses the observatory.

**[Watch the 4K Unreal film ↗](https://mixonup.github.io/tideworks/uhd/)** · [Screen the original Cycles film](https://mixonup.github.io/tideworks/) · [Download the film](https://github.com/MixonUP/tideworks/releases/download/v2.0.0/Tideworks-After-Rain.mp4) · [Open the Blender scene](https://github.com/MixonUP/tideworks/releases/download/v2.0.0/Meridian_After_Rain.blend) · [Production release](https://github.com/MixonUP/tideworks/releases/tag/v2.0.0)

## The 4K edition

[![After Rain in native 4K. The tide wheel casts broken amber and green reflections on the canal.](uhd/media/water.jpg)](https://mixonup.github.io/tideworks/uhd/)

A new low opening shot, scanned 8K paving, window light in the canal and a procedural cloud front. Four cameras follow the quay across 1,440 native 4K frames in Unreal Engine 5.8.4. [Watch the 4K film](https://mixonup.github.io/tideworks/uhd/) · [Download the 10-bit master and Unreal project](https://github.com/MixonUP/tideworks/releases/tag/v3.0.0) · [Read the production notes](uhd/README.md).

## Three views of the same harbour

| The glassworks arcade · 00:07 | The tide observatory · 00:59 |
| --- | --- |
| [![Lanterns and wet paving under the iron and glass canopy](media/after-rain/arcade.jpg)](media/after-rain/arcade.jpg) | [![The airship crossing beside the transit rings](media/after-rain/observatory.jpg)](media/after-rain/observatory.jpg) |

**1920 × 1080 · 24 fps · 1,440 frames · Blender Cycles.** All three shots run on one timeline. The first takes the pedestrian route along the glassworks, the second moves at water level, and the final camera rises above the quay.

## Making the reflections

<a href="https://mixonup.github.io/tideworks/"><picture><source media="(prefers-reduced-motion: reduce)" srcset="media/after-rain/canal.jpg"><img src="media/after-rain/reflections.webp" width="768" alt="Six seconds at water level. The wheel turns as the workshop windows break into ripples."></picture></a>

The paving combines a scanned cobblestone surface with a continuous height field. Shallow depressions fill to one water level. A separate canal surface uses a water IOR of 1.333 and fine directional ripples. The opposite bank, lamps and HDR sky appear in both surfaces at different scales.

The wheel and its moving pointer sit on a common axle. We checked the orientation of its 286 closed parts and probed every camera pose for clearance. The closest point on the walking camera path lies 1.46 metres above the paving. [Production checks and asset credits](after-rain/README.md)

## Sound and source

The public film features **Glassworks Nocturne**, an original 24-bar piano piece performed with Alexander Holm’s sampled Yamaha C5. Footsteps follow the arcade, and water takes their place as the camera enters the canal. [Piano MIDI](media/after-rain/Glassworks_Nocturne.mid) · [Sampler credit](https://sfzinstruments.github.io/pianos/salamander/)

| Download | Inside |
| --- | --- |
| [Editable Blender scene](https://github.com/MixonUP/tideworks/releases/download/v2.0.0/Meridian_After_Rain.blend) | Geometry, packed textures, lights, three cameras and the full timeline |
| [Unreal Engine 5.8 project](https://github.com/MixonUP/tideworks/releases/download/v2.1.0/AfterRain-Unreal5.8.4.zip) | OpenUSD stage, editor build script, native water and Sequencer setup |
| [Portfolio press kit](https://github.com/MixonUP/tideworks/releases/download/v2.0.0/AfterRain-Press.zip) | Two 4K stills, a 4∶5 poster, a 9∶16 excerpt and publication copy |
| [Production scripts](after-rain/README.md) | Scene generation, surface acquisition, sound and final camera checks |

## The Unreal Engine edition

[![The brass tide wheel and brick quay in daylight, rendered in Unreal Engine](media/after-rain/unreal.jpg)](https://mixonup.github.io/tideworks/#unreal)

The same three cameras follow Meridian Quay in daylight. A photographed sky lights the workshops. Hardware Lumen traces the quay and its tide wheel across a Single Layer Water surface. The native 60-second film includes the original score and harbour ambience. [Watch the Unreal edition](https://mixonup.github.io/tideworks/#unreal) · [Download the movie and project](https://github.com/MixonUP/tideworks/releases/tag/v2.1.0).

The [first edition](https://mixonup.github.io/tideworks/first-edition.html) is the original thirteen-second approach to the instrument. The idea of a code-built city walk was inspired by [Magepunk City Walk](https://github.com/awesomeguy2323/magepunk-city-walk).
