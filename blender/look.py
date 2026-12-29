import bpy,sys,os,time,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import sapsan as plane, kit; plane.explode=kit.explode
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; t=time.time(); R=plane.build(); plane.explode(float(a[1])); print('BUILD',time.time()-t,len(bpy.data.objects))
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=d.type!='CPU'
sc.cycles.device='GPU'; sc.cycles.samples=32; sc.cycles.use_denoising=True; sc.cycles.denoising_use_gpu=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
s=nt.nodes.new('ShaderNodeTexSky'); s.sun_elevation=math.radians(28); s.sun_rotation=math.radians(120); nt.links.new(s.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.35
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
co.location=[float(x) for x in a[2].split(',')]; tg=Vector([float(x) for x in a[3].split(',')]); c.lens=float(a[4])
co.rotation_euler=(tg-co.location).to_track_quat('-Z','Y').to_euler()
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.resolution_x,sc.render.resolution_y=1600,900; sc.render.filepath=a[0]; sc.render.image_settings.file_format='JPEG'
t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',time.time()-t)
