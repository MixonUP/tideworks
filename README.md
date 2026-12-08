# Tideworks

[![Tideworks. A harbour keeping time with the tide.](media/cover.jpg)](https://mixonup.github.io/tideworks/)

**A 13-second walk through Meridian Quay, a fictional harbour that measures the tide with a wheel.** The camera follows the wet promenade past enamel lamps, a moored launch and a row of brick workshops. As you approach the instrument, its paddles turn beneath a stationary scale. Listen for the bell across the water.

**[Watch the film with sound ↗](https://mixonup.github.io/tideworks/)** · [Download MP4](https://raw.githubusercontent.com/MixonUP/tideworks/main/media/tideworks.mp4) · [Open the Blender scene](https://raw.githubusercontent.com/MixonUP/tideworks/main/scene/Tideworks_01.blend) · [Film edition](https://github.com/MixonUP/tideworks/releases/tag/v1.0.0)

## The walk

[![Animated preview of the approach to the tide clock. Select to watch with sound.](media/walk.webp)](https://mixonup.github.io/tideworks/)

One continuous camera move, **312 frames at 24 fps**, rendered in Blender Cycles at **1920 × 1080**. A 26 mm lens travels about 14.5 metres. The rise and fall of the camera shares its 1.67 Hz cadence with the boot strikes in the stereo mix.

## The mechanism

![Studio view of the Meridian tide clock and its fixed and moving parts.](media/mechanism.jpg)

The wheel has two patinated rims, 32 paddles and a separate front bearing. The enamel dial stays fixed while the pointer turns with the axle. Open collection `03 · Meridian wheel` in Blender and scrub the timeline to see which pieces move together.

<table>
<tr>
<td width="55%"><a href="media/waterline.jpg"><img src="media/waterline.jpg" alt="The lock seen from just above the water"></a></td>
<td width="45%"><a href="media/dial.jpg"><img src="media/dial.jpg" alt="The enamel dial and rotating brass needle"></a></td>
</tr>
<tr><td>The lock from the waterline</td><td>The dial from the bearing</td></tr>
</table>

## Inside the build

[Compare the opening clay pass with the finished frame in the interactive breakdown.](https://mixonup.github.io/tideworks/#breakdown-title)

| What you see or hear | How it was made |
| --- | --- |
| Weathered stone, copper and water | Procedural noise, roughness and bump shaders. The water uses a slowly changing noise field. |
| Promenade and workshops | Seeded bevelled setts, arched fanlights, brick courses, roof seams and individual ivy leaves. |
| Sky and pressure vent | A directional sky shader places the sun and cloud bands. A bounded scattering volume carries drifting steam. |
| Footsteps, lock gate and bells | Filtered noise, decaying resonances, stereo placement and short echoes. [Hear the isolated mix.](media/tideworks-sound.wav) |

## Rebuild

The [editable scene](scene/Tideworks_01.blend) opens in **Blender 5.3**. The production scripts use Blender's bundled Python for scene generation and a separate Python environment for sound and publishing assets. Install **FFmpeg and FFprobe** on your PATH for encoding.

```sh
python -m pip install -r requirements.txt
python make.py all --blender blender
```

Set `--blender` to the executable path if needed. To render a quick diagnostic instead of rebuilding the entire film, run this from the checkout.

```sh
blender -b scene/Tideworks_01.blend --python-exit-code 1 -P src/render.py -- 156 156 50 12 proof
```

The diagnostic lands in `work/proof/0156.png`. To continue an interrupted full render from its last completed frame, run `python make.py frames --resume` with the same scene and settings.

We rebuilt the scene from a clean directory and rendered the full-resolution opening frame again on the same RTX 4090. Of 6,220,800 RGB channel values, 234 differed by one level on the 8-bit scale. The saved scene contains 145 objects and has no external image dependencies.

| File | Purpose |
| --- | --- |
| [build.py](src/build.py) | Generates the city, wheel, camera and atmospheric composite. |
| [render.py](src/render.py) | Renders stills or frame ranges with local OptiX when available. |
| [sound.py](src/sound.py) | Synthesizes the 48 kHz stereo soundtrack. |
| [stills.py](src/stills.py) | Photographs the waterline, dial and isolated mechanism. |
| [edition.py](src/edition.py) · [encode.py](src/encode.py) | Typesets the plates and assembles the landscape film, portrait edit and animated preview. |

## Press

[Download the complete press kit](https://github.com/MixonUP/tideworks/releases/download/v1.0.0/tideworks-press-kit.zip) · [Portrait cut · 9∶16](press/tideworks-vertical.mp4) · [Poster · 4∶5](press/poster-4x5.jpg) · [Publishing notes](press/README.md)

Built for **MixonUP** with Blender, Python, FFmpeg and OpenAI Codex. The idea of a code-built walking film was inspired by [Magepunk City Walk](https://github.com/awesomeguy2323/magepunk-city-walk). Meridian Quay, its models, animation, sound and graphic edition were created for this project.
