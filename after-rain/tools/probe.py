"""Probe occupied space at all camera positions and test every closed paddle part's winding."""
import bpy, bmesh, json, math
from pathlib import Path
from mathutils import Vector, Euler
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
dg=bpy.context.evaluated_depsgraph_get()
rows=json.loads((root/'camera.json').read_text())
miss=[];near=1000;water_clear=[];ground_clear=[];samples=0
for rec in rows:
    pos=Vector(rec['position']);rot=Euler(rec['euler_xyz']).to_matrix()
    # The field-of-view corners, centre and lateral head clearance are tested against the static harbour;
    # every eighth frame refreshes the nearby animated skiff, pump and airborne post as well.
    if rec['frame']%8==1:s.frame_set(rec['frame']);dg=bpy.context.evaluated_depsgraph_get()
    for x,y,z in [(0,0,-1),(-.74,-.41,-1),(.74,-.41,-1),(-.74,.41,-1),(.74,.41,-1),(-1,0,0),(1,0,0),(0,1,0)]:
        hit,where,normal,idx,obj,mat=s.ray_cast(dg,pos,(rot@Vector((x,y,z))).normalized(),distance=.48)
        samples+=1
        if hit:
            d=(where-pos).length;near=min(near,d)
            if d<.16:miss.append((rec['frame'],obj.name,round(d,4)))
    if rec['position'][0]>0:water_clear.append(pos.z+1.275)
    else:
        hit,where,_,_,obj,_=s.ray_cast(dg,pos,Vector((0,0,-1)),distance=4)
        if not hit:miss.append((rec['frame'],'missing support',None))
        else:ground_clear.append(pos.z-where.z)
counts={'closed_parts':0,'open_parts':0,'inward':0}
for obj in s.objects:
    if obj.type!='MESH' or not obj.name.startswith('Rotor /'):continue
    bm=bmesh.new();bm.from_mesh(obj.data);remaining=set(bm.faces)
    while remaining:
        todo=[remaining.pop()];faces=[]
        while todo:
            f=todo.pop();faces.append(f)
            for ed in f.edges:
                for other in ed.link_faces:
                    if other in remaining:remaining.remove(other);todo.append(other)
        if any(len(ed.link_faces)!=2 for f in faces for ed in f.edges):
            counts['open_parts']+=1;continue
        counts['closed_parts']+=1;vol=0
        for f in faces:
            pts=[v.co for v in f.verts]
            for i in range(1,len(pts)-1):vol+=pts[0].dot(pts[i].cross(pts[i+1]))/6
        if vol < -1e-8:counts['inward']+=1
    bm.free()
data=dict(frames=len(rows),clearance_probe_rays=samples,animated_geometry_step_frames=8,near_probe_radius_m=.48,nearest_hit_m=near if near<900 else None,min_headroom_to_ground_m=min(ground_clear),min_camera_height_above_water_m=min(water_clear),near_clip_violations=miss,rotor=counts)
(root/'review'/'camera_and_rotor_check.json').write_text(json.dumps(data,indent=2))
assert not miss and counts['inward']==0,data
print(data)
