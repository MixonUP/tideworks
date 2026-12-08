"""Batch render a frame range. blender -b scene/Tideworks_01.blend -P src/render.py -- 1 312 100 24"""

import sys
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
args = sys.argv[sys.argv.index("--") + 1 :]
start, end, percent, spp = map(int, args[:4])
dest = root / "work" / (args[4] if len(args) > 4 else "frames")
dest.mkdir(exist_ok=True, parents=True)
s = bpy.context.scene
pref = bpy.context.preferences.addons["cycles"].preferences
try:
    pref.compute_device_type = "OPTIX"
    pref.get_devices()
    for dev in pref.devices:
        dev.use = dev.type == "OPTIX"
    s.cycles.device = "GPU" if any(dev.use for dev in pref.devices) else "CPU"
except RuntimeError:
    s.cycles.device = "CPU"
print("Devices", [(d.name, d.type, d.use) for d in pref.devices], flush=True)
s.render.resolution_percentage = percent
s.cycles.samples = spp
for f in range(start, end + 1, int(args[5]) if len(args) > 5 else 1):
    p = dest / ("%04d.png" % f)
    if "--resume" in args and p.is_file():
        continue
    temp = p.with_name(p.stem + ".partial.png")
    s.frame_set(f)
    s.render.filepath = str(temp)
    bpy.ops.render.render(write_still=True)
    temp.replace(p)
    print("FRAME", f, flush=True)
