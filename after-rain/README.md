# Building After Rain

The [release scene](https://github.com/MixonUP/tideworks/releases/download/v2.0.0/Meridian_After_Rain.blend) opens directly in Blender 5.3 with its 40 source images and public stereo soundtrack packed. Start playback at frame 1. The render camera changes at frames 457 and 937.

## Rebuild the environment

Run from the root of the repository. Blender uses its bundled Python. The three standalone Python audio and acquisition scripts use NumPy, SciPy, Requests and FFmpeg.

```sh
python -m pip install numpy scipy requests
python after-rain/tools/fetch.py
blender -b scene/Tideworks_01.blend --python-exit-code 1 -P after-rain/tools/build.py
blender -b after-rain/Meridian_After_Rain.blend --python-exit-code 1 -P after-rain/tools/probe.py
```

The build retains the original project’s instrument. It constructs a new arcade, bridge, paving, time observatory, skiff and aerial post, imports the modular brickwork and sets the three cameras. The scene and its per-frame camera data are written under `after-rain/`.

For a full-resolution preview frame on an OptiX-capable GPU, run the following command. The first pair of numbers gives the resolution percentage and Cycles sample count. The final arguments set the inclusive frame range.

```sh
blender -b after-rain/Meridian_After_Rain.blend -P after-rain/tools/render.py -- proof 100 24 615 615
```

## Source sound

```sh
python after-rain/tools/ambience.py
python after-rain/tools/ferry_nocturne.py
python after-rain/tools/public_mix.py
blender -b after-rain/Meridian_After_Rain.blend -P after-rain/tools/portable_blend.py
```

The sampler downloads only the notes needed for the score from a pinned Git revision, verifies each sample and writes an editable MIDI file. The public mix places 24 bars of piano over footsteps and harbour water. [Instrument and license credits](piano_credits.json)

## Unreal Engine

The [Unreal 5.8.4 project](https://github.com/MixonUP/tideworks/releases/download/v2.1.0/AfterRain-Unreal5.8.4.zip) builds the native map, materials, lights, three-camera Level Sequence and stereo soundtrack from the included OpenUSD stage. Open `AfterRain.uproject` or run `./BuildAfterRain.ps1 -Proof` in PowerShell on Windows to build the map and render the waterline still. Run `./BuildAfterRain.ps1 -Film` to render all 1,440 frames.

The [Unreal edition](https://mixonup.github.io/tideworks/#unreal) was rendered on an RTX 4090 at 1920 × 1080 with Lumen hardware ray tracing, Virtual Shadow Maps and Single Layer Water. Four temporal samples per output frame resolved the wheel in motion. The complete export decodes to 1,440 moving frames and 60 seconds of stereo audio. [Native level and sequence](checks/unreal_build.json) · [Movie verification](checks/unreal_film.json) · [Cut verification](checks/unreal_picture.json).

The stage uses metres, Z-up and 24 time codes per second. It contains 1,194 mesh prims. The portable scene check resolves all 34 external asset dependencies. A separate comparison checks the world position, optical axis and lens-to-sensor ratio of the USD camera against Blender at each of the 1,440 frames. [Stage receipt](checks/stage_check.json) · [Camera comparison](checks/usd_optics.json)

## Geometry checks

The camera check tests eight rays around each of the 1,440 camera positions against the scene, with moving geometry refreshed every eight frames. It also checks the visible walking surface directly below the pedestrian camera. The rotor test walks connected components and measures signed volume. The one open component is the flat dial pointer. [Camera and rotor results](checks/camera_and_rotor_check.json) · [Packed scene results](checks/portable_scene.json)

The final MP4 decodes to 1,440 distinct adjacent frames. The two largest picture changes occur at the two intended cuts. The stereo track measures −16.0 LUFS across the minute. [Picture continuity](checks/visual_continuity.json) · [Film master](checks/portfolio_master.json) · [Portrait master](checks/portrait_master.json)

## Image credits

The [interactive paving comparison](https://mixonup.github.io/tideworks/#rain-title) uses the same camera at frame 165, light rig, sampled texture, geometry and render seed. The dry pass hides the standing water and restores dry stone colour and roughness. [Comparison script](tools/paving_comparison.py)

The workshops use Poly Haven’s modular factory façade, street lamp, barrel and bronze whale assets. The paving, brick and tidal masonry use its surface scans. The sky is Kloppenheim 06 Pure Sky. The manifest includes the source pages, CC0 status and published file hashes for the production downloads, including the alternate sky and props tried during development. [Poly Haven](https://polyhaven.com/) · [Provenance manifest](provenance.json)
