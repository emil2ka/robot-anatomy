# Общие инструменты: материалы, тела вращения, провода, пластины, узлы разбора
# Оси Blender: X вправо, -Y вперёд, Z вверх, метры. Каждая деталь: дом в нуле, сдвиг при разборе в part['ex']
import bpy, json, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE=os.path.dirname(os.path.abspath(__file__))
pi=math.pi; tau=2*pi
rnd=random.Random(7)
PARTS=[]

# ---------- материалы ----------
MAT={}
def tex_twill():
    n=256; a=np.zeros((n,n,4),np.float32); a[...,3]=1
    k=n//8
    y,x=np.mgrid[0:n,0:n]; cx,cy=x//k,y//k
    warp=((cx+cy)%4)<2
    fx=(x%k)/k; fy=(y%k)/k
    v=np.where(warp,.5+.5*np.sin(pi*fx),.18+.35*np.sin(pi*fy))
    fib=.9+.1*np.sin(np.where(warp,x,y)*2.6)
    a[...,:3]=(v*fib)[...,None]
    im=bpy.data.images.new('twill',n,n,float_buffer=False); im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(a.ravel()); im.pack(); return im
def mat(name,col,rough=.4,metal=0,coat=0,bump=0,bscale=200,kind=None,emit=0,trans=0):
    if name in MAT: return MAT[name]
    m=bpy.data.materials.new(name); m.use_nodes=True
    nt=m.node_tree; N=nt.nodes; L=nt.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); I=b.inputs
    I['Base Color'].default_value=(*col,1); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.06
    if trans: I['Transmission Weight'].default_value=trans; I['IOR'].default_value=1.5
    if emit: I['Emission Color'].default_value=(*col,1); I['Emission Strength'].default_value=emit
    co=N.new('ShaderNodeTexCoord')
    if kind=='carbon':
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(45,45,45)
        t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.get('twill') or tex_twill(); t.projection='BOX'; t.projection_blend=.1
        L.new(co.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],t.inputs[0])
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.006,.007,.008,1); r.color_ramp.elements[1].color=(.07,.075,.085,1)
        L.new(t.outputs[0],r.inputs[0]); L.new(r.outputs[0],I['Base Color'])
    elif kind=='wood':
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(60,7,90)
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=3; t.inputs['Detail'].default_value=6
        L.new(co.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],t.inputs['Vector'])
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.75
        r.color_ramp.elements[0].color=(.42,.23,.09,1); r.color_ramp.elements[1].color=(.78,.55,.29,1)
        L.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0],r.inputs[0]); L.new(r.outputs[0],I['Base Color'])
    elif kind=='paint':
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=9; t.inputs['Detail'].default_value=8
        L.new(co.outputs['Object'],t.inputs['Vector'])
        mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=rough-.07; mr.inputs[4].default_value=rough+.12
        L.new(t.outputs[0],mr.inputs[0]); L.new(mr.outputs[0],I['Roughness'])
    if bump:
        t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; t.inputs['Detail'].default_value=3
        L.new(co.outputs['Object'],t.inputs['Vector'])
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.001
        L.new(t.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],I['Normal'])
    MAT[name]=m; return m
def palette():
    mat('navy',(.012,.035,.13),.30,0,.8,.03,350,'paint'); mat('navydk',(.006,.014,.045),.38,0,.4,.03,350,'paint')
    mat('red',(.55,.018,.012),.28,0,.9,.03,350,'paint'); mat('gray',(.33,.36,.39),.42,.1,.1)
    mat('white',(.8,.8,.78),.4,0,.2); mat('carbon',(.02,.02,.022),.3,0,.7,0,0,'carbon')
    mat('wood',(.6,.4,.2),.62,0,0,.12,300,'wood'); mat('alu',(.78,.79,.80),.24,1,0,.04,900); mat('aludk',(.32,.34,.36),.34,1)
    mat('steel',(.42,.43,.45),.22,1); mat('black',(.012,.012,.013),.45); mat('rubber',(.02,.02,.02),.8)
    mat('copper',(.86,.30,.10),.22,1); mat('pcb',(.004,.075,.045),.35,0,.5); mat('gold',(.95,.62,.2),.25,1)
    mat('chip',(.015,.015,.017),.35); mat('yellow',(.85,.45,.01),.4,0,.3); mat('orange',(.85,.16,.01),.45,0,.3)
    mat('wred',(.6,.01,.01),.4,0,.2); mat('wblk',(.01,.01,.01),.4,0,.2); mat('wyel',(.85,.5,.02),.4,0,.2); mat('wwht',(.75,.75,.72),.4,0,.2)
    mat('clothr',(.55,.03,.02),.85,0,0,.5,700); mat('clothw',(.78,.72,.58),.85,0,0,.5,700)
    mat('glass',(.6,.75,1),.02,0,1,0,0,None,0,.95); mat('lensdk',(.01,.012,.03),.03,0,1)
    mat('ledr',(1,.03,.02),.3,0,0,0,0,None,25); mat('ledg',(.03,1,.2),.3,0,0,0,0,None,18)
    mat('blue',(.01,.16,.55),.35,0,.3)

# ---------- сборка сеток ----------
def link(o,parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def mesh(name,v,f,ms,smooth=35,fm=None,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v],[],f)
    for m in ([ms] if isinstance(ms,str) else ms): me.materials.append(MAT[m])
    if fm: me.polygons.foreach_set('material_index',fm)
    me.validate(); me.update()
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(smooth))
    return link(bpy.data.objects.new(name,me),parent)
def bev(o,w,seg=2,ang=35):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); m.harden_normals=False; return o
def box(name,s,c,m,b=.0015,parent=None,rot=None):
    x,y,z=[k/2 for k in s]
    v=[(a*x,d*y,e*z) for a in(-1,1) for d in(-1,1) for e in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    o=mesh(name,v,f,m,30,None,parent); o.location=c
    if rot:o.rotation_euler=rot
    if b: bev(o,b)
    return o
def lathe(name,prof,c,m,axis='Z',seg=48,parent=None,fm=None):
    v=[];f=[];mi=[]
    for r,h in prof:
        for j in range(seg): a=j/seg*tau; v.append((r*math.cos(a),r*math.sin(a),h))
    for i in range(len(prof)-1):
        for j in range(seg):
            k=(j+1)%seg; f.append((i*seg+j,i*seg+k,(i+1)*seg+k,(i+1)*seg+j)); mi.append(fm[i] if fm else 0)
    o=mesh(name,v,f,m,32,mi if fm else None,parent); o.location=c
    if axis=='X': o.rotation_euler=(0,pi/2,0)
    if axis=='Y': o.rotation_euler=(-pi/2,0,0)
    return o
def cyl(name,r,h,c,m,axis='Z',seg=32,parent=None,ch=.0008):
    ch=min(ch,r*.3,h*.3)
    return lathe(name,[(0,-h/2),(r-ch,-h/2),(r,-h/2+ch),(r,h/2-ch),(r-ch,h/2),(0,h/2)],c,m,axis,seg,parent)
def tube(name,r,ri,h,c,m,axis='Z',seg=32,parent=None):
    return lathe(name,[(ri,-h/2),(r,-h/2),(r,h/2),(ri,h/2),(ri,-h/2)],c,m,axis,seg,parent)
def rod(name,a,b,r,m,parent=None,ri=None,seg=20):
    a,b=Vector(a),Vector(b); d=b-a
    o=tube(name,r,ri,d.length,(a+b)/2,m,'Z',seg,parent) if ri else cyl(name,r,d.length,(a+b)/2,m,'Z',seg,parent)
    o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
def wire(name,pts,r,m,parent=None):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=3; cu.resolution_u=8
    s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for p,q in zip(s.bezier_points,pts): p.co=q; p.handle_left_type=p.handle_right_type='AUTO'
    cu.materials.append(MAT[m]); return link(bpy.data.objects.new(name,cu),parent)
def plate(name,outer,holes,t,m,parent=None):   # плоская деталь с отверстиями в своей плоскости XY
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=t/2; cu.bevel_depth=.0003; cu.bevel_resolution=1
    for pts in [outer]+holes:
        s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
        for p,q in zip(s.points,pts): p.co=(q[0],q[1],0,1)
    cu.materials.append(MAT[m]); return link(bpy.data.objects.new(name,cu),parent)
def circ(x,y,r,n=28): return [(x+r*math.cos(i/n*tau),y+r*math.sin(i/n*tau)) for i in range(n)]
def label(name,txt,size,loc,rot,m,parent=None,align='CENTER'):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=txt; cu.size=size; cu.align_x=align; cu.align_y='CENTER'; cu.extrude=.0002
    p='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'
    if os.path.exists(p): cu.font=bpy.data.fonts.load(p,check_existing=True)
    cu.materials.append(MAT[m]); o=link(bpy.data.objects.new(name,cu),parent); o.location=loc; o.rotation_euler=rot; return o
def part(name,ex,rot=(0,0,0),t=(0,1),parent=None):  # узел разбора: сдвиг, доворот, окно времени 0..1
    e=bpy.data.objects.new('P_'+name,None); link(e,parent); e['ex']=ex; e['rot']=rot; e['t']=t; e.empty_display_size=.05
    PARTS.append(e); return e
def screw(p,parent,up=0,r=.0042,m='steel',axis=1):
    lathe('scr',[(0,0),(r*.45,0),(r*.45,.004*axis),(r,.004*axis),(r,.0065*axis),(r*.8,.0075*axis),(r*.45,.0075*axis),(r*.45,.0055*axis),(0,.0055*axis)],Vector(p)+Vector((0,0,up)),m,'Z',12,parent)
    lathe('scs',[(0,-.012*axis),(r*.45,-.011*axis),(r*.45,0)],Vector(p)+Vector((0,0,up)),m,'Z',10,parent)

def ease(x):
    x=min(1,max(0,x)); return 1-(1-x)**3*(1-x*0) if x<1 else 1
def explode(f):
    for e in PARTS:
        a,b=e['t']; k=ease((f-a)/(b-a)) if f>a else 0
        e.location=Vector(e['ex'])*k; e.rotation_euler=Euler([r*k for r in e['rot']])

def af(u,th,cam=0.):   # профиль лопасти: NACA с кривизной
    u=min(max(u,0),1); yt=5*th*(.2969*math.sqrt(u)-.1260*u-.3516*u*u+.2843*u**3-.1036*u**4); yc=4*cam*u*(1-u); return yc+yt,yc-yt
