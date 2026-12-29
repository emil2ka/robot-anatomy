# Главный экран: парящий кусок земли в разрезе. Blender -b -P diorama.py -- файл.blend idle|dive ширина лучи
import bpy,sys,os,math,random,numpy as np,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Matrix,Euler,noise
A=sys.argv[sys.argv.index('--')+1:]; MODE=A[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import kit,field,film,look_gold,sapsan,uran,obzor,pult,razved
from field import link,nn,ss,ramp,scatter,smesh
ROOT=os.path.dirname(os.path.abspath(__file__))+'/..'; R=random.Random(21)
def grab(mod,name):   # собрать машину и убрать её список деталей, чтобы не мешал следующей
    before=set(bpy.data.objects); r=mod.build(); kit.PARTS.clear(); new=[o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.name.startswith('P_'): o.name=name+'_'+o.name
    return r,new
SA,_=grab(sapsan,'s'); UR,un=grab(uran,'u'); TR=kit.TR; OB,on=grab(obzor,'o'); PU,_=grab(pult,'p'); RZ,rzn=grab(razved,'r')
# небо и солнце
SUN_AZ=232; L0=look_gold.SKY; da=math.radians(SUN_AZ)-L0['SUN_AZ']; w=bpy.data.worlds.new('w'); sc.world=w; nt,N,L=nn(w); bg=next(n for n in N if n.type=='BACKGROUND'); e=N.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(os.path.abspath(ROOT+'/work/pano.exr')); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,da); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],e.inputs[0]); L.new(e.outputs[0],bg.inputs[0])
s=bpy.data.lights.new('sun','SUN'); s.energy=L0['SUN']; s.angle=math.radians(.8); s.color=L0['WARM']; so=link(bpy.data.objects.new('sun',s)); az,h=math.radians(SUN_AZ),L0['SUN_EL']+math.radians(12); so.rotation_euler=Vector((math.sin(az)*math.cos(h),math.cos(az)*math.cos(h),math.sin(h))).to_track_quat('Z','Y').to_euler()
# глыба
X0,X1,Y0,Y1=-7.2,6.2,-3.1,3.1; BED=-2.25; WL=-.30
def bank(x,y): return ss(.55+.35*noise.noise(Vector((y*.6,1,0))),2.3+.3*noise.noise(Vector((y*.5,7,0))),x)
def top(x,y):
    q=Vector((x,y,0)); b=bank(x,y); return .06*noise.fractal(q*.7,1,2,4)*(1-b)+b*(BED+.10*noise.fractal(q*1.3+Vector((5,0,0)),1,2,5)+.018*math.sin(x*22+3*noise.noise(q*.8))*b)-.10*ss(.5,1.,math.sin(b*3.14))*0
def bottom(x,y):
    u,v=(x-X0)/(X1-X0),(y-Y0)/(Y1-Y0); c=(math.sin(math.pi*u)*math.sin(math.pi*max(.0,min(1,v*.8+.1))))**.6; q=Vector((x,y,0)); return -3.15-c*(1.1+1.5*abs(noise.fractal(q*.55+Vector((0,0,4)),1,2,5))+.8*noise.noise(q*.35))+.18*noise.noise(q*2.4)
# ось машины на поле: полоса за «Ураном»
UA=math.radians(46); UP=Vector((-3.15,.15,0)); fd=Vector((math.sin(UA),-math.cos(UA),0)); sd=Vector((math.cos(UA),math.sin(UA),0))
def lane(x,y): q=Vector((x,y,0))-UP; a,b=q.dot(fd),q.dot(sd); return ss(1.12,.95,abs(b))*ss(2.05,1.9,a)
nx,ny=620,300; v=[];f=[];mi=[]
for j in range(ny):
    y=Y0+(Y1-Y0)*j/(ny-1)
    for i in range(nx):
        x=X0+(X1-X0)*i/(nx-1); k=lane(x,y); q=Vector((x,y,0)); v.append((x,y,top(x,y)+k*(.02+.055*noise.fractal(q*4.2,1,2,5)+.02*noise.fractal(q*15,1,2,3))))
for j in range(ny-1):
    for i in range(nx-1):
        a=j*nx+i; f.append((a,a+1,a+nx+1,a+nx)); x=X0+(X1-X0)*(i+.5)/(nx-1); y=Y0+(Y1-Y0)*(j+.5)/(ny-1); mi.append(1 if lane(x,y)>.4 else (2 if bank(x,y)>.18 else 0))
sand=field.soil('sand2',(.10,.080,.052),(.30,.245,.16)); dirt=field.soil('dirt',(.040,.027,.017),(.135,.092,.058)); sod=field.soil('sod',(.055,.050,.022),(.15,.125,.05))
me=smesh('top',v,f,sod); me.materials.append(dirt); me.materials.append(sand); me.polygons.foreach_set('material_index',mi); link(bpy.data.objects.new('top',me))
# слои почвы на срезе
m=bpy.data.materials.new('strata'); nt,N,L=nn(m); b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.93; at=N.new('ShaderNodeAttribute'); at.attribute_name='deep'; g=N.new('ShaderNodeTexCoord'); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.1; n1.inputs['Detail'].default_value=10; L.new(g.outputs['Object'],n1.inputs['Vector'])
ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.42; L.new(n1.outputs[0],ad.inputs[0]); L.new(at.outputs['Fac'],ad.inputs[2]); dv=N.new('ShaderNodeMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=4.2; L.new(ad.outputs[0],dv.inputs[0]); r=N.new('ShaderNodeValToRGB'); E=r.color_ramp.elements; E[0].position=0; E[0].color=(.022,.015,.009,1); E[1].position=1; E[1].color=(.12,.105,.095,1)
for p,c in((.10,(.030,.019,.011)),(.135,(.115,.068,.036)),(.27,(.16,.092,.044)),(.30,(.30,.205,.105)),(.42,(.25,.165,.085)),(.45,(.15,.115,.085)),(.62,(.20,.165,.13)),(.66,(.085,.075,.070))): x=E.new(p); x.color=(*c,1)
L.new(dv.outputs[0],r.inputs[0]); n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=16; n2.inputs['Detail'].default_value=9; n2.inputs['Roughness'].default_value=.7; L.new(g.outputs['Object'],n2.inputs['Vector']); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.55; mr.inputs[4].default_value=1.45; L.new(n2.outputs[0],mr.inputs[0]); mu=N.new('ShaderNodeVectorMath'); mu.operation='SCALE'; L.new(r.outputs[0],mu.inputs[0]); L.new(mr.outputs[0],mu.inputs['Scale']); L.new(mu.outputs[0],b.inputs['Base Color']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.03; L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
v=[];f=[];dp=[]; NZ=70
def wall(P,out):
    b0=len(v); n=len(P)
    for (x,y) in P:
        t,bt=top(x,y)+lane(x,y)*.02,bottom(x,y)
        for k in range(NZ):
            q=k/(NZ-1); z=t+(bt-t)*q; w_=.05*noise.fractal(Vector((x*1.7,y*1.7,z*2.2)),1,2,5)*ss(0,.06,q); v.append((x+out[0]*w_,y+out[1]*w_,z)); dp.append(max(0,(t if t>-.3 else -.0)-z) if t>-.3 else .55+max(0,t-z)*1.2)
    for i in range(n-1):
        for k in range(NZ-1): a=b0+i*NZ+k; f.append((a,a+NZ,a+NZ+1,a+1))
nX,nY=520,240
wall([(X0+(X1-X0)*i/(nX-1),Y0) for i in range(nX)],(0,-1)); wall([(X1,Y0+(Y1-Y0)*i/(nY-1)) for i in range(nY)],(1,0)); wall([(X1-(X1-X0)*i/(nX-1),Y1) for i in range(nX)],(0,1)); wall([(X0,Y1-(Y1-Y0)*i/(nY-1)) for i in range(nY)],(-1,0))
b0=len(v); gx,gy=260,130
for j in range(gy):
    for i in range(gx): x=X0+(X1-X0)*i/(gx-1); y=Y0+(Y1-Y0)*j/(gy-1); v.append((x,y,bottom(x,y))); dp.append(3.4)
for j in range(gy-1):
    for i in range(gx-1): a=b0+j*gx+i; f.append((a,a+gx,a+gx+1,a+1))
me=smesh('strata',v,f,m); a=me.attributes.new('deep','FLOAT','POINT'); a.data.foreach_set('value',dp); link(bpy.data.objects.new('strata',me))
# камни: в срезе, на дне, на поле
RM=[field.soil('stone',(.075,.070,.065),(.24,.225,.205)),field.soil('stone2',(.11,.085,.06),(.30,.24,.17))]; rocks=[]
for k in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1); o=bpy.context.object; q=Vector((k*7.1,0,0))
    for p in o.data.vertices: d=p.co.normalized(); p.co=d*(1+.42*noise.fractal(d*1.2+q,1,2,3)+.05*noise.noise(d*8+q)); p.co.z*=.72
    o.data.materials.append(RM[k%2]); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); rocks.append(o.data); bpy.data.objects.remove(o)
def rock(x,y,z,s): o=link(bpy.data.objects.new('r',rocks[R.randrange(5)])); o.location=(x,y,z); o.scale=(s,s*R.uniform(.7,1.2),s*R.uniform(.6,1)); o.rotation_euler=(R.uniform(-.4,.4),R.uniform(-.4,.4),R.uniform(0,6.28))
for _ in range(210): x=R.uniform(X0+.1,X1-.1); t=top(x,Y0); lo=bottom(x,Y0); z=t-.55-(abs(lo-t)-.7)*R.random()**.6; rock(x,Y0+.02,z,R.uniform(.03,.10)*(2.3 if R.random()<.12 else 1))
for _ in range(60): y=R.uniform(Y0,Y1); t=top(X0,y); rock(X0+.02,y,t-.6-2.2*R.random(),R.uniform(.04,.16)); t=top(X1,y); rock(X1-.02,y,t-.3-1.0*R.random(),R.uniform(.03,.10))
for _ in range(120): x=R.uniform(1.5,X1-.2); y=R.uniform(Y0+.12,Y1-.12); rock(x,y,top(x,y)+.01,R.uniform(.03,.13)*(2.2 if R.random()<.10 else 1))
kit.mat('root',(.12,.075,.04),.85)
for _ in range(46):
    x=R.uniform(X0+.2,.6); z=top(x,Y0)-R.uniform(.05,.35); p=[Vector((x,Y0+.05,z))]; d=Vector((R.gauss(0,.05),-.035,-.07))
    for k in range(5): p.append(p[-1]+d+Vector((R.gauss(0,.035),R.gauss(0,.012),R.gauss(-.02,.03))))
    kit.wire('root',p,R.uniform(.003,.010),'root')
# вода
bpy.ops.mesh.primitive_cube_add(size=1); wb=bpy.context.object; wb.name='water'; x0=.35; wb.scale=(X1-x0-.004,Y1-Y0-.004,WL+3.0); wb.location=((x0+X1)/2,(Y0+Y1)/2,(WL-3.0)/2); m=bpy.data.materials.new('water'); nt,N,L=nn(m); N.clear(); o=N.new('ShaderNodeOutputMaterial'); gl=N.new('ShaderNodeBsdfGlass'); gl.inputs['IOR'].default_value=1.33; gl.inputs['Roughness'].default_value=0; tr=N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.86,.97,.97,1); lp=N.new('ShaderNodeLightPath'); mx=N.new('ShaderNodeMixShader'); L.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); L.new(gl.outputs[0],mx.inputs[1]); L.new(tr.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); va=N.new('ShaderNodeVolumeAbsorption'); va.inputs[0].default_value=(.20,.72,.76,1); va.inputs['Density'].default_value=.30; L.new(va.outputs[0],o.inputs['Volume'])
tc=N.new('ShaderNodeNewGeometry'); wv=N.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value=2.6; wv.inputs['Detail'].default_value=4; wv.inputs['Distortion'].default_value=.6; L.new(tc.outputs['Position'],wv.inputs['Vector']); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Normal'],sx.inputs[0]); gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.9; L.new(sx.outputs['Z'],gt.inputs[0]); bp=N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.06; L.new(gt.outputs[0],bp.inputs['Strength']); L.new(wv.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],gl.inputs['Normal']); wb.data.materials.append(m)
# трава и комья
T=field.tufts(R); cl=field.clods(dirt)
for k in range(6):
    P=[]
    for _ in range(5200 if k<4 else 1500):
        x=X0+.02+R.random()*(2.0-X0); y=R.uniform(Y0+.02,Y1-.02)
        if abs(x+5.75)<1.0 and abs(y+1.8)<.75 and R.random()<.8: continue
        if lane(x,y)>.12 or bank(x,y)>R.uniform(.02,.34): continue
        dn=noise.noise(Vector((x*.6,y*.6,5))); 
        if dn<-.30 and R.random()<.7: continue
        P.append((x,y,top(x,y)-.012,R.uniform(.55,1.05)*(1+.4*dn),R.uniform(0,6.28),R.gauss(0,.10),R.gauss(0,.10)))
    scatter('gr%d'%k,P,T[k])
for k in range(4):
    P=[]
    for _ in range(4200):
        x,y=R.uniform(X0,1.2),R.uniform(Y0,Y1)
        if lane(x,y)<.5: continue
        sz=.006+.034*R.random()**4; P.append((x,y,top(x,y)+.03+sz*.3,sz,R.uniform(0,6.28),R.uniform(-1,1),R.uniform(-1,1)))
    if P: scatter('cl%d'%k,P,cl[k])
# машины на местах
UR.location=UP+Vector((0,0,top(UP.x,UP.y)-.02)); UR.rotation_euler=(0,0,UA)
SA.scale=(1.75,)*3; SA.location=(.55,.4,3.35); SA.rotation_euler=(math.radians(8),math.radians(-20),math.radians(38))
OB.scale=(2.15,)*3; OB.location=(3.75,-1.25,-1.93); OB.rotation_euler=(math.radians(3),0,math.radians(-42))
for o in on:
    if o.name.startswith('teth'): o.hide_render=True; o.hide_viewport=True
bpy.context.view_layer.update(); p0=OB.matrix_world@Vector((0,.30,.45)); by=Vector((4.9,.9,WL)); kit.wire('kabel',[p0,p0+Vector((.02,.10,.25)),p0.lerp(by,.45)+Vector((.25,.1,-.10)),by+Vector((-.12,-.05,-.55)),by+Vector((0,0,-.05))],.018,'tether')
bu=link(bpy.data.objects.new('buoy',None)); bu.location=by; bu.rotation_euler=(.06,.08,0); kit.lathe('bu',[(0,-.20),(.12,-.19),(.25,-.08),(.27,.03),(.22,.12),(.09,.17),(.05,.20),(.05,.42),(0,.42)],(0,0,0),'orange','Z',48,bu); kit.rod('bm',(0,0,.4),(0,0,1.0),.012,'steel',bu); kit.cyl('bl',.04,.07,(0,0,1.02),'ledr','Z',24,bu)
for s_ in(-1,1):
    l=bpy.data.lights.new('fara','SPOT'); l.energy=420; l.spot_size=math.radians(36); l.spot_blend=.6; l.shadow_soft_size=.03; l.color=(1,.93,.8); o=link(bpy.data.objects.new('fara',l),OB); o.location=(s_*.105,-.36,.255); o.rotation_euler=Vector((-s_*.05,1,.30)).to_track_quat('Z','Y').to_euler()
PU.scale=(1.35,)*3; bpy.data.objects['p_P_ant'].location.x-=1.92; [setattr(o,'hide_render',True) for o in bpy.data.objects['p_P_ant'].children if o.name.startswith('cb')]; cb_hide=1; PU.location=(-5.75,-1.55,top(-5.75,-1.55)); PU.rotation_euler=(0,0,math.radians(-12))
RZ.scale=(1.45,)*3; RZ.location=(-3.15,-2.38,top(-3.15,-2.38)+.02); RZ.rotation_euler=(0,0,math.radians(58))
# облака рядом с самолётом
m=bpy.data.materials.new('cl'); nt,N,L=nn(m); N.clear(); o=N.new('ShaderNodeOutputMaterial'); vs=N.new('ShaderNodeVolumeScatter'); a=N.new('ShaderNodeAttribute'); a.attribute_name='density'; k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=3.2; L.new(a.outputs['Fac'],k.inputs[0]); L.new(k.outputs[0],vs.inputs['Density']); vs.inputs['Color'].default_value=(.998,.998,.998,1); vs.inputs['Anisotropy'].default_value=.3; L.new(vs.outputs[0],o.inputs['Volume'])
for i,x,y,z,c,rr in((4,-4.6,1.9,3.0,.26,.4),(2,4.7,2.0,3.4,.24,2.2),(5,1.0,3.0,2.55,.25,4.)):
    vv=bpy.data.volumes.new('v%d'%i); vv.filepath=os.path.abspath(f'{ROOT}/work/clouds/c{i}.vdb'); vv.materials.append(m); q=link(bpy.data.objects.new('cloud',vv)); q.location=(x,y,z); q.scale=(c,c,c*.9); q.rotation_euler=(0,0,rr)
for x_,y_,z_,e_ in((1.75,-1.6,-1.2,55),(4.6,.8,-1.3,45)):
    l=bpy.data.lights.new('fill','POINT'); l.energy=e_; l.shadow_soft_size=.5; l.color=(.55,.95,1); o=link(bpy.data.objects.new('fill',l)); o.location=(x_,y_,z_); o.visible_camera=False; o.visible_glossy=False; o.visible_transmission=False
# комья и вращение
CL=field.Clods(cl,130); hold=link(bpy.data.objects.new('hold',None)); hold.location=UR.location; hold.rotation_euler=UR.rotation_euler
for c in CL.O: c[0].parent=hold
SP=next(o for o in un if o.name.startswith('screw_rotor')); PR=[o for o in bpy.data.objects if o.name in('s_P_prop',)]; SC=[o for o in on if o.name.startswith('screw_')]
F=film.Film(sc,'dio',(-5.2,-23.6,6.9),(-2.35,0,.12),38,0,11); C1,T1=F.C1,F.T1; F.cam.dof.use_dof=False
AN={'sapsan':SA.matrix_world@Vector((0,0,.1)),'uran':UR.matrix_world@Vector((0,-.4,1.0)),'obzor':OB.matrix_world@Vector((0,0,.2))}
bpy.context.view_layer.update(); AN={'sapsan':SA.matrix_world@Vector((0,0,.1)),'uran':UR.matrix_world@Vector((0,-.4,1.0)),'obzor':OB.matrix_world@Vector((0,0,.2)),'pult':PU.matrix_world@Vector((0,.2,1.1)),'razved':RZ.matrix_world@Vector((0,0,.35))}
def cam_idle(u): d=Matrix.Rotation(math.radians(5.5)*math.sin(u*math.tau),3,'Z')@(C1-T1); return T1+d+Vector((0,0,.35*math.cos(u*math.tau)))
def live(f,t):
    CL.put(t,lambda q:0,f); SP.rotation_euler=(t*21,0,0); SP.keyframe_insert('rotation_euler',frame=f)
    for i,o in enumerate(SC): o.rotation_euler=(0,t*11*(1 if i%2 else -1),0); o.keyframe_insert('rotation_euler',frame=f)
    SA.location.z=3.35+.05*math.sin(t*math.tau/4); SA.keyframe_insert('location',frame=f)
sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.4
if MODE=='idle':
    N_=96; sc.frame_start,sc.frame_end=1,N_
    for f in range(1,N_+1): F.aim(f,cam_idle((f-1)/N_),T1,38,0); live(f,(f-1)/24)
else:
    K=30; sc.frame_start,sc.frame_end=1,K*5; EN={'sapsan':(Vector((-1.1,-2.6,1.9)),30),'uran':(Vector((1.35,-3.0,.55)),30),'obzor':(Vector((-.55,-1.95,.18)),32),'pult':(Vector((.10,-1.15,.12)),32),'razved':(Vector((.95,-1.75,.22)),32)}
    for g,n in enumerate(('sapsan','razved','uran','obzor','pult')):
        off,ln=EN[n]
        for i in range(K):
            k=(i/(K-1)); k=k*k*(1.9-.9*k); F.aim(1+g*K+i,cam_idle(0).lerp(AN[n]+off,k),T1.lerp(AN[n],film.smooth(min(1,i/(K-1)*1.5))),38+(ln-38)*k,0); live(1+g*K+i,(i)/24)
sc.render.resolution_x,sc.render.resolution_y=1600,900; from bpy_extras.object_utils import world_to_camera_view as w2c; out={n:[] for n in AN}
for f in range(sc.frame_start,sc.frame_end+1):
    sc.frame_set(f)
    for n,p in AN.items(): q=w2c(sc,F.co,p); out[n].append([round(q.x,4),round(1-q.y,4)])
json.dump(out,open(f'{ROOT}/work/labels_dio_{MODE}.json','w'))
F.save(A[0],int(A[2]),int(A[3]),.60,10,3,.025); sc.cycles.volume_bounces=4
