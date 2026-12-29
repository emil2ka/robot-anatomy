# Собирает кадр «Sapsan в облаках» и сохраняет .blend: Blender -b -P hero.py -- файл.blend разбор ширина лучи "камера" "цель" объектив
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Euler
A=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import sapsan,kit,heaven
R=sapsan.build(); kit.explode(float(A[1])); R.rotation_euler=Euler((math.radians(13),math.radians(-15),0))
V=A[7]
TW=[(12,46,0,2.0,1.25),(24,70,1,2.9,1.2),(35,38,2,1.5,1.2),(47,62,3,2.6,1.15),(58,44,1,1.9,1.3),(2,75,2,3.0,1.1),(70,80,0,3.2,1.2)]
P=dict(day=dict(SUN_EL=math.radians(27),SUN_AZ=math.radians(128),SUN=10.,SKY=.12,WARM=(1,.90,.76)),gold=dict(SUN_EL=math.radians(11),SUN_AZ=math.radians(108),SUN=10.,SKY=.12,WARM=(1,.70,.42)))[V]
n=heaven.build(sc,TOWERS=TW,**P)
sc.render.engine='CYCLES'; c=sc.cycles; c.device='GPU'; c.samples=int(A[3]); c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.015
c.max_bounces=16; c.volume_bounces=14; c.transmission_bounces=10; c.glossy_bounces=6; c.diffuse_bounces=4; c.sample_clamp_indirect=12; c.caustics_reflective=False; c.caustics_refractive=False
if hasattr(c,'volume_biased'): c.volume_biased=False
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
co.location=[float(x) for x in A[4].split(',')]; tg=Vector([float(x) for x in A[5].split(',')]); cam.lens=float(A[6]); cam.clip_end=3e6; cam.clip_start=.05
q=(tg-co.location).to_track_quat('-Z','Y'); co.rotation_euler=(q.to_matrix()@Euler((0,0,math.radians(-5))).to_matrix()).to_euler()
cam.dof.use_dof=True; cam.dof.focus_distance=(tg-co.location).length*.93; cam.dof.aperture_fstop=5.6
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=dict(day=.35,gold=.7)[V]
W=int(A[2]); sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.render.image_settings.file_format='PNG'
sc.frame_start=sc.frame_end=1
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[0]),compress=True); print('SAVED',n,len(bpy.data.objects),os.path.getsize(A[0])//1024,'KB')
