"""A geometry pass from the exact opening camera pose for the interactive breakdown."""

from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[1]
s = bpy.context.scene
s.frame_set(1)
pref = bpy.context.preferences.addons["cycles"].preferences
try:
    pref.compute_device_type = "OPTIX"
    pref.get_devices()
    for d in pref.devices:
        d.use = d.type == "OPTIX"
    s.cycles.device = "GPU" if any(d.use for d in pref.devices) else "CPU"
except RuntimeError:
    s.cycles.device = "CPU"
m = bpy.data.materials.new("Plaster study")
m.diffuse_color = (0.53, 0.47, 0.39, 1)
m.use_nodes = True
bs = m.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.53, 0.47, 0.39, 1)
bs.inputs["Roughness"].default_value = 0.8
for ob in s.objects:
    if ob.name.startswith("Steam /"):
        ob.hide_render = True
s.view_layers[0].material_override = m
world = bpy.data.worlds.new("Studio sky")
world.use_nodes = True
s.world = world
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.44, 0.50, 0.53, 1)
bg.inputs["Strength"].default_value = 0.72
s.render.use_compositing = False
s.cycles.samples = 48
s.render.image_settings.file_format = "JPEG"
s.render.image_settings.quality = 94
s.render.filepath = str(root / "media" / "clay.jpg")
bpy.ops.render.render(write_still=True)
