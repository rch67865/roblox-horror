import bpy, bmesh, math, json
from mathutils import Vector, noise, Matrix
# minden koordinata Roblox-terben: Y fel, -Z elore
bpy.ops.wm.read_factory_settings(use_empty=True)
V=Vector
def new_obj(name,bm):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def ell(bm,c,r,sub=3):
    ret=bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1)
    for v in ret['verts']: v.co=V((v.co.x*r[0],v.co.y*r[1],v.co.z*r[2]))+V(c)
def tube(bm,a,b,r1,r2,n=14):
    a,b=V(a),V(b); d=b-a
    m=Matrix.Translation((a+b)/2) @ d.to_track_quat('Z','Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=r1,radius2=r2,depth=d.length,matrix=m)
    ell(bm,a,(r1,)*3,2); ell(bm,b,(r2,)*3,2)
def apply(o,mod):
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
def finish(name,bm,voxel,tris,deform=None,rough=0.02,freq=5.0,color=(0.35,0.3,0.27)):
    o=new_obj(name,bm)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=voxel; apply(o,m)
    me=o.data
    normals=[v.normal.copy() for v in me.vertices]
    for v,n in zip(me.vertices,normals):
        p=v.co.copy()
        d=noise.fractal(p*freq,1.0,2.0,4)*rough - abs(noise.noise(p*freq*2.3))*rough*0.8
        q=p+n*d
        if deform: q=deform(q,n)
        v.co=q
    m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1.0,tris/max(1,sum(len(f.vertices)-2 for f in me.polygons))); apply(o,m)
    for f in o.data.polygons: f.use_smooth=True
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    b=mat.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=0.55
    o.data.materials.append(mat)
    return o
def dent(q,n,c,r,depth,sq=(1,1,1)):
    d=V(((q.x-c[0])/sq[0],(q.y-c[1])/sq[1],(q.z-c[2])/sq[2])).length
    if d<r:
        k=1-(d/r)**2
        q=q-n*depth*k*k
    return q
SKIN=(0.23,0.19,0.16); DARK=(0.07,0.05,0.045); CLOTH=(0.018,0.015,0.014)
objs={}
# FEJ (rig: Head kozeppont; szem: (+-0.5,0.09,-0.92))
bm=bmesh.new()
ell(bm,(0,0.22,0.08),(1.04,0.98,1.05),4)
ell(bm,(0,-0.22,-0.45),(0.72,0.42,0.62))
for s in (-1,1):
    ell(bm,(0.66*s,-0.1,-0.62),(0.34,0.2,0.34))   # pofacsont
    tube(bm,(0.95*s,0.42,-0.62),(0.06*s,0.3,-1.04),0.15,0.2)  # szemoldokeresz
    tube(bm,(0.7*s,-0.2,-0.5),(0.55*s,-0.6,-0.45),0.2,0.13)
tube(bm,(0,0.3,-1.0),(0,-0.14,-1.1),0.12,0.16)
prev=None
for i in range(13):
    a=(i-6)/6*1.32
    p=(math.sin(a)*0.92,-0.66,-0.3-math.cos(a)*0.84)
    if prev: tube(bm,prev,p,0.13,0.13,8)
    if i%3==0: tube(bm,p,(p[0]*0.7,-0.25,p[2]*0.6),0.13,0.16,8)
    prev=p
def head_def(q,n):
    for s in (-1,1):
        q=dent(q,n,(0.5*s,0.07,-0.95),0.4,0.55,(1.1,0.85,1.2))
        q=dent(q,n,(0.11*s,-0.2,-1.18),0.14,0.2,(0.7,1.3,1))
        q=dent(q,n,(0.68*s,-0.42,-0.6),0.42,0.24)
        q=dent(q,n,(0.95*s,0.35,-0.25),0.5,0.14)
    for i,(a,b) in enumerate([((-0.6,0.95,-0.55),(0.1,0.55,-0.95)),((0.3,1.1,-0.2),(0.75,0.6,-0.6)),((-0.9,0.5,0.1),(-0.5,0.9,0.5))]):
        a,b=V(a),V(b); t=max(0,min(1,(q-a).dot(b-a)/(b-a).length_squared))
        d=(q-(a+(b-a)*t)).length+noise.noise(q*11)*0.03
        if d<0.07: q=q-n*0.09*(1-d/0.07)
    if q.y<-0.8: q.y=-0.8
    return q
objs['Head']=finish('MM_Head',bm,0.05,7000,head_def,0.035,4.0,SKIN)
# ALLKAPOCS (rig: Jaw kozeppont, fogak elol-fent)
bm=bmesh.new()
prev=None
for i in range(13):
    a=(i-6)/6*1.35
    p=(math.sin(a)*0.84,-0.04+0.22*(abs(a)/1.35)**2,0.62-math.cos(a)*0.86)
    if prev: tube(bm,prev,p,0.17,0.17,10)
    prev=p
for s in (-1,1): tube(bm,(0.82*s,0.15,0.43),(0.86*s,0.6,0.8),0.17,0.12)
ell(bm,(0,-0.16,-0.2),(0.3,0.2,0.22))
ell(bm,(0,-0.12,0.2),(0.66,0.1,0.55))
objs['Jaw']=finish('MM_Jaw',bm,0.04,3000,None,0.028,6.0,SKIN)
# MELLKAS: bordas, beesett
bm=bmesh.new()
ell(bm,(0,0.1,0.05),(1.12,1.15,0.72),4)
for s in (-1,1):
    ell(bm,(1.15*s,0.68,0.02),(0.45,0.4,0.45))
    tube(bm,(0.1*s,0.95,-0.55),(1.3*s,0.82,-0.25),0.13,0.14)  # kulcscsont
    for i in range(5):
        y=0.55-i*0.36; w=1.14-abs(i-1.5)*0.09
        pts=[(0.1*s,y-0.12,-0.78+i*0.02),(0.55*s*w,y-0.02,-0.76),(0.95*s*w,y+0.08,-0.5),(1.13*s*w,y+0.2,0.0),(0.8*s,y+0.3,0.55),(0.15*s,y+0.34,0.74)]
        for a,b in zip(pts,pts[1:]): tube(bm,a,b,0.085,0.085,8)
tube(bm,(0,0.8,-0.72),(0,-0.45,-0.76),0.12,0.07)
for i in range(8): ell(bm,(0,0.95-i*0.3,0.76),(0.17,0.12,0.17),2)
def chest_def(q,n):
    q=dent(q,n,(0,-1.0,-0.6),0.75,0.35)
    q=dent(q,n,(0.55,-0.1,-0.85),0.28,0.22,(1,1.4,1))  # felszakadt seb
    return q
objs['Chest']=finish('MM_Chest',bm,0.05,8000,chest_def,0.025,5.0,SKIN)
# HAS
bm=bmesh.new()
tube(bm,(0,-1.05,0.05),(0,0,0.18),0.46,0.34); tube(bm,(0,0,0.18),(0,1.05,0),0.34,0.6)
for i in range(8): ell(bm,(0,-1.0+i*0.29,0.48),(0.16,0.12,0.17),2)
for s in (-1,1):
    for k in (0,1): tube(bm,(0.18*s+0.14*s*k,-1.0,-0.2),(0.2*s+0.2*s*k,0.95,-0.35),0.075,0.075,8)
objs['Belly']=finish('MM_Belly',bm,0.045,3000,None,0.03,6.0,SKIN)
# MEDENCE
bm=bmesh.new()
ell(bm,(0,0,0.05),(0.62,0.42,0.5))
for s in (-1,1):
    ell(bm,(0.6*s,0.18,0.05),(0.42,0.45,0.3)); tube(bm,(0.9*s,0.5,0.0),(0.15*s,-0.35,-0.45),0.12,0.14)
objs['Pelvis']=finish('MM_Pelvis',bm,0.05,2500,None,0.03,5.0,DARK)
# VEGTAGOK: hossz a Z tengelyen (-0.5..0.5), csontos izuletekkel
def limb(name,r_end,r_mid,r_end2,color,tris):
    bm=bmesh.new()
    # hosszu csont 4 egyseg hosszan, utana normalizaljuk
    tube(bm,(0,0,-2),(0,0,-0.2),r_end*0.75,r_mid); tube(bm,(0,0,-0.2),(0,0,2),r_mid,r_end2*0.75)
    ell(bm,(0,0,-1.95),(r_end,r_end,r_end*1.2)); ell(bm,(0,0,1.95),(r_end2,r_end2,r_end2*1.2))
    for k,(x,y) in enumerate([(1,0.3),(-0.8,0.7),(-0.2,-1)]):
        tube(bm,(x*r_mid*0.7,y*r_mid*0.7,-1.7),(x*r_mid*1.25,y*r_mid*1.25,-0.4),0.05,r_mid*0.45,8)
        tube(bm,(x*r_mid*1.25,y*r_mid*1.25,-0.4),(x*r_mid*0.5,y*r_mid*0.5,1.7),r_mid*0.45,0.05,8)
    o=finish(name,bm,0.04,tris,None,0.035,5.0,color)
    for v in o.data.vertices: v.co.z/=4.3
    return o
objs['UpperArm']=limb('MM_UpperArm',0.33,0.2,0.3,SKIN,2200)
objs['ForeArm']=limb('MM_ForeArm',0.27,0.15,0.2,SKIN,2200)
objs['Thigh']=limb('MM_Thigh',0.46,0.3,0.38,DARK,2200)
objs['Shin']=limb('MM_Shin',0.34,0.18,0.23,SKIN,2200)
# KEZ es LABFEJ
bm=bmesh.new()
ell(bm,(0,0.02,0),(0.36,0.2,0.3))
for i in range(4):
    x=(i-1.5)*0.23
    tube(bm,(x*0.4,0.05,0.25),(x,-0.05,-0.15),0.1,0.12); ell(bm,(x,-0.02,-0.18),(0.14,0.15,0.14),2)
tube(bm,(0,0.05,0.3),(0,0.1,0.45),0.17,0.15)
objs['Hand']=finish('MM_Hand',bm,0.03,2000,None,0.02,8.0,SKIN)
bm=bmesh.new()
ell(bm,(0,0,0.35),(0.3,0.2,0.3))
for i in range(3):
    x=(i-1)*0.26
    tube(bm,(x*0.3,0,0.35),(x,-0.04,-0.45),0.16,0.1); tube(bm,(x,-0.04,-0.45),(x*1.15,-0.12,-0.8),0.09,0.01)
objs['Foot']=finish('MM_Foot',bm,0.03,1800,None,0.02,7.0,DARK)
# CSUKLYA es KOPENY: szakadt vaszon
def cloth(name,fn,nu,nv,hole):
    bm=bmesh.new()
    g=[[bm.verts.new(fn(i/nu,j/nv)) for j in range(nv+1)] for i in range(nu+1)]
    for i in range(nu):
        for j in range(nv):
            c=(g[i][j].co+g[i+1][j+1].co)/2
            if hole(i/nu,j/nv,c): continue
            bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bm.normal_update()
    o=new_obj(name,bm)
    m=o.modifiers.new('s','SOLIDIFY'); m.thickness=0.05; m.offset=0; apply(o,m)
    mat=bpy.data.materials.new(name); mat.use_nodes=True
    b=mat.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*CLOTH,1); b.inputs['Roughness'].default_value=0.95
    o.data.materials.append(mat)
    for f in o.data.polygons: f.use_smooth=True
    return o
def hood(u,v):
    a=math.radians(-140)+u*math.radians(280)   # 0 = hatul
    b=v  # 0 = elso perem, 1 = tarko
    fold=noise.noise(V((u*14,v*3,0)))*0.1
    rx=(1.34+fold)*(1-0.55*b**2.2); ry=(1.36+fold)*(1-0.5*b**2.2)
    z=-0.82+b*2.35+noise.noise(V((u*9,v*9,3)))*0.08
    y=0.2+math.cos(a)*ry-0.45*b*b
    if abs(u-0.5)>0.33: y-= (abs(u-0.5)-0.33)*3.2*(1-b*0.5)
    return V((math.sin(a)*rx,y,z+(0.12*(1-b) if abs(u-0.5)<0.06 else 0)*-2.5))
objs['Hood']=cloth('MM_Hood',hood,44,18,lambda u,v,c: (v<0.07 and noise.noise(V((u*30,0,0)))>0.15) or noise.noise(c*3.1)>0.55)
def cape(u,v):
    a=math.radians(-118)+u*math.radians(236)
    w=1.45+v*0.55
    fold=math.sin(u*38+noise.noise(V((u*5,v,0)))*3)*0.13*(0.3+v)
    y=1.15-v*4.1-(1-math.cos(a))*0.25*(1-v)
    y+=noise.noise(V((u*24,v*2,7)))*0.5*v*v
    return V((math.sin(a)*(w+fold),y,0.1+math.cos(a)*(0.88+v*0.35+fold)))
objs['Cloak']=cloth('MM_Cloak',cape,56,34,lambda u,v,c: (v>0.62 and noise.noise(V((u*26,v*3.5,0)))>0.25-(v-0.62)) or noise.noise(c*2.2)>0.5)
# meretek + FBX
meta={}
for k,o in objs.items():
    co=[v.co for v in o.data.vertices]
    lo=V((min(c.x for c in co),min(c.y for c in co),min(c.z for c in co)))
    hi=V((max(c.x for c in co),max(c.y for c in co),max(c.z for c in co)))
    size=hi-lo; ctr=(hi+lo)/2
    tris=sum(len(p.vertices)-2 for p in o.data.polygons)
    meta[o.name]=dict(size=[round(x,3) for x in size],center=[round(x,3) for x in ctr],tris=tris)
    for v in o.data.vertices: v.co-=ctr
x=0
for o in objs.values():
    o.location=(x,0,0); x+=4
bpy.ops.export_scene.fbx(filepath='MonsterMeshes.fbx',use_selection=False,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=False,apply_unit_scale=True,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=True)
json.dump(meta,open('meta.json','w'))
print(json.dumps(meta))
# OSSZERAKOTT ELONEZET
for o in objs.values(): o.location=(0,0,0)
def place(src,pos,scale=(1,1,1),rot=None,center=None):
    o=src.copy(); o.data=src.data; bpy.context.collection.objects.link(o)
    M=Matrix.Translation(V(pos)) @ (rot or Matrix.Identity(4)) @ Matrix.Translation(V(center or meta[src.name]['center'])) @ Matrix.Diagonal((*scale,1))
    # Roblox (Y fel) -> Blender (Z fel)
    o.matrix_world=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1))) @ M
    return o
def bone(src,a,b,w=1.0):
    a,b=V(a),V(b); d=b-a
    rot=(-d).to_track_quat('Z','Y').to_matrix().to_4x4()
    place(src,(a+b)/2,(w,w,d.length*1.08),rot,(0,0,0))
hip=V((0,0.3,0)); chest=hip+V((0,3,-0.5)); head=chest+V((0,2.05,-1.3))
place(objs['Pelvis'],hip); place(objs['Belly'],(hip+chest)/2); place(objs['Chest'],chest); place(objs['Cloak'],chest)
place(objs['Head'],head+V((0,0.15,0))); place(objs['Hood'],head+V((0,0.15,0)))
jr=Matrix.Rotation(math.radians(-30),4,'X')
jc=head+V((0,-0.5,0.25))
place(objs['Jaw'],jc+jr@V((0,-0.52,-0.75)),rot=jr)
for s in (-1,1):
    sh=chest+V((1.45*s,0.65,0)); hand=V((s*2.6,-1.4,-1.0)); el=sh.lerp(hand,0.5)+V((s*0.7,0,0.7))
    bone(objs['UpperArm'],sh,el); bone(objs['ForeArm'],el,hand); place(objs['Hand'],hand,(1.2,1.2,1.2))
    st=hip+V((0.65*s,-0.2,0)); ft=V((0.95*s,-3.8,0.2*s)); kn=st.lerp(ft,0.5)+V((0.3*s,0.1,-0.9))
    bone(objs['Thigh'],st,kn); bone(objs['Shin'],kn,ft); place(objs['Foot'],ft+V((0,0,-0.35)))
for o in objs.values(): o.hide_render=True
sc=bpy.context.scene
def mat(name,col,emit=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1)
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    return m
eye=mat('eye',(1,0.08,0.02),9); tooth=mat('tooth',(0.55,0.47,0.3))
def to_b(p): return V((p.x,-p.z,p.y))
for s in (-1,1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11,location=to_b(head+V((0.49*s,0.22,-0.82)))); bpy.context.object.data.materials.append(eye)
for i in range(17):
    a=(i-8)/8*1.3
    for base,up,R in ((head+V((math.sin(a)*0.92,-0.55,-0.3-math.cos(a)*0.86)),False,None),(jc+jr@V((math.sin(a)*0.8,-0.34,-0.64-math.cos(a)*0.8)),True,None)):
        ln=0.62 if i in (3,13) else 0.22+((i*7)%5)*0.06
        bpy.ops.mesh.primitive_cone_add(radius1=0.055,radius2=0,depth=ln,location=to_b(base+V((0,(ln/2 if up else -ln/2),0))),rotation=(0 if up else math.pi,0,0)); bpy.context.object.data.materials.append(tooth)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs['Color'].default_value=(0.004,0.005,0.008,1)
def light(pos,e,col,size=2):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.color=col; l.size=size
    o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=pos
    o.rotation_euler=(V((0,0,3.5))-V(pos)).to_track_quat('-Z','Y').to_euler()
light((3,9,0),650,(1,0.85,0.7)); light((-7,-3,8),900,(0.3,0.45,1)); light((7,-4,5),600,(1,0.2,0.12))
cam=bpy.data.cameras.new('c'); cam.lens=55
co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shot(name,pos,target,w_,h_):
    co.location=pos; co.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=w_,h_
    sc.render.filepath=name; bpy.ops.render.render(write_still=True)
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.device='CPU'
shot('//full.png',(6,17,4.5),(0,0,2.6),700,900)
shot('//face.png',(1.8,8.2,4.6),(0,1.5,4.9),800,700)
