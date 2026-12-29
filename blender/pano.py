# Панорама 360° для фильма: Blender -b -P pano.py -- файл.blend ширина лучи
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Euler
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import heaven,look_gold
heaven.build(sc,S=1.,**look_gold.SKY)
sc.render.engine='CYCLES'; c=sc.cycles; c.device='GPU'; c.samples=int(A[2]); c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.max_bounces=16; c.volume_bounces=14; c.sample_clamp_indirect=20
if hasattr(c,'volume_biased'): c.volume_biased=False
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=3e4; cam.type='PANO'
(cam if hasattr(cam,'panorama_type') else cam.cycles).panorama_type='EQUIRECTANGULAR'; co.rotation_euler=(math.pi/2,0,0)
W=int(A[1]); r=sc.render; r.resolution_x=W; r.resolution_y=W//2; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'; r.image_settings.exr_codec='DWAA'
sc.frame_start=sc.frame_end=1; bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[0]),compress=True); print('SAVED',os.path.getsize(A[0])//1024,'KB')
