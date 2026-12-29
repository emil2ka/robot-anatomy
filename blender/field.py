# Степь на закате: небо из панорамы, холмы, трава, вспаханная полоса, комья, пыль, знаки «МИНЫ»
import bpy,math,random,os,numpy as np
from mathutils import Vector,noise,Matrix,Euler
import kit,look_gold
ROOT=os.path.dirname(os.path.abspath(__file__))+'/..'
def link(o,p=None): bpy.context.scene.collection.objects.link(o); o.parent=p; return o
def nn(m): m.use_nodes=True; nt=m.node_tree; return nt,nt.nodes,nt.links
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def H(x,y):
    r=math.hypot(x,y); v=Vector((x,y,0)); return .05*noise.noise(v*.35)*ss(1.5,5,r)+.5*noise.noise(v*.045+Vector((3,1,0)))*ss(9,45,r)+(noise.fractal(v*.0021+Vector((1.7,4.2,0)),1,2,5)*62+30)*ss(150,1300,r)
def ramp(N,L,src,c0,c1,p0,p1):
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c0,1); r.color_ramp.elements[1].color=(*c1,1); r.color_ramp.elements[0].position=p0; r.color_ramp.elements[1].position=p1; L.new(src,r.inputs[0]); return r.outputs[0]
def soil(name,c0,c1,far=None):
    m=bpy.data.materials.new(name); nt,N,L=nn(m); b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.92; c=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=.35 if far else 5; a.inputs['Detail'].default_value=12; a.inputs['Roughness'].default_value=.65; L.new(c.outputs['Object'],a.inputs['Vector']); L.new(ramp(N,L,a.outputs[0],c0,c1,.34,.68),b.inputs['Base Color'])
    g=N.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=48; g.inputs['Detail'].default_value=9; L.new(c.outputs['Object'],g.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.02; L.new(g.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    if far:   # воздушная дымка: дальние холмы уходят в цвет горизонта
        o=next(x for x in N if x.type=='OUTPUT_MATERIAL'); cd=N.new('ShaderNodeCameraData'); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(*far,1); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=-1/1500; L.new(cd.outputs['View Distance'],k.inputs[0]); x=N.new('ShaderNodeMath'); x.operation='EXPONENT'; L.new(k.outputs[0],x.inputs[0]); mx=N.new('ShaderNodeMixShader'); L.new(x.outputs[0],mx.inputs[0]); L.new(e.outputs[0],mx.inputs[1]); L.new(b.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    return m
def smesh(name,v,f,m,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(m); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); return me
def scatter(name,pts,child):   # много копий: по одной на треугольник (место, поворот, размер)
    V=[];F=[]
    for x,y,z,s,a,tx,ty in pts:
        k=len(V); M=Matrix.Translation((x,y,z))@Euler((tx,ty,a)).to_matrix().to_4x4(); q=s*.8774
        V+=[tuple(M@Vector((q*math.cos(t),q*math.sin(t),0))) for t in(0,2.0944,4.18879)]; F.append((k,k+1,k+2))
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); o=link(bpy.data.objects.new(name,me)); o.instance_type='FACES'; o.use_instance_faces_scale=True; o.instance_faces_scale=1; o.show_instancer_for_render=False; c=link(bpy.data.objects.new(name+'c',child),o); return o
def clods(dirt):
    clod=[]
    for k in range(4):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1); o=bpy.context.object; q=Vector((k*9.1,2,0))
        for p in o.data.vertices: d=p.co.normalized(); p.co=d*(1+.45*noise.fractal(d*1.3+q,1,2,4)+.10*noise.noise(d*7+q)); p.co.z*=.8
        o.data.materials.append(dirt); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); clod.append(o.data); bpy.data.objects.remove(o)
    return clod
def tufts(R):
    gm=bpy.data.materials.new('grass'); nt,N,L=nn(gm); N.clear(); o=N.new('ShaderNodeOutputMaterial'); d=N.new('ShaderNodeBsdfDiffuse'); t=N.new('ShaderNodeBsdfTranslucent'); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.42; oi=N.new('ShaderNodeObjectInfo'); c=N.new('ShaderNodeValToRGB'); E=c.color_ramp.elements; E[0].color=(.085,.105,.022,1); E[1].color=(.46,.34,.13,1); E[1].position=.8; x=E.new(.4); x.color=(.24,.21,.055,1); L.new(oi.outputs['Random'],c.inputs[0]); L.new(c.outputs[0],d.inputs[0]); L.new(c.outputs[0],t.inputs[0]); L.new(d.outputs[0],mx.inputs[1]); L.new(t.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0])
    T=[]
    for k in range(6):
        v=[];f=[]
        for b in range(46):
            a0=R.uniform(0,6.28); r0=.075*math.sqrt(R.random()); hh=R.uniform(.45,1)*(.23 if k<4 else .36); w0=R.uniform(.0016,.0030); ln=R.uniform(.10,.75)*hh; da_=a0+R.gauss(0,.9); u=Vector((-math.sin(da_),math.cos(da_),0)); b0=len(v); n=5
            for i in range(n):
                q=i/(n-1); p=Vector((r0*math.cos(a0)+ln*q*q*math.cos(da_),r0*math.sin(a0)+ln*q*q*math.sin(da_),hh*(q-.18*q*q))); wd=w0*(1-q**2.2)+.0002; v+=[tuple(p-u*wd),tuple(p+u*wd)]
            f+=[(b0+2*i,b0+2*i+1,b0+2*i+3,b0+2*i+2) for i in range(n-1)]
            if k>3 and b<9: # колоски
                p=Vector(v[-1]); b1=len(v); v+=[tuple(p+Vector(c)*.0022) for c in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0))]+[tuple(p+Vector((0,0,.034)))]; f+=[(b1,b1+2,b1+4),(b1+2,b1+1,b1+4),(b1+1,b1+3,b1+4),(b1+3,b1,b1+4)]
        T.append(smesh('tuft',v,f,gm))
    return T
def build(sc,SUN_AZ=268,C=(0,0),skip=lambda x,y:False):
    R=random.Random(8); L0=look_gold.SKY; da=math.radians(SUN_AZ)-L0['SUN_AZ']
    w=bpy.data.worlds.new('w'); sc.world=w; nt,N,L=nn(w); bg=next(n for n in N if n.type=='BACKGROUND'); im=bpy.data.images.load(os.path.abspath(ROOT+'/work/pano.exr')); e=N.new('ShaderNodeTexEnvironment'); e.image=im; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,da); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],e.inputs[0]); L.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.15
    try: w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=1024
    except Exception: pass
    W,Hh=im.size; a=np.empty(W*Hh*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(Hh,W,4); far=[float(c)*.95 for c in a[int(Hh*(.5+.8/180)):int(Hh*(.5+2/180)),::16,:3].mean((0,1))]; print('HAZE',[round(c,2) for c in far])
    s=bpy.data.lights.new('sun','SUN'); s.energy=L0['SUN']*.95; s.angle=math.radians(.8); s.color=L0['WARM']; so=link(bpy.data.objects.new('sun',s)); az,h=math.radians(SUN_AZ),L0['SUN_EL']+math.radians(4); so.rotation_euler=Vector((math.sin(az)*math.cos(h),math.cos(az)*math.cos(h),math.sin(h))).to_track_quat('Z','Y').to_euler()
    # земля до горизонта
    rs=[0]+[.35*1.072**i for i in range(142)]; S=300; v=[(0,0,-.15)];f=[]
    lane=lambda x,y: abs(x)<1.02 and -1.9<y<60
    for r in rs[1:]:
        for j in range(S): t=j/S*math.tau; x,y=r*math.cos(t),r*math.sin(t); v.append((x,y,H(x,y)-(.16 if lane(x,y) else 0)))
    for j in range(S): f.append((0,1+j,1+(j+1)%S))
    for i in range(len(rs)-2):
        for j in range(S): f.append((1+i*S+j,1+(i+1)*S+j,1+(i+1)*S+(j+1)%S,1+i*S+(j+1)%S))
    link(bpy.data.objects.new('ground',smesh('ground',v,f,soil('steppe',(.10,.085,.035),(.27,.215,.085),far))))
    # вспаханная полоса
    dirt=soil('dirt',(.040,.027,.017),(.135,.092,.058)); nx,ny=150,900; v=[];f=[]
    for j in range(ny):
        y=-2.05+(j/ny)**1.25*34
        for i in range(nx):
            x=-1.2+2.4*i/(nx-1); q=Vector((x,y,0)); ed=ss(1.2,.93,abs(x))*ss(-2.05,-1.85,y); z=.012+ed*(.030+.050*noise.fractal(q*4.2,1,2,5)+.022*noise.fractal(q*17,1,2,3))+.05*ss(.80,.98,abs(x))*ss(1.2,1.0,abs(x))*(1+noise.noise(q*3))
            if y>.9 and .55<abs(x)<.93: z=z*.35-.012+.016*(math.sin(y/.082*math.tau)>.2)
            v.append((x,y,z+H(x,y)))
    for j in range(ny-1):
        for i in range(nx-1): k=j*nx+i; f.append((k,k+1,k+nx+1,k+nx))
    link(bpy.data.objects.new('lane',smesh('lane',v,f,dirt)))
    clod=clods(dirt)
    for k in range(4):
        P=[]
        for _ in range(2600):
            y=-2.4+R.random()**1.4*24; x=R.gauss(0,.62); x=max(-1.7,min(1.7,x)); sz=.006+.030*R.random()**4; P.append((x,y,H(x,y)+.03+sz*.3,sz,R.uniform(0,6.28),R.uniform(-1,1),R.uniform(-1,1)))
        scatter('cl%d'%k,P,clod[k])
    # трава
    T=tufts(R)
    for k in range(6):
        P=[]
        for _ in range(17000 if k<4 else 5000):
            r=(1.2 if C==(0,0) else .05)+R.random()**1.75*46; a_=R.uniform(0,6.283); x,y=C[0]+r*math.cos(a_),C[1]+r*math.sin(a_)
            if skip(x,y): continue
            if (abs(x)<1.0+.12*noise.noise(Vector((0,y*2,0))) and y>-2.0): continue
            dn=noise.noise(Vector((x*.5,y*.5,5))); 
            if dn<-.32 and R.random()<.8: continue
            P.append((x,y,H(x,y)-.012,R.uniform(.65,1.35)*(1+.35*dn)*(1+r*.012),R.uniform(0,6.28),R.gauss(0,.10),R.gauss(0,.10)))
        scatter('gr%d'%k,P,T[k])
    # знаки и лента
    kit.mat('tapew',(.80,.80,.77),.4,0,.2); kit.mat('taper',(.62,.015,.012),.4,0,.2); kit.mat('post',(.36,.25,.14),.8); PO=[(3.3,-7.5+3.4*k) for k in range(9)]+[(3.3-2.8*k,23) for k in range(1,5)]
    for i,(x,y) in enumerate(PO):
        z=H(x,y); kit.rod('po',(x,y,z-.1),(x+R.gauss(0,.03),y+R.gauss(0,.03),z+1.05),.020,'post')
        if i%2==0 and i<9:
            g=link(bpy.data.objects.new('sg',None)); g.location=(x-.028,y,z+.80); g.rotation_euler=(pi_/2,0,-pi_/2+R.gauss(0,.12)); tr=[(-.21,.17),(.21,.17),(0,-.20)]; kit.plate('sgn',tr,[],.004,'taper',g); kit.label('sgt','МИНЫ',.115,(0,.095,.0035),(0,0,0),'white',g)
        if i+1<len(PO):
            x1,y1=PO[i+1]; z1=H(x1,y1); n=22; v=[];f=[];mi=[]
            for j in range(n+1): t=j/n; zz=(z*(1-t)+z1*t)+.96-.16*4*t*(1-t); tw=.5*math.sin(t*9+i); p=Vector((x+(x1-x)*t,y+(y1-y)*t,zz)); u=Vector((math.sin(tw)*.03,0,math.cos(tw)*.03)); v+=[p-u,p+u]
            for j in range(n): f.append((2*j,2*j+1,2*j+3,2*j+2)); mi.append(j%2)
            kit.mesh('tape',v,f,['tapew','taper'],35,mi)
    return clod
pi_=math.pi
def dust(R_):   # пыль за ротором
    m=bpy.data.materials.new('dustv'); nt,N,L=nn(m); N.clear(); o=N.new('ShaderNodeOutputMaterial'); s=N.new('ShaderNodeVolumeScatter'); a=N.new('ShaderNodeAttribute'); a.attribute_name='density'; k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=.17; L.new(a.outputs['Fac'],k.inputs[0]); L.new(k.outputs[0],s.inputs['Density']); s.inputs['Color'].default_value=(.80,.66,.50,1); s.inputs['Anisotropy'].default_value=.45; L.new(s.outputs[0],o.inputs['Volume'])
    for i,x,y,z,c,r in((0,.55,-2.5,.03,.17,1.),(2,1.35,-1.5,.03,.19,2.6),(1,-.6,-2.75,.02,.12,4.),(3,.9,1.7,.0,.20,.3),(5,-.1,3.6,.0,.26,5.)):
        v=bpy.data.volumes.new('d%d'%i); v.filepath=os.path.abspath(f'{ROOT}/work/clouds/c{i}.vdb'); v.materials.append(m); q=link(bpy.data.objects.new('dust',v),R_ if y<0 else None); q.location=(x,y,z); q.scale=(c,c,c*.85); q.rotation_euler=(0,0,r)
SIM=[0.]
def sim(f,fr): SIM[0]+=fr(f)/24; return SIM[0]
class Clods:   # комья из-под ротора, летят по баллистике и замирают вместе со временем
    def __init__(s,clod,n=330):
        R=random.Random(12); s.O=[]
        for i in range(n):
            o=link(bpy.data.objects.new('fly',clod[i%4])); v=Vector((R.gauss(0,.55),-R.uniform(.5,4.4),R.uniform(1.3,4.6))); sz=.007+.038*R.random()**3.2; T=2*v.z/9.8+.05; s.O.append((o,Vector((R.uniform(-.86,.86),-2.12,.08)),v,sz,T,R.uniform(0,T),Vector((R.uniform(-9,9),R.uniform(-9,9),R.uniform(-9,9)))))
    def put(s,t,Y,key=None):   # Y(время) — где была машина в момент броска
        for o,p,v,sz,T,ph,w in s.O:
            a=(t+ph)%T; q=p+Vector((0,Y(t-a),0))+v*a+Vector((0,0,-4.9*a*a)); k=min(1,a/.05,(T-a)/.05); o.location=q; o.rotation_euler=w*a; o.scale=[sz*max(.001,k)]*3
            if key is not None:
                for pth in('location','rotation_euler','scale'): o.keyframe_insert(pth,frame=key)
