"""Typeset the portfolio plates and vertical-film overlays from the Blender stills."""

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
MEDIA = ROOT / "media"
PRESS = ROOT / "press"
CREAM = "#f2e7cb"
GOLD = "#dbab70"
MUTED = "#aabbab"
INK = "#102321"


def font(size, family="sans"):
    choices = {
        "serif": ["georgia.ttf", "LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"],
        "italic": ["georgiai.ttf", "LiberationSerif-Italic.ttf", "DejaVuSerif-Italic.ttf"],
        "mono": ["consola.ttf", "LiberationMono-Regular.ttf", "DejaVuSansMono.ttf"],
        "sans": ["bahnschrift.ttf", "LiberationSans-Regular.ttf", "DejaVuSans.ttf"],
    }[family]
    for candidate in choices:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    raise RuntimeError("A local serif, sans and monospace font are required for typesetting.")


def label(draw, xy, string, size=18, color=CREAM, space=3):
    x, y = xy
    f = font(size, "mono")
    for letter in string:
        draw.text((x, y), letter, font=f, fill=color, anchor="lt")
        x += draw.textlength(letter, font=f) + space


def stamp(d, x, y, r, color=GOLD):
    d.ellipse((x - r, y - r, x + r, y + r), outline=color, width=max(1, int(r * 0.08)))
    d.ellipse(
        (x - r * 0.72, y - r * 0.72, x + r * 0.72, y + r * 0.72),
        outline=color,
        width=max(1, int(r * 0.04)),
    )
    for k in range(8):
        a = k * math.pi / 4
        d.line(
            (
                x + math.cos(a) * r * 0.69,
                y + math.sin(a) * r * 0.69,
                x + math.cos(a) * r * 0.98,
                y + math.sin(a) * r * 0.98,
            ),
            fill=color,
            width=max(1, int(r * 0.07)),
        )
    d.polygon(
        [
            (x + r * 0.62, y - r * 0.57),
            (x + r * 0.11, y + r * 0.12),
            (x - r * 0.55, y + r * 0.53),
            (x - r * 0.09, y - r * 0.13),
        ],
        fill=color,
    )


def graded(im):
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255
    l = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    rgb = (l[:, :, None] + (rgb - l[:, :, None]) * 1.13 - 0.5) * 1.075 + 0.5
    rgb += np.maximum(0, (0.5 - l) * 2)[:, :, None] * [-0.018, 0.005, 0.019]
    rgb += np.maximum(0, (l - 0.5) * 2)[:, :, None] * [0.023, 0, -0.014]
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("uint8"))


def fade(im, mode):
    rgb = np.asarray(im, dtype=np.float32)
    h, w = rgb.shape[:2]
    xx, yy = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h))
    if mode == "cover":
        amt = 0.035 + 0.49 * (1 - xx) ** 2 + 0.68 * yy**3 + 0.19 * (1 - yy) ** 6
    else:
        amt = 0.04 + 0.56 * (1 - yy) ** 3 + 0.85 * yy**4
    alpha = np.minimum(0.89, amt)[:, :, None]
    return Image.fromarray(np.uint8(rgb * (1 - alpha) + np.array([6, 20, 20]) * alpha))


def save(im, path):
    im.convert("RGB").save(path, quality=92, optimize=True, subsampling=0)


def render():
    MEDIA.mkdir(exist_ok=True)
    PRESS.mkdir(exist_ok=True)
    mark = Image.new("RGBA", (96, 96), INK)
    stamp(ImageDraw.Draw(mark), 48, 48, 37)
    mark.save(MEDIA / "mark.png")
    f = graded(Image.open(WORK / "frames" / "0001.png"))
    water = graded(Image.open(WORK / "waterline.png"))
    dial = graded(Image.open(WORK / "dial.png"))
    save(f, MEDIA / "promenade.jpg")
    save(water, MEDIA / "waterline.jpg")
    save(dial, MEDIA / "dial.jpg")
    # A full-bleed still and a small typographic signature work even at README width.
    cover = fade(ImageOps.fit(f, (1920, 1010), centering=(0.5, 0.4)), "cover")
    d = ImageDraw.Draw(cover)
    stamp(d, 92, 79, 25)
    label(d, (139, 63), "MIXONUP   /   MOTION STUDIES", 23, CREAM, 2)
    label(d, (1585, 67), "MERIDIAN QUAY", 21, CREAM, 2)
    d.line((68, 132, 1851, 132), fill="#ac9a7f", width=1)
    d.text((62, 813), "Tideworks", font=font(206, "serif"), fill=CREAM, anchor="ls", stroke_width=0)
    d.line((79, 865, 1849, 865), fill="#ad9d81", width=1)
    d.text(
        (82, 902),
        "A harbour keeping time with the tide.",
        font=font(42, "italic"),
        fill=CREAM,
        anchor="lt",
    )
    label(d, (1434, 914), "13 SEC    /    STEREO", 22, CREAM, 2)
    save(cover, MEDIA / "cover.jpg")
    social = ImageOps.fit(cover, (1280, 640), centering=(0.5, 0.5))
    save(social, PRESS / "github-social-preview.jpg")

    # The isolated, transparent product photograph uses the same geometry as the moving shot.
    stage = Image.new("RGB", (1760, 1080), INK)
    d = ImageDraw.Draw(stage)
    for yy in range(98, 1020, 44):
        for xx in range(750, 1745, 44):
            d.point((xx, yy), fill="#6b7970")
    wheel = Image.open(WORK / "wheel-study.png").convert("RGBA")
    wheel.thumbnail((1105, 1012), Image.Resampling.LANCZOS)
    stage.paste(wheel, (680, (1080 - wheel.height) // 2), wheel)
    d = ImageDraw.Draw(stage)
    stamp(d, 78, 78, 19)
    label(d, (118, 65), "MERIDIAN INSTRUMENTS", 20, GOLD, 2)
    d.line((62, 131, 1698, 131), fill="#576a60", width=1)
    d.text((61, 346), "The tide", font=font(123, "serif"), fill=CREAM, anchor="ls")
    d.text((61, 476), "clock.", font=font(126, "italic"), fill=CREAM, anchor="ls")
    d.line((66, 548, 543, 548), fill="#677b70", width=1)
    for row, (a, b) in enumerate(
        [
            ("01", "Twin iron rims"),
            ("02", "32 brass-edged paddles"),
            ("03", "Fixed enamel dial"),
            ("04", "Rotating tide pointer"),
        ]
    ):
        yy = 599 + row * 71
        label(d, (67, yy + 7), a, 18, GOLD, 1)
        d.text((129, yy), b, font=font(32), fill=CREAM, anchor="lt")
    label(d, (67, 1000), "TIDEWORKS   /   MODEL STUDY", 18, MUTED, 2)
    save(stage, MEDIA / "mechanism.jpg")

    # Portrait poster for feeds; the wheel has a different crop from the landscape cover.
    poster = Image.new("RGB", (1080, 1350), "#efe7d5")
    d = ImageDraw.Draw(poster)
    stamp(d, 63, 59, 19, "#305550")
    label(d, (101, 47), "MIXONUP   /   MOVING IMAGE", 17, INK, 2)
    d.line((46, 99, 1034, 99), fill="#a99b80", width=2)
    d.text((39, 269), "Tideworks", font=font(157, "serif"), fill=INK, anchor="ls")
    label(d, (50, 310), "MERIDIAN QUAY", 18, INK, 2)
    label(d, (848, 310), "13 SECONDS", 17, INK, 1)
    hero = ImageOps.fit(water, (990, 806), centering=(0.57, 0.45))
    poster.paste(hero, (45, 366))
    d.text(
        (47, 1222),
        "A harbour keeping time with the tide.",
        font=font(38, "italic"),
        fill=INK,
        anchor="lt",
    )
    label(d, (49, 1299), "BLENDER   /   PROCEDURAL FILM", 15, "#4c625a", 2)
    save(poster, PRESS / "poster-4x5.jpg")

    # A restrained opening overlay for the vertical cut. Alpha leaves the film visible.
    w, h = 1080, 1920
    overlay = np.zeros((h, w, 4), dtype=np.uint8)
    yy = np.linspace(0, 1, h)
    overlay[:, :, :3] = [8, 19, 19]
    overlay[:, :, 3] = np.array(196 * (1 - yy) ** 3 + 155 * yy**4, dtype=np.uint8)[:, None]
    im = Image.fromarray(overlay)
    d = ImageDraw.Draw(im)
    stamp(d, 91, 216, 24)
    label(d, (138, 202), "MIXONUP   /   MOTION STUDIES", 22, CREAM, 2)
    d.text((65, 1450), "Tideworks", font=font(158, "serif"), fill=CREAM, anchor="ls")
    d.line((74, 1499, 987, 1499), fill=GOLD, width=2)
    label(d, (78, 1537), "MERIDIAN QUAY", 22, CREAM, 3)
    im.save(WORK / "vertical-title.png")


if __name__ == "__main__":
    render()
