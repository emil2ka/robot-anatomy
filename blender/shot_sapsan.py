# Сцена фильма: Blender -b -P shot_sapsan.py -- файл.blend fly|orbit ширина лучи
# fly: 1-48 полёт, 49-60 время замирает, 56-132 разлёт. orbit: 72 кадра вокруг застывшего самолёта
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Euler,Matrix
A=sys.argv[sys.argv.index('--')+1:]; MODE=A[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import sapsan,kit,look_gold
ROOT=os.path.dirname(os.path.abspath(__file__))+'/..'
R=sapsan.build()
L=look_gold.SKY
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
e=nt.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(os.path.abspath(ROOT+'/work/pano.exr')); nt.links.new(e.outputs[0],bg.inputs[0])
try: w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=1024
except Exception: pass
s=bpy.data.lights.new('sun','SUN'); s.energy=L['SUN']; s.angle=math.radians(.8); s.color=L['WARM']; so=bpy.data.objects.new('sun',s); sc.collection.objects.link(so)
a,h=L['SUN_AZ'],L['SUN_EL']; so.rotation_euler=Vector((math.sin(a)*math.cos(h),math.cos(a)*math.cos(h),math.sin(h))).to_track_quat('Z','Y').to_euler()
# винт и колокол мотора крутятся вокруг своей оси
SPIN=[]
for n in('prop','bell'):
    P=bpy.data.objects['P_'+n]; q=bpy.data.objects.new('spin_'+n,None); sc.collection.objects.link(q); q.parent=P; q.location=(0,0,.010)
    for ch in list(P.children):
        if ch is q: continue
        ch.parent=q; ch.matrix_parent_inverse=Matrix.Translation((0,0,-.010))
    SPIN.append(q)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=1e4; cam.clip_start=.03
cam.dof.use_dof=True; cam.dof.aperture_fstop=5.6
TILT=(math.radians(13),math.radians(-15),0); T1=Vector((.06,.05,.14)); C1=Vector((-2.7,-4.05,.62))
def smooth(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
def aim(f,pos,tg,lens,roll,sh=0):
    co.location=pos; q=(tg-pos).to_track_quat('-Z','Y'); co.rotation_mode='QUATERNION'; r=q@Euler((0,0,roll)).to_quaternion()
    if f>sc.frame_start and co.rotation_quaternion.dot(r)<0: r.negate()
    co.rotation_quaternion=r; cam.lens=lens; cam.dof.focus_distance=(tg-pos).length*.93
    co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_quaternion',frame=f); cam.keyframe_insert('lens',frame=f); cam.shift_x=sh; cam.keyframe_insert('shift_x',frame=f); cam.dof.keyframe_insert('focus_distance',frame=f)
if MODE=='fly':
    sc.frame_start,sc.frame_end=1,132; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5
    pol=lambda az,r,z:Vector((r*math.sin(az),r*math.cos(az),z)); az1=math.atan2(C1.x,C1.y); r1=math.hypot(C1.x,C1.y); ang=0.
    for f in range(1,133):
        k=smooth((f-1)/118); az=az1+math.radians(-128)*(1-k); r=2.95+(r1-2.95)*k; z=1.35-.73*k+.25*math.sin(math.pi*k)
        aim(f,pol(az,r,z),Vector((0,.02,.02)).lerp(T1,k),30+8*k,math.radians(6-11*k))
        fr=1-smooth((f-46)/12); ang+=1.93*fr      # обороты гаснут: время замирает
        for q in SPIN: q.rotation_euler=(0,ang,0); q.keyframe_insert('rotation_euler',frame=f)
        b=smooth((f-1)/52); t=f/24; R.rotation_euler=(TILT[0]*b+.012*math.sin(t*3.1)*fr,TILT[1]*b+.02*math.sin(t*2.3)*fr,0); R.location=(0,0,.015*math.sin(t*2.7)*fr); R.keyframe_insert('rotation_euler',frame=f); R.keyframe_insert('location',frame=f)
        if f>=55:
            kit.explode((f-55)/75)
            for p in kit.PARTS: p.keyframe_insert('location',frame=f); p.keyframe_insert('rotation_euler',frame=f)
        elif f==1:
            kit.explode(0)
            for p in kit.PARTS: p.keyframe_insert('location',frame=f); p.keyframe_insert('rotation_euler',frame=f)
elif MODE=='zoom':
    from mathutils import Quaternion
    R.rotation_euler=TILT; kit.explode(1); bpy.context.view_layer.update()
    def center(names):
        P=[]
        for n in names:
            for o in bpy.data.objects['P_'+n].children_recursive:
                if o.type in('MESH','CURVE','FONT'): P+=[o.matrix_world@Vector(b) for b in o.bound_box]
        lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); return (lo+hi)/2,(hi-lo).length
    G=[('brain',['battery','avionics','chute'],(-.55,-1.0,.62),46,1.55),('wing',['ribsR','servoR0','servoR1'],(.72,-1.0,.20),34,.92),('motor',['stator','bell','prop'],(-1.0,-.42,.30),44,1.38),('camera',['cam1','cam2','cam3','camera'],(-.60,-1.0,.10),50,2.45)]
    N=30; sc.frame_start,sc.frame_end=1,N*len(G)
    for g,(n,names,dr,lens,k_) in enumerate(G):
        T2,size=center(names); C2=T2+Vector(dr).normalized()*size*k_
        print('GROUP',n,[round(x,2) for x in T2],round(size,2))
        for i in range(N):
            k=smooth(i/(N-1)); pos=C1.lerp(C2,k)+Vector((-.35,-.25,.18))*math.sin(math.pi*k)*.6; aim(1+g*N+i,pos,T1.lerp(T2,smooth(min(1,i/(N-1)*1.25))),38+(lens-38)*k,math.radians(-5*(1-k)),(-.09,-.08,-.04,-.11)[g]*k)
else:
    N=72; sc.frame_start,sc.frame_end=1,N; R.rotation_euler=TILT; kit.explode(1); d=C1-T1
    for f in range(1,N+1): aim(f,T1+Matrix.Rotation((f-1)/N*2*math.pi,3,'Z')@d,T1,38,math.radians(-5))
# точки подписей на экране для страницы: x,y (0..1), дальность
from bpy_extras.object_utils import world_to_camera_view as w2c
import json
LAB=['shellU','avionics','battery','chute','cover','bhatch','phatch','frame','shellD','camera','cam1','cam2','cam3','antenna','nose','mount','stator','bell','prop','spinner','skinUL','ribsL','sparL','servoL0','servoL1','elevonL','skinDL','skinUR','ribsR','sparR','servoR0','servoR1','elevonR','skinDR']
if MODE!='fly':
    sc.render.resolution_x,sc.render.resolution_y=1600,900; bpy.context.view_layer.update(); PT={}
    for n in LAB:
        o_=bpy.data.objects['P_'+n]; own=[o for o in o_.children_recursive if o.type in('MESH','CURVE') and (o.parent==o_ or o.parent.name.startswith('spin'))]
        P=[o.matrix_world@Vector(b) for o in own for b in o.bound_box]
        if P: PT[n]=Vector([(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in range(3)])
    out={n:[] for n in PT}
    for f in range(sc.frame_start,sc.frame_end+1):
        sc.frame_set(f)
        for n,p in PT.items(): v=w2c(sc,co,p); out[n].append([round(v.x,4),round(1-v.y,4),round(v.z,2)])
    json.dump(out,open(ROOT+'/work/labels_'+MODE+'.json','w'))
sc.render.engine='CYCLES'; c=sc.cycles; c.device='GPU'; c.samples=int(A[3]); c.use_denoising=True; c.denoiser='OPTIX' if False else c.denoiser; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
try: c.denoising_prefilter='FAST'
except Exception: pass
c.max_bounces=8; c.transmission_bounces=8; c.glossy_bounces=5; c.diffuse_bounces=3; c.sample_clamp_indirect=10; c.caustics_reflective=False; c.caustics_refractive=False
sc.render.use_persistent_data=True
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.55
W=int(A[2]); r=sc.render; r.fps=24; r.resolution_x=W; r.resolution_y=W*9//16; r.image_settings.file_format='JPEG'; r.image_settings.quality=94
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[0]),compress=True); print('SAVED',MODE,os.path.getsize(A[0])//1024,'KB')
