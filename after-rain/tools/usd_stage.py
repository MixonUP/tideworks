"""Export a portable, Z-up OpenUSD stage and bake the camera/actor motion separately."""
import bpy, json, math, hashlib, re
from pathlib import Path
import numpy as np
from pxr import Usd, UsdGeom, UsdLux, Sdf, UsdUtils, Gf
from mathutils import Matrix, Vector
root=Path(__file__).resolve().parents[1]
folder=root/'Unreal'/'Content'/'AfterRainSource'
texdir=folder/'textures';texdir.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.frame_set(1)
def safe(name):return re.sub(r'[^a-zA-Z0-9._-]+','_',name).strip('_')
usdfile=folder/'AfterRain.usdc'
# Disambiguate identically named diffuse/height files from different scan libraries.
for im in bpy.data.images:
    if im.source!='FILE' or not im.packed_file:continue
    data=im.packed_file.data
    ext={'JPEG':'.jpg','PNG':'.png','HDR':'.hdr','OPEN_EXR':'.exr'}.get(im.file_format,Path(im.filepath).suffix)
    filename=safe(Path(im.filepath).stem)[:55]+'_'+hashlib.sha256(data).hexdigest()[:10]+ext
    dst=texdir/filename
    if not dst.exists():dst.write_bytes(data)
    im.unpack(method='REMOVE');im.filepath=str(dst)
# Export UVs explicitly for procedural box-projected masonry.
scan_kinds={'Quay | intertidal masonry':('mossy_stone_wall',3.8),'Masons yard | brick':('castle_brick_02_red',3.0),'Rain-polished porphyry':('cobblestone_floor_04',2.95)}
for o in s.objects:
    if o.type!='MESH' or not o.data.materials:continue
    m=o.data.materials[0]
    if not m or m.name not in scan_kinds or o.data.uv_layers:continue
    d=o.data; layer=d.uv_layers.new(name='Metres')
    scale=scan_kinds[m.name][1]
    uv=np.empty((len(d.loops),2),np.float32)
    for f in d.polygons:
        axis=max(range(3),key=lambda a:abs(f.normal[a]))
        axes=[j for j in range(3) if j!=axis]
        for j in f.loop_indices:
            p=d.vertices[d.loops[j].vertex_index].co
            uv[j]=(p[axes[0]]/scale,p[axes[1]]/scale)
    layer.data.foreach_set('uv',uv.ravel())
# USD Preview Surface accepts directly connected textures. Preserve the existing UVs and measured roughness.
for name,(scan,meters) in scan_kinds.items():
    m=bpy.data.materials.get(name);nt=m.node_tree;p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    images={n.image.name.split('.')[0]:n.image for n in nt.nodes if n.type=='TEX_IMAGE'}
    for socket in ('Base Color','Normal','Roughness'):
        for link in list(p.inputs[socket].links):nt.links.remove(link)
    for key,socket in [('color','Base Color'),('normal','Normal'),('roughness','Roughness')]:
        im=images.get(key)
        if not im:
            path=root/'assets'/scan/(key+'.jpg');data=path.read_bytes()
            fname=key+'_'+hashlib.sha256(data).hexdigest()[:10]+'.jpg';(texdir/fname).write_bytes(data);im=bpy.data.images.load(str(texdir/fname),check_existing=True)
        if key!='color':im.colorspace_settings.name='Non-Color'
        n=nt.nodes.new('ShaderNodeTexImage');n.image=im
        if key=='normal':
            no=nt.nodes.new('ShaderNodeNormalMap');nt.links.new(n.outputs[0],no.inputs['Color']);nt.links.new(no.outputs[0],p.inputs[socket])
        else:nt.links.new(n.outputs[0],p.inputs[socket])
# Give all evaluated curves and type actual polygonal bevels for the USD mesh importer.
dep=bpy.context.evaluated_depsgraph_get()
for o in list(s.objects):
    if o.type not in ('CURVE','FONT'):continue
    name=o.name;data=bpy.data.meshes.new_from_object(o.evaluated_get(dep),depsgraph=dep)
    parent=o.parent;mat=o.matrix_basis.copy();coll=o.users_collection[0]
    o.name='Source_'+name
    n=bpy.data.objects.new(name,data);coll.objects.link(n);n.parent=parent;n.matrix_basis=mat
    bpy.data.objects.remove(o,do_unlink=True)
move={}
for o in s.objects:
    if o.type=='CAMERA' and o.name=='Walking camera':continue
    if o.name.startswith(('Aerial post | outbound crossing','01 | Meridian rotor','Shipwright | moored skiff')):move[o.name]=o
cameras=[m.camera for m in sorted(s.timeline_markers,key=lambda m:m.frame)]
for i,o in enumerate([*move.values(),*cameras]):o['transfer_id']='motion_'+str(i)
bpy.ops.wm.usd_export(filepath=str(usdfile),export_animation=False,export_textures_mode='KEEP',relative_paths=True,export_custom_properties=True,allow_unicode=False,use_instancing=False,xform_op_mode='MAT',export_subdivision='TESSELLATE',root_prim_path='/Meridian',export_hair=False)
stage=Usd.Stage.Open(str(usdfile))
stage.SetStartTimeCode(1);stage.SetEndTimeCode(1440);stage.SetTimeCodesPerSecond(24);stage.SetFramesPerSecond(24)
index={}
for prim in stage.Traverse():
    for attr in prim.GetAuthoredAttributes():
        if attr.GetName().endswith(':transfer_id'):index[attr.Get()]=prim
if len(index)!=len(move)+len(cameras):raise ValueError(('Missing motion roots',list(index)))
def setmatrix(prim,mat,frame):
    xf=UsdGeom.Xformable(prim)
    ops=xf.GetOrderedXformOps()
    if not ops or ops[0].GetOpType()!=UsdGeom.XformOp.TypeTransform:
        xf.ClearXformOpOrder()
        op=xf.MakeMatrixXform()
    else:op=ops[0]
    op.Set(Gf.Matrix4d(*np.asarray(mat.transposed()).ravel().tolist()),frame)
posekeys=json.loads((root/'camera.json').read_text())
from mathutils import Euler
for rec in posekeys:
    i=0 if rec['frame']<=456 else (1 if rec['frame']<=936 else 2)
    key=cameras[i]['transfer_id'];mat=Matrix.Translation(rec['position'])@Euler(rec['euler_xyz']).to_matrix().to_4x4()
    setmatrix(index[key],mat,rec['frame'])
for f in list(range(1,1441,6))+[1440]:
    s.frame_set(f)
    for key,ob in move.items():setmatrix(index[ob['transfer_id']],ob.matrix_basis.copy(),f)
# The dome image is portable even for clients that do not translate Blender's mapping shader.
domes=[UsdLux.DomeLight(p) for p in stage.Traverse() if p.IsA(UsdLux.DomeLight)]
if not domes:domes=[UsdLux.DomeLight.Define(stage,'/Meridian/MaritimeSky')]
sky=next(texdir.glob('sky_*.hdr'))
for dome in domes:dome.CreateTextureFileAttr().Set(Sdf.AssetPath('textures/'+sky.name))
stage.GetRootLayer().Save()
layers,deps,missing=UsdUtils.ComputeAllDependencies(str(usdfile))
if missing:raise RuntimeError('Unresolved dependencies: '+str(missing))
# Resolve the three camera prims so UE can use the importer's own axis conversion.
usdCams=[]
for cam in cameras:
    rootprim=index[cam['transfer_id']]
    p=next(x for x in Usd.PrimRange(rootprim) if x.IsA(UsdGeom.Camera))
    usdCams.append(str(p.GetPath()))
details=dict(stage='AfterRain.usdc',frames=1440,fps=24,meters_per_unit=UsdGeom.GetStageMetersPerUnit(stage),meshes=sum(p.IsA(UsdGeom.Mesh) for p in stage.Traverse()),textures=len(deps),animated_roots={key:str(index[ob['transfer_id']].GetPath()) for key,ob in move.items()},cameras=usdCams,unresolved_assets=missing)
(folder/'stage_check.json').write_text(json.dumps(details,indent=2))
print('VERIFIED USD',details)
