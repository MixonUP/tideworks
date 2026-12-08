"""Assemble the film, portrait edit and animated GitHub preview using FFmpeg."""

import json
import subprocess
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
MEDIA = ROOT / "media"
PRESS = ROOT / "press"
GRADE = (
    "eq=contrast=1.075:saturation=1.13,colorbalance=rs=-0.018:gs=0.005:bs=0.019:rh=0.023:bh=-0.014"
)
VIDEO = [
    "-c:v",
    "libx264",
    "-preset",
    "slow",
    "-crf",
    "17",
    "-pix_fmt",
    "yuv420p",
    "-color_primaries",
    "bt709",
    "-colorspace",
    "bt709",
    "-color_trc",
    "bt709",
    "-threads",
    "5",
    "-movflags",
    "+faststart",
]


def ff(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def verify(path, dimensions):
    proc = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
        check=True,
        capture_output=True,
    )
    streams = json.loads(proc.stdout)["streams"]
    video = next(s for s in streams if s["codec_type"] == "video")
    audio = next(s for s in streams if s["codec_type"] == "audio")
    assert (video["width"], video["height"]) == dimensions
    assert int(video["nb_frames"]) == 312 and video["avg_frame_rate"] == "24/1"
    assert abs(float(video["duration"]) - 13) < 0.001 and abs(float(audio["duration"]) - 13) < 0.03
    assert audio["channels"] == 2 and audio["sample_rate"] == "48000"
    print(path.name, dimensions, video["nb_frames"], audio["codec_name"], flush=True)


def render():
    master = MEDIA / "tideworks.mp4"
    portrait = PRESS / "tideworks-vertical.mp4"
    missing = [i for i in range(1, 313) if not (WORK / "frames" / f"{i:04d}.png").is_file()]
    if missing:
        raise SystemExit(
            f"Render is incomplete. Missing {len(missing)} frame(s), starting with {missing[0]}."
        )
    ff(
        "-framerate",
        "24",
        "-start_number",
        "1",
        "-i",
        WORK / "frames" / "%04d.png",
        "-i",
        MEDIA / "tideworks-sound.wav",
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-vf",
        GRADE + ",scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        *VIDEO,
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-t",
        "13",
        master,
    )
    verify(master, (1920, 1080))
    # Follow the clock across the frame. The opening typography dissolves into clean footage.
    fc = (
        "[0:v]crop=608:1080:x='754+36*t/13':y=0,scale=1080:1920:flags=lanczos,setsar=1[film];"
        "[1:v]format=rgba,fade=t=out:st=2.3:d=0.65:alpha=1[title];"
        "[film][title]overlay=shortest=1:format=auto,format=yuv420p[v]"
    )
    ff(
        "-i",
        master,
        "-framerate",
        "24",
        "-loop",
        "1",
        "-i",
        WORK / "vertical-title.png",
        "-filter_complex",
        fc,
        "-map",
        "[v]",
        "-map",
        "0:a",
        *VIDEO,
        "-c:a",
        "copy",
        "-t",
        "13",
        portrait,
    )
    verify(portrait, (1080, 1920))
    ff(
        "-i",
        master,
        "-an",
        "-filter_complex",
        "[0:v]fps=10,scale=720:-2:flags=lanczos,split[a][b];"
        "[a]trim=start=0.5,setpts=PTS-STARTPTS[body];"
        "[b]trim=end=0.5,setpts=PTS-STARTPTS[head];"
        "[body][head]xfade=transition=fade:duration=0.5:offset=12.0[v]",
        "-map",
        "[v]",
        "-c:v",
        "libwebp_anim",
        "-quality",
        "70",
        "-compression_level",
        "3",
        "-loop",
        "0",
        MEDIA / "walk.webp",
    )
    assets = [
        master,
        portrait,
        PRESS / "poster-4x5.jpg",
        PRESS / "github-social-preview.jpg",
        PRESS / "README.md",
        MEDIA / "cover.jpg",
        MEDIA / "mechanism.jpg",
        MEDIA / "waterline.jpg",
        MEDIA / "dial.jpg",
    ]
    with ZipFile(WORK / "tideworks-press-kit.zip", "w") as archive:
        for asset in assets:
            archive.write(asset, asset.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    render()
