import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Euler
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import kit,obzor,water
R=obzor.build(); R.rotation_euler=(math.radians(4),math.radians(-5),0); water.build(sc); water.lamps(R)
sc.frame_start,sc.frame_end=1,2
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_start=.02
for f,ex,pos,tg,lens in((1,0,(-1.05,-1.25,.62),(0,0,.20),40),(2,1,(-1.75,-2.05,.80),(0,.02,.26),36)):
    kit.explode(ex)
    for p in kit.PARTS: p.keyframe_insert('location',frame=f); p.keyframe_insert('rotation_euler',frame=f)
    pos,tg=Vector(pos),Vector(tg); co.location=pos; co.rotation_euler=((tg-pos).to_track_quat('-Z','Y')@Euler((0,0,math.radians(-3))).to_quaternion()).to_euler(); cam.lens=lens; cam.dof.use_dof=True; cam.dof.aperture_fstop=5.6; cam.dof.focus_distance=(tg-pos).length*.9
    co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_euler',frame=f); cam.keyframe_insert('lens',frame=f); cam.dof.keyframe_insert('focus_distance',frame=f)
sc.render.engine='CYCLES'; c=sc.cycles; c.device='GPU'; c.samples=int(A[2]); c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.max_bounces=12; c.volume_bounces=2; c.transmission_bounces=12; c.transparent_max_bounces=12; c.sample_clamp_indirect=8; c.caustics_reflective=False; c.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.6
W=int(A[1]); r=sc.render; r.resolution_x=W; r.resolution_y=W*9//16; r.image_settings.file_format='JPEG'; r.image_settings.quality=94
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[0]),compress=True); print('SAVED',os.path.getsize(A[0])//1024,'KB')
