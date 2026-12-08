# After Rain · The 4K edition

[![The waterline at Meridian Quay](media/water.jpg)](https://mixonup.github.io/tideworks/uhd/)

A minute in an original harbour, lit after a shower. Four cameras move from the wet paving to the glassworks, then follow the tide wheel's reflection and the airship beyond the observatory. [Screen the film](https://mixonup.github.io/tideworks/uhd/) · [Get the 10-bit film, editable Unreal project and production stills](https://github.com/MixonUP/tideworks/releases/tag/v3.0.0).

## From scanned stone to a puddle

The earlier USD transfer carried the paving mesh, colour, roughness and normal map into Unreal. The wet topcoat from the Blender shader was lost during that transfer. This edition assigns a native Unreal Clear Coat material directly to the promenade through a USD render-context binding. Stone height controls the wetness of the joints, while a separate standing water surface intersects the measured relief.

The stone uses original 8192 × 8192 colour, displacement, roughness and normal scans. The workshop façades, lamps, barrels, sculpture and masonry use original 4K scan maps. The project includes their individual source URLs, MD5 values and pixel dimensions in `Content/AfterRainSource/scans.json`. [Surface library](https://polyhaven.com/a/cobblestone_floor_04) · [Poly Haven CC0 license](https://polyhaven.com/license).

The canal uses Single Layer Water, two differently scaled moving tangent-normal fields and hardware Lumen reflections. The patina on brass, copper and cast iron is evaluated in object space so the grain follows the turning wheel. Separate workshop glass materials emit through selected panes of the scanned window atlas.

## Four camera moves

| Shot | Begins | View |
| --- | --- | --- |
| The rain tracks | 00:00 | The low camera advances over the irregular standing water |
| Under the glass | 00:12 | Posts and workshop windows pass at walking height |
| The waterline | 00:26 | A low canal move holds the wheel above its reflection |
| The last crossing | 00:45 | A rising camera reveals the airship against the cloud front |

The nearest measured paving clearance is 30 cm. The canal camera stays at least 65 cm above the water plane. All 1,440 camera poses were checked against the shared harbour geometry.

## Volume and compositing

An authored 8K environment map combines a photographed sky with a seeded 3D cloud field, integrated along 24 samples per viewing ray. The same panorama lights the city and supplies the reflected sky. Native volumetric fog and seventeen local mist volumes separate the banks. Additional drifting steam and low canal mist are composited with the surface distance from Movie Render Queue.

Movie Render Queue produces matched 3840 × 2160 EXRs at 24 fps with eight temporal samples per output frame. The half-float beauty retains Unreal's tone curve. The auxiliary pass is full float. Its green channel records radial distance in centimetres, which clips the procedural volume at the first visible surface. The finish then adds two scales of optical scatter and grades the picture in linear light. The release includes the original EXR pair for the waterline still.

The public 4K screening copy is H.264. The 10-bit HEVC download preserves more of the low-contrast ripples and the gradients over the harbour. The soundtrack is the original *Glassworks Nocturne*, with footsteps and harbour water. [Piano performance and sample credits](../after-rain/piano_credits.json).

## Run the scene

Extract the Unreal project from the release. Double-click `AfterRain.uproject` in UE 5.8.4, or run the supplied PowerShell entry point on Windows.

```powershell
./RenderQuay.ps1 -Jobs Build,Setts,Water
./RenderQuay.ps1 -Jobs Film
```

Open `/Game/MeridianAfterRain/Cinema/LS_AfterRain` to edit the cameras, cuts and audio. The archive includes the native material builders, weather authoring scripts and depth-aware compositor. [Native build](checks/native-build.json) · [Source archive audit](checks/source-archive.json) · [Matched paving comparison](checks/wet-dry.json) · [Final frame and audio checks](checks/film.json).
