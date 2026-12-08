"""Light, animate and validate the assembled harbour. Executed by build.py."""
def ship():
    pivot=bpy.data.objects.new('Aerial post | outbound crossing',None);s.collection.objects.link(pivot)
    setup=set(s.objects)
    cloth=mat('Airship | aluminized flax',(.49,.39,.255),.48,.24)
    seams=mat('Airship | stitched bands',(.115,.088,.058),.57,.14)
    def hull(u,a):
        rr=2.14*max(0,sin(u*pi))**.61*(1.12-.24*u)
        return (-6.0+12.0*u,rr*cos(a),rr*.91*sin(a)+.21*cos(pi*u))
    vs=[hull(j/48,k*tau/56) for j in range(49) for k in range(56)]
    faces=[(j*56+k,j*56+(k+1)%56,(j+1)*56+(k+1)%56,(j+1)*56+k) for j in range(48) for k in range(56)]
    mesh('Aerial post | silk envelope',vs,faces,cloth,True)
    for k in range(16):
        curve('Envelope | stitched gore',[hull(j/36,k*tau/16) for j in range(37)],.024,seams)
    for u in (.16,.31,.52,.73,.87):
        curve('Envelope | binding',[hull(u,k*tau/60) for k in range(60)],.030,brass,True)
    for x in (-2.45,-1.28,1.28,2.45):
        for side in (-1,1):
            curve('Gondola | wire stays',[(x*1.35,1.51*side,-.84),(x,.45*side,-2.62)],.032,iron)
    vs=[(x,side*w,z) for z,w,l in [(-3.23,.26,2.13),(-2.87,.54,2.56),(-2.60,.55,2.32)] for x,side in [(-l,-1),(l,-1),(l,1),(-l,1)]]
    fs=[(j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k) for j in range(2) for k in range(4)]
    mesh('Aerial post | walnut gondola',vs,fs+[(8,9,10,11)],copper)
    for k in range(7):
        for side in (-1,1):box('Cabin | porthole',(-1.72+.57*k,side*.555,-2.73),(.32,.021,.19),honey)
    for a in (pi/2,pi*1.08,-.24):
        pts=[(x,r*cos(a),r*sin(a)) for x,r in [(3.54,.9),(5.5,.4),(6.1,2.1),(5.65,2.23)]]
        mesh('Tail | stabilizer',pts,[(0,1,2,3)],patina)
        curve('Tail | trim',pts,.043,brass,True)
    for o in set(s.objects)-setup:o.parent=pivot
    for f,loc in [(1,(13,38,19.5)),(1440,(-12,39,20.2))]:
        pivot.location=loc;pivot.rotation_euler=(.035,-.06,.31);pivot.keyframe_insert('location',frame=f)
ship()
# Harbour clock continues physically throughout the three camera cuts.
rotor=next(o for o in s.objects if 'Meridian rotor' in o.name and o.type=='EMPTY')
rotor.animation_data_clear()
rotor.rotation_euler.y=0;rotor.keyframe_insert('rotation_euler',frame=1,index=1)
rotor.rotation_euler.y=-tau*1.58;rotor.keyframe_insert('rotation_euler',frame=1440,index=1)
def linear(ob):
    if not ob.animation_data:return
    act=ob.animation_data.action
    if not act:return
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
linear(rotor)

world=bpy.data.worlds.new('After rain | measured harbour sky');s.world=world;world.use_nodes=True
t=world.node_tree;env=t.nodes.new('ShaderNodeTexEnvironment');env.image=image(assets/'kloppenheim_06_puresky/sky.hdr')
coord=t.nodes.new('ShaderNodeTexCoord');mapping=t.nodes.new('ShaderNodeMapping');mapping.inputs['Rotation'].default_value[2]=-2.32
t.links.new(coord.outputs['Generated'],mapping.inputs[0]);t.links.new(mapping.outputs[0],env.inputs[0])
bg=t.nodes.get('Background');t.links.new(env.outputs[0],bg.inputs['Color']);bg.inputs['Strength'].default_value=.66
sun=bpy.data.lights.new('Sun | between rain bands','SUN');sun.energy=2.4;sun.color=(1,.72,.44);sun.angle=.032
ob=bpy.data.objects.new(sun.name,sun);s.collection.objects.link(ob)
ob.rotation_euler=(-Vector((.44,.72,.31))).to_track_quat('-Z','Y').to_euler()
world.mist_settings.start=15;world.mist_settings.depth=124;world.mist_settings.falloff='LINEAR'
for n in s.compositing_node_group.nodes:
    if n.type=='MATH':n.inputs[1].default_value=.17
    if n.type=='MIX':n.inputs[7].default_value=(.40,.46,.54,1)
    if n.type=='GLARE':n.inputs['Strength'].default_value=.10

exec(compile((root / 'tools' / 'artpass.py').read_text(encoding='utf-8'), 'artpass.py', 'exec'))
exec(compile((root / 'tools' / 'finaldetail.py').read_text(encoding='utf-8'), 'finaldetail.py', 'exec'))
# Commercial lenses keep foreground, water plane and skyline at different depths.
shots=[
 ('01 | Glassworks arcade',1,456,(-2.86,-18.9,1.57),(-2.36,-6.9,1.57),(1.2,16,3.35),(2.8,19.5,4.05),25),
 ('02 | The waterline',457,936,(1.55,-13,-.37),(2.55,-1.50,-.22),(4.1,18,3.25),(4.25,19.8,3.25),24),
 ('03 | The tide observatory',937,1440,(6.45,3.6,2.30),(6.75,5.15,7.05),(1.55,22.0,5.60),(1.3,32.0,11.4),22),
]
s.timeline_markers.clear()
if s.camera: s.camera.animation_data_clear()
cameras=[]
for name,first,last,start,end,t1,t2,lens in shots:
    d=bpy.data.cameras.new(name);d.lens=lens;d.clip_end=220;d.clip_start=.07
    cam=bpy.data.objects.new(name,d);s.collection.objects.link(cam);cameras.append(cam)
    marker=s.timeline_markers.new(name,frame=first);marker.camera=cam
    for f in range(first,last+1,1):
        u=(f-first)/(last-first);v=.66*u+.34*u*u*(3-2*u)
        a=Vector(start).lerp(Vector(end),v);target=Vector(t1).lerp(Vector(t2),v)
        a.x+=.10*sin(pi*u);a.z+=.012*sin(tau*u*14) if first==1 else .018*sin(tau*u*1.5)
        cam.location=a;cam.rotation_euler=(target-a).to_track_quat('-Z','Y').to_euler()
        cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
    linear(cam)
# Native editable scene camera and complete per-frame path for the Unreal handoff.
s.camera=cameras[0];s.frame_set(1)
bpy.context.view_layer.update()
collisions=[];samples=[];camdata=[]
for shot,cam in zip(shots,cameras):
    name,first,last,*_=shot
    for f in range(first,last+1):
        # Curves were baked at every frame. Evaluate just the camera channels.
        bag=cam.animation_data.action.layers[0].strips[0].channelbags[0]
        channels={ (fc.data_path,fc.array_index):fc.evaluate(f) for fc in bag.fcurves}
        p=[channels['location',k] for k in range(3)]
        rot=[channels['rotation_euler',k] for k in range(3)]
        camdata.append(dict(frame=f,shot=name,position=p,euler_xyz=rot,lens=cam.data.lens))
        if p[0]<0:
            hit=street_tree.ray_cast((p[0],p[1],5),(0,0,-1))[0]
            if hit is None:collisions.append([f,'unsupported']);continue
            clearance=p[2]-hit.z;samples.append(clearance)
            if clearance<1.38:collisions.append([f,'camera ground intersection'])
        elif p[2]<-1.10:collisions.append([f,'water clearance'])
assert len(camdata)==1440 and not collisions,collisions[:8]
(root/'camera.json').write_text(json.dumps(camdata,separators=(',',':')),encoding='utf-8')
(review/'geometry.json').write_text(json.dumps(dict(frames=1440,checks='Downward BVH casts on promenade and height above the canal for all camera poses',walk_samples=len(samples),min_walk_clearance_m=min(samples),max_walk_clearance_m=max(samples),violations=collisions,shots=[(sh[0],sh[1],sh[2]) for sh in shots],canal_z_m=-1.275),indent=2))
for im in bpy.data.images:
    if im.source=='FILE' and im.filepath and not im.packed_file:
        try:im.pack()
        except RuntimeError as err:print('Image packing:',im.name,str(err))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Meridian_After_Rain.blend'),compress=True)
print('SAVED AFTER RAIN',len(s.objects),flush=True)
