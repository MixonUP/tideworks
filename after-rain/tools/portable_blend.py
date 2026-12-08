"""Pack the portfolio mix and normalize source paths in the portable release scene."""
import bpy, json, os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
dst=root/'delivery'/'Meridian_After_Rain.blend'
dst.parent.mkdir(exist_ok=True,parents=True)
for im in bpy.data.images:
    if im.source!='FILE':continue
    if not im.packed_file:raise RuntimeError('Unpacked image: '+im.name)
    abs_path=Path(bpy.path.abspath(im.filepath))
    if (root/'assets') in abs_path.parents:
        im.filepath='//'+abs_path.relative_to(root).as_posix()
    else:im.filepath='//textures/'+abs_path.name
seq=s.sequence_editor_create()
strip=seq.strips.new_sound('Glassworks Nocturne | public mix',str(root/'audio/Glassworks_Public_Mix.wav'),channel=1,frame_start=1)
strip.sound.pack();strip.sound.filepath='//audio/Glassworks_Public_Mix.wav'
s.render.use_sequencer=False
s.render.filepath='//renders/meridian_'
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,relative_remap=False)
bpy.ops.wm.open_mainfile(filepath=str(dst))
s=bpy.context.scene
items=[im for im in bpy.data.images if im.source=='FILE']
snd=s.sequence_editor.strips[0].sound
report=dict(images=len(items),all_images_packed=all(bool(im.packed_file) for im in items),audio_packed=bool(snd.packed_file),audio_frames=s.sequence_editor.strips[0].frame_final_duration,three_d_render=not s.render.use_sequencer,camera=s.camera.name,frames=s.frame_end-s.frame_start+1)
assert report['all_images_packed'] and report['audio_packed'] and report['frames']==1440 and report['three_d_render'] and abs(report['audio_frames']-1440)<=1,report
(root/'review'/'portable_scene.json').write_text(json.dumps(report,indent=2))
print('PORTABLE',report)
