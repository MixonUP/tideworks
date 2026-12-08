import bpy, sys, os, time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:]
out=root/args[0];out.mkdir(parents=True,exist_ok=True)
s.render.resolution_percentage=int(args[1]);s.cycles.samples=int(args[2])
prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX';prefs.get_devices()
for d in prefs.devices:d.use=d.type=='OPTIX'
assert any(d.use for d in prefs.devices),[(d.name,d.type) for d in prefs.devices]
s.cycles.device='GPU';s.render.use_persistent_data=True
if os.environ.get('TIDE_GPU_DENOISE')=='1':s.cycles.denoising_use_gpu=True
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
frames=[int(x) for x in args[3].split(',')] if ',' in args[3] else range(int(args[3]),int(args[4])+1)
for f in frames:
    p=out/f'{f:04d}.jpg'
    if p.exists() and p.stat().st_size>10000:continue
    tmp=p.with_name(p.stem+'.partial.jpg')
    s.frame_set(f);s.render.filepath=str(tmp)
    t=time.perf_counter();bpy.ops.render.render(write_still=True);tmp.replace(p)
    print(f'FRAME {f} {time.perf_counter()-t:.2f}s',flush=True)
