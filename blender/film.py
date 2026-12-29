# Общая съёмка машины: fly (работа -> время замирает -> разлёт), orbit (вращение), zoom (подлёты к группам) + координаты подписей
import bpy,os,math,json
from mathutils import Vector,Euler,Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
import kit
ROOT=os.path.dirname(os.path.abspath(__file__))+'/..'
def smooth(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
class Film:
    def __init__(s,sc,name,C1,T1,lens=38,roll=-4,fstop=5.6):
        s.sc,s.name,s.C1,s.T1,s.lens,s.roll,s.sh,s.org=sc,name,Vector(C1),Vector(T1),lens,math.radians(roll),-.05,Vector((0,0,0))
        s.cam=bpy.data.cameras.new('c'); s.co=bpy.data.objects.new('c',s.cam); sc.collection.objects.link(s.co); sc.camera=s.co; s.cam.clip_start=.02; s.cam.clip_end=1e4; s.cam.dof.use_dof=True; s.cam.dof.aperture_fstop=fstop
    def aim(s,f,pos,tg,lens,roll,sh=0):
        co,cam=s.co,s.cam; co.location=pos; q=(tg-pos).to_track_quat('-Z','Y'); co.rotation_mode='QUATERNION'; r=q@Euler((0,0,roll)).to_quaternion()
        if f>s.sc.frame_start and co.rotation_quaternion.dot(r)<0: r.negate()
        co.rotation_quaternion=r; cam.lens=lens; cam.shift_x=sh; cam.dof.focus_distance=(tg-pos).length*.93
        for o,p in((co,'location'),(co,'rotation_quaternion'),(cam,'lens'),(cam,'shift_x'),(cam.dof,'focus_distance')): o.keyframe_insert(p,frame=f)
    def keyparts(s,f,x):
        kit.explode(x)
        for p in kit.PARTS: p.keyframe_insert('location',frame=f); p.keyframe_insert('rotation_euler',frame=f)
    def fly(s,start,live,N=132,F0=46,F1=55):   # start: (азимут от финального, радиус, высота, объектив, крен); live(f,t,fr) двигает машину
        s.sc.frame_start,s.sc.frame_end=1,N; s.sc.render.use_motion_blur=True; s.sc.render.motion_blur_shutter=.5
        d=s.C1-s.T1; az1=math.atan2(d.x,d.y); r1=math.hypot(d.x,d.y); a0,r0,z0,l0,ro=start
        for f in range(1,N+1):
            k=smooth((f-1)/(N-14)); az=az1+math.radians(a0)*(1-k); r=r0+(r1-r0)*k; s.aim(f,Vector((s.org.x+(s.T1.x-s.org.x)*k+r*math.sin(az),s.org.y+(s.T1.y-s.org.y)*k+r*math.cos(az),z0+(s.C1.z-z0)*k)),s.T0.lerp(s.T1,k),l0+(s.lens-l0)*k,math.radians(ro)+(s.roll-math.radians(ro))*k,s.sh)
            live(f,f/24,1-smooth((f-F0)/12))
            if f==1 or f>=F1: s.keyparts(f,0 if f==1 else (f-F1)/(N-F1-2))
    def orbit(s,N=72):
        s.sc.frame_start,s.sc.frame_end=1,N; kit.explode(1); d=s.C1-s.T1
        for f in range(1,N+1): s.aim(f,s.T1+Matrix.Rotation((f-1)/N*2*math.pi,3,'Z')@d,s.T1,s.lens,s.roll,s.sh)
    def zoom(s,G,N=30):   # (имя, детали, направление, объектив, дальность, сдвиг)
        kit.explode(1); bpy.context.view_layer.update(); s.sc.frame_start,s.sc.frame_end=1,N*len(G)
        for g,(n,names,dr,lens,kk,sh) in enumerate(G):
            P=[o.matrix_world@Vector(b) for m in names for o in bpy.data.objects['P_'+m].children_recursive if o.type in('MESH','CURVE','FONT') for b in o.bound_box]
            lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); T2=(lo+hi)/2; size=(hi-lo).length; C2=T2+Vector(dr).normalized()*size*kk; print('GROUP',n,[round(x,2) for x in T2],round(size,2))
            for i in range(N): k=smooth(i/(N-1)); s.aim(1+g*N+i,s.C1.lerp(C2,k)+s.arc*math.sin(math.pi*k),s.T1.lerp(T2,smooth(min(1,i/(N-1)*1.25))),s.lens+(lens-s.lens)*k,s.roll*(1-k),s.sh+(sh-s.sh)*k)
    def labels(s,mode,LAB,AT={}):   # AT: имя -> (узел, точка на детали)
        s.sc.render.resolution_x,s.sc.render.resolution_y=1600,900; bpy.context.view_layer.update(); PT={}
        for n in LAB:
            o_=bpy.data.objects['P_'+n]; own=[o for o in o_.children_recursive if o.type in('MESH','CURVE') and not o.name.startswith('teth') and not any(q.name.startswith('P_') and q!=o_ for q in up(o,o_))]
            P=[o.matrix_world@Vector(b) for o in own for b in o.bound_box]
            if P: PT[n]=Vector([(min(p[i] for p in P)+max(p[i] for p in P))/2 for i in range(3)])
        for n,(q,p) in AT.items(): PT[n]=bpy.data.objects['P_'+q].matrix_world@Vector(p)
        out={n:[] for n in PT}
        for f in range(s.sc.frame_start,s.sc.frame_end+1):
            s.sc.frame_set(f)
            for n,p in PT.items(): v=w2c(s.sc,s.co,p); out[n].append([round(v.x,4),round(1-v.y,4),round(v.z,2)])
        if mode=='orbit':
            B=[o.matrix_world@Vector(b) for e in bpy.data.objects if e.name.startswith('P_') for o in e.children_recursive if o.type in('MESH','CURVE') for b in o.bound_box if not o.name.startswith('teth')]
            for f in(1,19,37,55): s.sc.frame_set(f); q=[w2c(s.sc,s.co,b) for b in B]; print('FIT',f,*[round(v,2) for v in(min(p.x for p in q),max(p.x for p in q),1-max(p.y for p in q),1-min(p.y for p in q))])
        json.dump(out,open(f'{ROOT}/work/labels_{s.name}_{mode}.json','w'))
    def save(s,path,W,spp,exposure,bounces=8,volume=0,thr=.02,look='AgX - Medium High Contrast'):
        sc=s.sc; sc.render.engine='CYCLES'; c=sc.cycles; c.device='GPU'; c.samples=spp; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=thr
        try: c.denoising_prefilter='FAST'
        except Exception: pass
        c.max_bounces=bounces; c.volume_bounces=volume; c.transmission_bounces=bounces; c.transparent_max_bounces=12; c.glossy_bounces=5; c.diffuse_bounces=3; c.sample_clamp_indirect=8; c.caustics_reflective=False; c.caustics_refractive=False
        sc.render.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look=look; sc.view_settings.exposure=exposure
        r=sc.render; r.fps=24; r.resolution_x=W; r.resolution_y=W*9//16; r.image_settings.file_format='JPEG'; r.image_settings.quality=94
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path),compress=True); print('SAVED',os.path.getsize(path)//1024,'KB')
def up(o,stop):
    while o.parent and o!=stop: yield o; o=o.parent
