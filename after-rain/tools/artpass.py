"""Second pass after six native camera proofs. Preserve only supported, visible assemblies."""
from mathutils import Matrix
for ob in list(s.objects):
    if (ob.name.startswith(('Quay lanterns','Quoins /','Masonry /','Projecting cornices /','Mansard /','Recessed casements','Glazing /','Fanlight ','Arched lintels','Mullions /','Transoms /','Sills /','Damp plinth','Brick bond','Face brick','Stringcourses','Standing seams /','Roof cresting','Flagstaff','Signal flags','Maker plates','Rain leaders','Pipe clips','Workshop lamps','Swan neck','Harbour launch','Launch ','Tide ripples','Pendant lamps','Messenger lines','Waterline coping')) or
        ob.type=='FONT' and any(c.name.startswith('04 ·') for c in ob.users_collection)):
        bpy.data.objects.remove(ob,do_unlink=True)
# Shift the entire pump, pointer and outboard drive together. The original bottom paddle grazes the surface.
pump=bpy.data.objects.new('East lock | complete tide instrument',None);s.collection.objects.link(pump)
members=[o for c in bpy.data.collections if c.name.startswith('03 ·') for o in c.objects]
members.extend(o for o in s.objects if o.name.startswith(('Pinion ','Cut pinion','Far jack','Service gantry','Gantry rails')))
for o in members:
    if o.type=='FONT' and o.name in ('I','II','III','IV','V','VI','0'):
        bpy.data.objects.remove(o,do_unlink=True);continue
    if not o.parent:o.parent=pump
factor=.71
pump.scale=(factor,)*3;pump.location=(5.4-3.55*factor,16-12.4*factor,-1.275*(1-factor))
# Flanged slate pier running down to the estuary bed under each bearing.
for x in (.12,6.98):
    cx=pump.location.x+x*factor
    box('East lock | caisson',(cx,16,-2.16),(1.4,2.7,2.00),foundation)
# The workshop windows show differing occupancy. Tint and brightness follow the actual window texture.
for ob in [o for o in s.objects if o.type=='MESH' and o.name.startswith('window_')]:
    if random.random()>.48: continue
    for slot in ob.material_slots:
        orig=slot.material
        if not orig or 'windows_glass' not in orig.name:continue
        warm=random.randrange(3)
        tag='Workshop | lit glass '+str(warm)
        m=bpy.data.materials.get(tag)
        if not m:
            m=orig.copy();m.name=tag
            p=bsdf(m);t=m.node_tree
            ramp=t.nodes.new('ShaderNodeValToRGB')
            ramp.color_ramp.elements[0].position=.05;ramp.color_ramp.elements[0].color=(.055,.019,.004,1)
            ramp.color_ramp.elements[1].position=.48;ramp.color_ramp.elements[1].color=[(1,.34,.075,1),(1,.57,.21,1),(.48,.70,.65,1)][warm]
            base=p.inputs['Base Color']
            if base.links:t.links.new(base.links[0].from_socket,ramp.inputs[0])
            t.links.new(ramp.outputs[0],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=[2.6,1.9,.92][warm]
        slot.link='OBJECT';slot.material=m
# Bronze whale outside the exchange. Its plinth intersects the quay foundation, the base rests on the top.
whale=next(iter(import_parts('bronze_whale_statue').values()))
base=lathe('The sounding whale | base',8.82,-.60,[(-.54,.9),(-.32,.93),(-.24,.78),(.68,.68),(.84,.80)],foundation,8)
lo=min(v[2] for v in whale.bound_box);hi=max(v[2] for v in whale.bound_box)
sc=1.44/(hi-lo);instance(whale,(8.82,-.6,.84-sc*lo),.64,sc,'The sounding whale | sculpture')
# A real arched passenger bridge; stone rises continuously from the arch to deck level.
yarch=25.3
def bridgebay(xa,xb,foot,crown):
    count=72;verts=[]
    for y in (yarch-.71,yarch+.71):
        for j in range(count+1):
            u=j/count
            z=foot+(crown-foot)*sin(pi*u)**.64
            verts.extend([(xa+(xb-xa)*u,y,z),(xa+(xb-xa)*u,y,5.25)])
    faces=[];stride=2*(count+1)
    for j in range(count):
        a=j*2
        faces.extend([(a,a+2,a+3,a+1),(a+stride+1,a+stride+3,a+stride+2,a+stride),(a,a+stride,a+stride+2,a+2),(a+1,a+3,a+stride+3,a+stride+1)])
    faces.extend([(0,1,stride+1,stride),(2*count,stride+2*count,stride+2*count+1,2*count+1)])
    mesh('Last ferry bridge | dressed stone',verts,faces,masonry)
    for j in range(27):
        a=j/27+.001;b=(j+1)/27-.001
        v=[]
        for u in (a,b):
            z=foot+(crown-foot)*sin(pi*u)**.64
            for y in (yarch-.87,yarch-.68):
                v.extend([(xa+(xb-xa)*u,y,z-.045),(xa+(xb-xa)*u,y,z+.23)])
        mesh('Bridge | limestone voussoir',v,[(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5),(0,2,3,1),(4,5,7,6)],basalt)
bridgebay(-2.2,9.7,-.65,4.35)
for x in (-2.2,9.7):
    box('Bridge | abutment',(x,yarch,1.0),(1.12,2.34,6.7),foundation)
box('Bridge | sill',(3.75,yarch,5.34),(13.0,1.89,.23),basalt)
for x in np.linspace(-2.25,9.8,47):
    curve('Bridge | balusters',[(x,yarch-.81,5.45),(x,yarch-.81,6.23)],.029,iron)
curve('Bridge | handrail',[(-2.5,yarch-.81,6.24),(10,yarch-.81,6.24)],.071,brass)
for k,x in enumerate((-1.15,3.8,8.75)):
    scale=.73
    instance(lp,(x,yarch-.59,5.47-min(v[2] for v in lp.bound_box)*scale),0,scale)
for px,py,pz,watts,col in [(4.8,14,2.3,210,(1,.57,.25)),(7.5,15,2.0,320,(1,.42,.13)),(-4.05,-6,2.65,170,(1,.57,.29)),(-4.15,-12,2.65,165,(1,.52,.25)),(6,23.5,.9,215,(.22,.58,.67)),(1.3,46,19,800,(.19,.67,.67))]:
    point('Port | practical bounce',(px,py,pz),watts,col,.52)
# The transit windows and ribs can pick up real directional light.
sun.energy=3.0;sun.color=(1,.69,.38)
ob=bpy.data.objects[sun.name];ob.rotation_euler=(-Vector((-.38,-.55,.62))).to_track_quat('-Z','Y').to_euler()
bg.inputs['Strength'].default_value=.60
s.view_settings.exposure=.18
