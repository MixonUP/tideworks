"""Mount foundry lamps, finish the undercroft and dress the three reveal angles."""
# The scan is a wall bracket, with a planar back at local y=0. Cast vertical masts support it on exposed banks.
for o in list(s.objects):
    if o.type=='MESH' and o.data==lp.data:
        x,y,z=o.location
        if o.name.startswith('Harbour gas lamp'):
            fac=1.30
            bottom=.065 if x<0 else -.445
            o.scale=(fac,)*3;o.location.z=bottom+1.79
            shoulder=o.location.z+1.0*fac
            lathe('Gas standard | cast shaft',x,y+.055,[(bottom-.13,.15),(bottom+.10,.185),(bottom+.17,.164),(bottom+.38,.105),(shoulder-.19,.071),(shoulder-.04,.103),(shoulder,.045)],iron,18)
        else:
            bottom=5.45;o.location.z=bottom+.75
            lathe('Gas standard | bridge standard',x,y+.025,[(bottom-.05,.095),(bottom+.13,.105),(bottom+.8,.061),(bottom+1.0,.078)],iron,16)
for l in list(s.objects):
    if l.type=='LIGHT' and l.name.startswith('Mantle | gas'):
        l.location.y-=.8;l.location.z-=.36
m=bpy.data.materials.get('street_lamp_02_glass')
if m:
    p=bsdf(m);t=m.node_tree
    for socket in ['Emission Color','Emission Strength','Alpha','Transmission Weight']:
        for link in list(p.inputs[socket].links):t.links.remove(link)
    p.inputs['Alpha'].default_value=1;p.inputs['Emission Color'].default_value=(1,.56,.19,1);p.inputs['Emission Strength'].default_value=2.3
    p.inputs['Transmission Weight'].default_value=.22
# The land slab closes the gap beyond the promenade and carries all of the far masonry.
box('Harbour | west bank and land',(-28,49,-2.14),(55.64,55,4.14),foundation)
box('Harbour | east bank and land',(41,49,-2.14),(65,70,3.8),foundation)
box('Harbour | northern locks',(2.5,73,-2.15),(62,37,3.90),foundation)
# The landward lighthouse drums formerly had opaque glass wrapped over solid masonry.
for o in list(s.objects):
    if o.name.startswith(('Lighthouse drums','Drum mouldings','Drum colonnade','Beacon galleries','Ribbed copper cupola')):
        bpy.data.objects.remove(o,do_unlink=True)
stoneband=mat('Weathered Portland limestone',(.42,.38,.30),.72)
for x,y,ht,r in [(8.3,24,10.7,1.58),(-4.0,33,10.8,1.34),(16,38,12.1,1.15),(-12,39,13,1.4)]:
    lathe('Harbour beacon | drum',x,y,[(-2.2,r*1.22),(.45,r*1.19),(.72,r*1.08),(ht-2.95,r*.85),(ht-2.86,r*.98),(ht-2.65,r)],masonry,32)
    for i in range(10):
        a=i*tau/10;xx=x+.83*r*cos(a);yy=y+.83*r*sin(a)
        lathe('Harbour beacon | mullion',xx,yy,[(ht-2.65,.083),(ht-2.52,.11),(ht-.52,.075),(ht-.41,.11)],brass,12)
    lathe('Harbour beacon | lantern',x,y,[(ht-1.98,.14),(ht-1.44,.27),(ht-.91,.11)],honey)
    lathe('Harbour beacon | roof',x,y,[(ht-.42,r*1.06),(ht-.25,r*1.09),(ht+.12,r*.88),(ht+.57,r*.74),(ht+1.18,r*.42),(ht+1.48,r*.12),(ht+1.82,.025)],patina)
    for a in range(10):
        ang=tau*a/10
        curve('Roof | raised seam',[(x+rr*r*cos(ang),y+rr*r*sin(ang),ht+hh) for hh,rr in [(-.25,1.09),(.12,.89),(.57,.75),(1.18,.43),(1.48,.13)]],.026,brass)
# Climbing Virginia creeper casts small irregular shadows below the eaves and softens the arch.
green=[mat('Virginia creeper | '+str(i),c,.62) for i,c in enumerate([(.078,.149,.037),(.18,.22,.038),(.25,.125,.027),(.12,.22,.069),(.27,.076,.031)])]
verts=[];polys=[];species=[]
for side,ys3,top in [(-5.03,[-20,-14,-8,3,7,17,20],6.9),(10.16,[-6,2,7,15],6.0),(12.0,[26,30],8.0)]:
    sign=1 if side<0 else -1
    for y0 in ys3:
        for q in range(13):
            y=y0+random.uniform(-1.3,1.3);length=random.uniform(.45,3.7); phase=random.random()*tau
            stem=[]
            for j in range(23):
                v=j/22;sy=y+.25*sin(5*v+phase)+.23*v*sin(phase);z=top-length*v
                sx=side+sign*(.09+.06*sin(3*v+phase));stem.append((sx,sy,z))
                for k in (-1,1):
                    le=random.uniform(.045,.126);p0=Vector((sx,sy,z));tip=p0+Vector((sign*le*(1.1+random.random()),k*le*1.6,-le*.8))
                    mid=(p0+tip)/2;ii=len(verts);verts.extend([p0,mid+Vector((0,.26*le,.73*le)),tip,mid-Vector((0,.31*le,.70*le)),mid+Vector((sign*.025,0,0))])
                    polys.extend([(ii,ii+1,ii+4),(ii+1,ii+2,ii+4),(ii+2,ii+3,ii+4),(ii+3,ii,ii+4)])
                    species.extend([random.choices(range(5),weights=[4,3,1,3,1])[0]]*4)
            if q%2==0:curve('Virginia creeper | stem',stem,.008,copper)
ivy=mesh('Virginia creeper | leaves',verts,polys,green[0],True)
for m in green[1:]:ivy.data.materials.append(m)
ivy.data.polygons.foreach_set('material_index',np.array(species,dtype=np.int32))
# A double-ended clinker skiff. Every strake follows the same waterline section as its neighbour.
def skiff(cx,cy,angle):
    group=bpy.data.objects.new('Shipwright | moored skiff',None);s.collection.objects.link(group)
    start=set(s.objects)
    wood=bpy.data.materials['Tarred oak']
    caulk=mat('Boat | tarred seams',(.022,.031,.028),.53)
    hullcolors=[wood,caulk,patina]
    def loc(u,v,side):
        bulge=max(.015,1-abs(u)**1.85)
        return (side*(.10+.59*v**.63)*bulge,-u*2.83,-1.67+.78*v+.31*abs(u)**2.1)
    for side in (-1,1):
        for j in range(7):
            a=j/7;b=(j+1)/7
            vs=[loc(-1+i/16,v,side) for i in range(33) for v in (a,b)]
            fs=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(32)]
            hull=mesh('Skiff | clinker lap',vs,fs,hullcolors[2] if j==6 else hullcolors[0],True)
            curve('Skiff | lap edge',[loc(-1+i/18,b,side) for i in range(37)],.015 if j<6 else .036,caulk if j<6 else wood)
    for u in (-.58,-.06,.48):
        span=(1-abs(u)**1.85)*1.13
        box('Skiff | thwart',(0,-2.83*u,-1.09+.08*abs(u)),(span,.27,.055),wood)
    for o in set(s.objects)-start:o.parent=group
    group.location=(cx,cy,0);group.rotation_euler.z=angle
    for f in (1,1440):
        group.keyframe_insert('location',frame=f)
    group.driver_add('rotation_euler',1).driver.expression='0.012*sin(frame/64)'
    group.driver_add('rotation_euler',0).driver.expression='0.013*cos(frame/79)'
    return group
skiff(7.25,2.1,-.12)
