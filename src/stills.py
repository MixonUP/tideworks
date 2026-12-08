"""Portfolio photography of the actual scene. Run on a fresh instance of the saved blend."""

from pathlib import Path
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
(root / "work").mkdir(exist_ok=True)
s = bpy.context.scene
pref = bpy.context.preferences.addons["cycles"].preferences
try:
    pref.compute_device_type = "OPTIX"
    pref.get_devices()
    for d in pref.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device = "GPU" if any(d.use for d in pref.devices) else "CPU"
except RuntimeError:
    s.cycles.device = "CPU"
s.cycles.samples = 64
s.frame_set(215)
cam = s.camera
cam.animation_data_clear()


def photograph(name, xyz, target, lens, w, h, focus=0):
    cam.location = xyz
    cam.rotation_euler = (Vector(target) - Vector(xyz)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.use_dof = bool(focus)
    if focus:
        cam.data.dof.focus_distance = (Vector(target) - Vector(xyz)).length
        cam.data.dof.aperture_fstop = focus
    s.render.resolution_x = w
    s.render.resolution_y = h
    s.render.filepath = str(root / "work" / (name + ".png"))
    bpy.ops.render.render(write_still=True)


photograph("dial", (5.20, 7.47, 3.98), (3.50, 10.96, 2.84), 62, 1620, 1080, 4)
photograph("waterline", (1.55, -4.75, -0.10), (4.1, 13.4, 3.50), 31, 1920, 1080, 8)
for col in s.collection.children:
    col.hide_render = not col.name.startswith(("03", "07"))
# Additional softboxes give the relief and brightwork different reflections in the studio.
for name, loc, colour, power, sz in [
    ("Gallery key", (-3, 6, 9), (1, 0.75, 0.48), 2900, 5),
    ("Gallery rim", (8, 16, 6), (0.48, 0.82, 1), 4100, 4),
    ("Face softbox", (7, 1, 7), (0.86, 0.95, 1), 1650, 7),
]:
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = colour
    data.size = sz
    ob = bpy.data.objects.new(name, data)
    s.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (
        (Vector((3.55, 12.4, 2.88)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    )
s.render.use_compositing = False
s.render.film_transparent = True
s.render.image_settings.color_mode = "RGBA"
cam.data.type = "ORTHO"
cam.data.ortho_scale = 12.40
photograph("wheel-study", (12.4, -5.7, 7.1), (3.55, 12.35, 3.08), 50, 1420, 1260)
