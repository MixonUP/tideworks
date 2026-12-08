"""Render the same camera twice to show the optical contribution of rain on the paving."""
from pathlib import Path
import sys
import bpy

scene = bpy.context.scene
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
folder = Path(args[0]) if args else Path(__file__).resolve().parents[1] / 'review' / 'paving'
folder.mkdir(exist_ok=True, parents=True)
scene.frame_set(165)
scene.render.resolution_percentage = 80
scene.render.use_sequencer = False
scene.render.use_persistent_data = True
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.seed = 318
scene.render.image_settings.file_format = 'PNG'

def capture(name):
    scene.render.filepath = str((folder / (name + '.png')).resolve())
    bpy.ops.render.render(write_still=True)

capture('after-rain')
bpy.data.objects['Rain | continuous standing level'].hide_render = True
material = bpy.data.materials['Rain-polished porphyry']
nodes = material.node_tree.nodes
shader = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
shader.inputs['Coat Weight'].default_value = 0.0
roughness = shader.inputs['Roughness'].links[0].from_node
roughness.inputs['To Min'].default_value = 0.37
roughness.inputs['To Max'].default_value = 0.83
color_tint = shader.inputs['Base Color'].links[0].from_node
color_tint.inputs[2].default_value = (0.83, 0.81, 0.76, 1)
capture('dry-stone')
