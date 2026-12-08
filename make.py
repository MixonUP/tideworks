"""Run the Tideworks production steps from a clean checkout."""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "stage", choices=["all", "scene", "frames", "sound", "stills", "clay", "edition", "encode"]
)
parser.add_argument("--blender", default=shutil.which("blender") or "blender")
parser.add_argument(
    "--resume",
    action="store_true",
    help="Reuse existing PNG frames from the same scene and render settings",
)
a = parser.parse_args()
(root / "work").mkdir(exist_ok=True)
cli = [a.blender, "-b"]
saved = str(root / "scene" / "Tideworks_01.blend")
steps = {
    "scene": cli + ["--factory-startup", "--python-exit-code", "1", "-P", "src/build.py"],
    "frames": cli
    + [
        saved,
        "--python-exit-code",
        "1",
        "-P",
        "src/render.py",
        "--",
        "1",
        "312",
        "100",
        "24",
        "frames",
        "1",
    ]
    + (["--resume"] if a.resume else []),
    "sound": [sys.executable, "src/sound.py"],
    "stills": cli + [saved, "--python-exit-code", "1", "-P", "src/stills.py"],
    "clay": cli + [saved, "--python-exit-code", "1", "-P", "src/clay.py"],
    "edition": [sys.executable, "src/edition.py"],
    "encode": [sys.executable, "src/encode.py"],
}
for key in steps if a.stage == "all" else (a.stage,):
    subprocess.run(steps[key], cwd=root, check=True)
