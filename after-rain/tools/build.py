"""Build the after-rain edition over the original editable instrument and harbour."""
import bpy, bmesh, numpy as np, math, sys, random, json
from pathlib import Path
from math import sin, cos, pi, tau
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parents[1]
assets = root / 'assets'
review = root / 'review'
review.mkdir(exist_ok=True)
s = bpy.context.scene
random.seed(317)
s.frame_set(1)
s.frame_end = 1440
s.render.fps = 24
s.render.resolution_x, s.render.resolution_y = 1920, 1080
s.render.resolution_percentage = 100
s.render.engine = 'CYCLES'
s.cycles.samples = 32
s.cycles.max_bounces = 7
s.cycles.glossy_bounces = 4
s.cycles.transmission_bounces = 5
s.cycles.use_denoising = True
s.render.use_persistent_data = True
s.view_settings.view_transform = 'AgX'
s.view_settings.exposure = 0.1
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGB'
s.render.image_settings.compression = 12

def mesh(name, vs, faces, mat, smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(vs, [], faces)
    data.update()
    if mat: data.materials.append(mat)
    if smooth: data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool))
    obj=bpy.data.objects.new(name,data)
    s.collection.objects.link(obj)
    return obj

def mat(name, color, rough=.35, metal=0, emission=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    p=bsdf(m)
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if emission:
        p.inputs['Emission Color'].default_value=(*color,1)
        p.inputs['Emission Strength'].default_value=emission
    return m

def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

def box(name, p, size, material):
    x,y,z=size
    v=[(a*x/2,b*y/2,c*z/2) for c in (-1,1) for b in (-1,1) for a in (-1,1)]
    ob=mesh(name,v,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)],material)
    ob.location=p
    return ob

def curve(name,pts,r,m,closed=False):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'; c.resolution_u=1; c.bevel_depth=r;c.bevel_resolution=2
    sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
    sp.points.foreach_set('co',np.array([(*v,1) for v in pts],np.float32).ravel())
    sp.use_cyclic_u=closed
    o=bpy.data.objects.new(name,c);s.collection.objects.link(o);c.materials.append(m)
    return o

def lathe(name,x,y,profile,m,n=48):
    vs=[(x+r*cos(k*tau/n),y+r*sin(k*tau/n),z) for z,r in profile for k in range(n)]
    faces=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(len(profile)-1) for k in range(n)]
    return mesh(name,vs,faces+[tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))],m,True)

def ring(name, p, a, b, r, m):
    return curve(name,[tuple(Vector(p)+Vector(a)*cos(t*tau/96)+Vector(b)*sin(t*tau/96)) for t in range(96)],r,m,True)

def point(name,loc,watts,color,r):
    l=bpy.data.lights.new(name,'POINT');l.energy=watts;l.color=color;l.shadow_soft_size=r
    o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc
    return o

for ob in list(s.objects):
    if ob.type=='LIGHT' or ob.name.startswith(('Promenade setts','Rain puddles','Inspection ports','Tidal basin','Salt foam','Lamp','Lantern','Basalt horizon','Skyline warehouses','Skyline turrets','Ivy sprays','Tern ','Steam','Plume')):
        bpy.data.objects.remove(ob,do_unlink=True)

for ob in s.objects:
    if ob.type=='MESH' and ob.name.startswith(('Rotor /','Trestle','Cast footings','Bearing','Quay capstone','Quay wall')):
        bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free()
        if ob.name.startswith('Rotor /'):
            for f in ob.data.polygons: f.use_smooth=False
        if ob.name.startswith(('Rotor /','Cast footings')):
            bevel=ob.modifiers.new('Machined edges','BEVEL');bevel.width=.017;bevel.segments=2
            bevel.limit_method='ANGLE'
            norm=ob.modifiers.new('Face-weighted normals','WEIGHTED_NORMAL')
brass=bpy.data.materials['Brushed brass']
iron=bpy.data.materials['Pitch iron']
patina=bpy.data.materials['Verdigris']
copper=bpy.data.materials['Rainwashed copper']
basalt=bpy.data.materials['Midnight slate']
honey=mat('Handblown amber glass',(1,.34,.075),.19,.02,5)
aqua=mat('Sea glass | inner light',(.065,.75,.66),.20,.12,2.1)
linen=mat('Silk | madder lake',(.31,.045,.026),.68)
gilded=mat('Silk | woven gold',(.85,.54,.16),.55,.18)

def image(p,noncolor=False):
    im=bpy.data.images.load(str(p),check_existing=True)
    if noncolor:im.colorspace_settings.name='Non-Color'
    return im

def stone(name, folder, wet=False, boxmap=False, scale=1):
    m=mat(name,(.22,.19,.16));t=m.node_tree;p=bsdf(m)
    tc=t.nodes.new('ShaderNodeTexCoord');vec=tc.outputs['Object' if boxmap else 'UV']
    if boxmap:
        sc=t.nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=1/scale
        t.links.new(vec,sc.inputs[0]);vec=sc.outputs[0]
    def tex(n):
        node=t.nodes.new('ShaderNodeTexImage');node.image=image(assets/folder/(n+'.jpg'),n!='color')
        if boxmap:node.projection='BOX';node.projection_blend=.12
        t.links.new(vec,node.inputs[0]);return node.outputs['Color']
    tint=t.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.51,.59,.65,1) if wet else (.83,.81,.76,1)
    t.links.new(tex('color'),tint.inputs[1]);t.links.new(tint.outputs[0],p.inputs['Base Color'])
    remap=t.nodes.new('ShaderNodeMapRange');remap.inputs['To Min'].default_value=.08 if wet else .37;remap.inputs['To Max'].default_value=.38 if wet else .83
    t.links.new(tex('roughness'),remap.inputs[0]);t.links.new(remap.outputs[0],p.inputs['Roughness'])
    if boxmap:
        b=t.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.35;b.inputs['Distance'].default_value=.037;t.links.new(tex('height'),b.inputs['Height'])
    else:
        b=t.nodes.new('ShaderNodeNormalMap');b.inputs['Strength'].default_value=.68;t.links.new(tex('normal'),b.inputs['Color'])
    t.links.new(b.outputs[0],p.inputs['Normal'])
    if wet:p.inputs['Coat Weight'].default_value=.53;p.inputs['Coat Roughness'].default_value=.10
    return m

groundmat=stone('Rain-polished porphyry','cobblestone_floor_04',True)
foundation=stone('Quay | intertidal masonry','mossy_stone_wall',False,True,3.8)
masonry=stone('Masons yard | brick','castle_brick_02_red',False,True,3.0)
for o in s.objects:
    if o.type=='MESH' and o.name.startswith(('Quay wall','Opposite quay /','Cast footings','Damp plinth','Sea viaduct pier')):
        o.data.materials[0]=foundation
    if o.type=='MESH' and o.name.startswith(('Masonry /','Kiln stacks','Lighthouse drums')):
        o.data.materials[0]=masonry

# Fine measured relief and wide settlement generate connected puddles where the stone dips below the water table.
hmap=image(assets/'cobblestone_floor_04/height.jpg',True)
w,h=hmap.size
px=np.empty(w*h*4,dtype=np.float32);hmap.pixels.foreach_get(px);heights=px.reshape(h,w,4)[:,:,0].copy();del px
def height(x,y):
    relief=heights[((y/2.95%1)*h).astype(int)%h,((x/2.95%1)*w).astype(int)%w]
    return .025+.067*relief+.019*np.sin(x*1.65+y*.69)+.014*np.cos(y*1.07-x*.94)
xs=np.linspace(-9.75,-.39,150);ys=np.linspace(-29,41.9,1050)
xx,yy=np.meshgrid(xs,ys)
zz=height(xx,yy); count=len(xs); ix=np.arange((len(ys)-1)*count).reshape(-1,count)[:,:-1].ravel()
pos=np.column_stack([xx.ravel(),yy.ravel(),zz.ravel()]);faces=np.column_stack([ix,ix+1,ix+count+1,ix+count])
ground=mesh('Promenade | surveyed continuous relief',pos,faces,groundmat,True)
uv=ground.data.uv_layers.new(name='Metres');uv.data.foreach_set('uv',(pos[faces.ravel(),:2]/2.95).astype(np.float32).ravel())
street_tree=BVHTree.FromPolygons(pos,faces)
def watermat(name,rough,dist,strength):
    m=mat(name,(.80,.94,.96),rough);p=bsdf(m);t=m.node_tree
    p.inputs['IOR'].default_value=1.333;p.inputs['Transmission Weight'].default_value=1
    tex=t.nodes.new('ShaderNodeTexCoord');vm=t.nodes.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(1,3.1,1)
    t.links.new(tex.outputs['Object'],vm.inputs[0])
    noise=t.nodes.new('ShaderNodeTexNoise');noise.noise_dimensions='4D';noise.inputs['Scale'].default_value=1.8;noise.inputs['Detail'].default_value=2.2;t.links.new(vm.outputs[0],noise.inputs[0]);noise.inputs['W'].driver_add('default_value').driver.expression='frame/680'
    bump=t.nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=dist;bump.inputs['Strength'].default_value=strength;t.links.new(noise.outputs['Fac'],bump.inputs['Height']);t.links.new(bump.outputs[0],p.inputs['Normal'])
    return m
film=watermat('Fresh rain | shallow films',.025,.004,.12)
def plane(name,x1,x2,y1,y2,z,m):
    return mesh(name,[(x1,y1,z),(x2,y1,z),(x2,y2,z),(x1,y2,z)],[(0,1,2,3)],m)
plane('Rain | continuous standing level',xs[0],xs[-1],ys[0],ys[-1],.049,film)
sea=watermat('Canal | crosswind on estuary',.045,.046,.33)
plane('Canal | free surface',-.22,29,-43,66,-1.275,sea)
bed=mat('Silt | deep green',(.018,.056,.065),.83)
box('Canal | estuary bed',(13,10,-3.15),(34,117,.5),bed)
box('East bank | continuous foundation',(15.0,13,-1.32),(14,64,1.56),foundation)
box('East bank | guest steps',(9.1,13,-.54),(2.0,61,.19),basalt)
# Two real support collars under every existing mooring.
for py in range(-19,34,4):
    lathe('Bollard anchor',-.61,py,[(-.02,.17),(.11,.17),(.14,.11)],iron,16)

def import_parts(asset):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(assets/asset/(asset+'.gltf')))
    objs={o.name:o for o in set(bpy.data.objects)-before if o.type=='MESH'}
    for ob in objs.values():
        for col in list(ob.users_collection):col.objects.unlink(ob)
    return objs
kit=import_parts('modular_factory_facade')
def instance(src,loc,angle=0,scale=1,name=None):
    ob=bpy.data.objects.new(name or src.name,src.data);s.collection.objects.link(ob)
    ob.location=loc;ob.rotation_euler.z=angle;ob.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
    return ob

def facade(x,y,angle,bays,stories,z):
    # Each authored module extends to the left of its registration point.
    dx,dy=cos(angle),sin(angle)
    for i in range(bays):
        xx=x-3*i*dx;yy=y-3*i*dy
        for j in range(stories):
            mod='door_centered_large_01' if j==0 and i%4==0 else ('window_tall_large_0'+str(1+(i//3+j)%4))
            for part in ('wall_'+mod,mod):
                instance(kit[part],(xx,yy,z+3*j),angle)
            instance(kit['cornice01_standard_standard_01'],(xx,yy,z+3*j+2.99),angle)
        instance(kit['crown_standard_standard_01'],(xx,yy,z+stories*3+.07),angle)
    # Back wall set well behind the glazed masonry, with a projecting slate roof.
    nx,ny=-dy,dx
    mid=(x-1.5*bays*dx+2.1*nx,y-1.5*bays*dy+2.1*ny)
    back=box('Foundry | interior',(mid[0],mid[1],z+1.5*stories),(3*bays,1.1,3*stories),masonry);back.rotation_euler.z=angle
    roof=box('Foundry | eaves',(mid[0]-.10*nx,mid[1]-.10*ny,z+3*stories+.24),(3*bays+.25,4.4,.28),basalt);roof.rotation_euler.z=angle
# A roofline with unequal bays opens onto the instrument.
facade(-5.12,-4,pi/2,7,3,.02)
facade(-5.4,11,pi/2,5,4,.02)
facade(-5.7,23,pi/2,4,3,.02)
facade(10.27,-15,-pi/2,7,2,-.43)
facade(10.36,6,-pi/2,6,3,-.43)
facade(12.12,24,-pi/2,5,4,-.43)
facade(24,41,0,12,4,.05)
glass=bpy.data.materials.get('modular_factory_facade_windows_glass')
if glass:
    p=bsdf(glass);p.inputs['Coat Weight'].default_value=.82;p.inputs['Coat Roughness'].default_value=.09
lamps=import_parts('street_lamp_02');lp=next(iter(lamps.values()))
for side,ys2,basez in [(-1.09,[-21,-13,-5,4,19],.06),(8.89,[-12,-3,6,17,26],-.44)]:
    lo=min(v[2] for v in lp.bound_box);hi=max(v[2] for v in lp.bound_box);scale=3.45/(hi-lo)
    for y in ys2:
        ob=instance(lp,(side,y,basez-lo*scale),0,scale,'Harbour gas lamp')
        point('Mantle | gas',(side,y,basez+3.09),95,(1,.46,.13),.16)
bulb=bpy.data.materials.get('street_lamp_02_bulb')
if bulb:
    p=bsdf(bulb);p.inputs['Emission Color'].default_value=(1,.43,.09,1);p.inputs['Emission Strength'].default_value=12

barrels=import_parts('wooden_barrels_01')
for i,(x,y) in enumerate([(-4.75,-13.6),(-4.1,-13.9),(-4.72,-12.9),(-4.55,-4.7),(-4.74,2.5),(-4.35,2.9),(9.5,4.5),(9.5,5.25),(9.38,14.2)]):
    src=barrels['wooden_barrels_01_barrel0'+str(1+i%2)];z=.067 if x<0 else -.445
    instance(src,(x,y,z-min(v[2] for v in src.bound_box)),i*.7)

# An arcade of forged iron brackets, stained sailcloth and station lettering.
for j,y in enumerate((-19,-13,-7,-1,5)):
    for x in (-5.1,-1.48):
        lathe('Gallery | cast column',x,y,[(.025,.22),(.19,.22),(.31,.13),(3.55,.082),(3.77,.16),(3.87,.2)],iron,18)
    curve('Gallery | bowstring', [(-5.13+3.67*t/28,y,3.85+.68*sin(pi*t/28)) for t in range(29)],.067,iron)
    curve('Gallery | tie rod',[(-5.13,y,3.85),(-1.46,y,3.85)],.036,brass)
    for k in range(1,9):
        x=-5.13+3.67*k/9
        curve('Gallery | vertical web',[(x,y,3.85),(x,y,3.85+.68*sin(pi*k/9))],.018,iron)
    if j<4:
        curve('Gallery | longitudinal beam',[(-1.48,y,3.82),(-1.48,y+6,3.82)],.091,iron)
        for k in range(5):
            sy=y+k*1.2
            vs=[(-5.12+3.60*t/16,sy+v,3.88+.67*sin(pi*t/16)-.07*sin(pi*v/1.16)) for v in (0,.58,1.16) for t in range(17)]
            fs=[(q*17+t,q*17+t+1,(q+1)*17+t+1,(q+1)*17+t) for q in range(2) for t in range(16)]
            canopy=mesh('Gallery | smoked sky panels',vs,fs,film if k!=1 else patina,True)
for i,y in enumerate((-14,-8,-2,4,12,18)):
    curve('Signal pennant | outrigger',[(-5.08,y,6.12),(-3.9,y,6.33)],.042,brass)
    vs=[];fs=[]
    for j in range(15):
        for k in range(9):
            u,v=k/8,j/14
            vs.append((-5.02+u*1.09+.18*v*sin(3*v+u),y+.23*v*sin(5*u+4*v+i),6.12+.20*u-1.85*v+.23*v**6*(1-abs(u*2-1))))
    for j in range(14):
        for k in range(8):
            a=j*9+k;fs.append((a,a+1,a+10,a+9))
    flag=mesh('Port colours | woven signal',vs,fs,linen,True);flag.data.materials.append(gilded)
    for f in flag.data.polygons:
        if f.index//8 in (2,11) or f.index%8 in (0,7):f.material_index=1

def label(text,loc,size,m,angle=0):
    font=bpy.data.curves.new(text,'FONT');font.body=text;font.align_x='CENTER';font.align_y='CENTER';font.size=size;font.extrude=.002
    o=bpy.data.objects.new(text,font);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(pi/2,0,angle);font.materials.append(m)
for y,title in [(-9,'GLASSWORKS'),(3,'TIDE OFFICE')]:
    pl=box('Enamel hanging sign',(-3.67,y,3.49),(2.27,.09,.39),iron)
    for x in (-4.53,-2.81):curve('Brass sign chain',[(x,y,3.68),(x,y,4.04)],.017,brass)
    label(title,(-3.67,y-.049,3.5),.227,gilded)

# A tide observatory with a real open belfry and an astronomical lens above the roofs.
def observatory(x,y,z,scale):
    def prof(name,arr,m):return lathe(name,x,y,[(z+h*scale,r*scale) for h,r in arr],m)
    prof('Observatory | octagonal tower',[(0,3.4),(1,3.6),(1.3,3.2),(13,2.48),(13.28,2.85),(13.72,2.84)],foundation)
    for i in range(10):
        a=i*tau/10;xx=x+2.35*scale*cos(a);yy=y+2.35*scale*sin(a)
        lathe('Observatory | upper order',xx,yy,[(z+13.6*scale,.24*scale),(z+14.1*scale,.30*scale),(z+19.2*scale,.17*scale),(z+19.65*scale,.32*scale)],masonry,12)
        a2=(i+1)*tau/10
        x2=x+2.35*scale*cos(a2);y2=y+2.35*scale*sin(a2)
        curve('Observatory | lancet',[(xx+(x2-xx)*j/18,yy+(y2-yy)*j/18,z+(18.1+1.55*sin(pi*j/18))*scale) for j in range(19)],.105*scale,brass)
    prof('Observatory | oxidized dome',[(19.6,2.66),(19.9,2.7),(20.3,2.26),(21,1.96),(21.7,1.45),(22.35,.76),(22.55,.28)],patina)
    for i in range(16):
        a=i*tau/16
        curve('Dome | vertical seam',[(x+r*scale*cos(a),y+r*scale*sin(a),z+h*scale) for h,r in [(19.9,2.71),(20.3,2.27),(21,1.97),(21.7,1.46),(22.36,.77)]],.039*scale,brass)
    prof('Observatory | beacon glass',[(14.4,.32),(16.5,.57),(18.3,.24)],aqua)
    cen=(x,y,z+24.65*scale);r=2.05*scale
    for a,b in [((r,0,0),(0,0,r)),((r*.46,r*.89,0),(0,0,r)),((r,0,0),(0,r*.87,r*.49))]:ring('Astronomical transit ring',cen,a,b,.065*scale,brass)
    prof('Transit | suspended lens',[(23.4,.05),(24.65,.43),(25.9,.05)],aqua)
observatory(1.0,47,0,1.18)
observatory(24,52,1,.76)
# Distant city roofs and ribs rise from actual foundation blocks.
for j in range(17):
    x=-38+4.4*j;y=52+random.uniform(1,14);h=random.uniform(7,15);r=random.uniform(1.1,2.0)
    lathe('Customs roof | lantern tower',x,y,[(-2,r*1.26),(h,r*1.20),(h+.26,r*1.35),(h+.52,r*1.35),(h+.66,r*1.1)],masonry,8)
    lathe('Customs roof | copper lantern',x,y,[(h+.65,r*1.13),(h+1.18,r*.68),(h+1.69,r*.68),(h+3.65,r*.055),(h+4.19,.024)],patina,8)

exec(compile((root / 'tools' / 'finish_scene.py').read_text(encoding='utf-8'), 'finish_scene.py', 'exec'))
