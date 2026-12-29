# Панорама над облаками: Blender -b -P sky.py -- файл.exr ширина лучи [persp az el fov]
# Только собирает и сохраняет .blend, снимает облако RenderBoy
import bpy,sys,os,math,time,random,glob
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; OUT=A[0]; W=int(A[1]); SPP=int(A[2])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=d.type!='CPU'
c=sc.cycles; c.device='GPU'; c.samples=SPP; c.use_denoising=True; c.use_adaptive_sampling=True; c.adaptive_threshold=.02
c.max_bounces=16; c.volume_bounces=14; c.volume_max_steps=1024; c.volume_step_rate=1.0; c.sample_clamp_indirect=20
if hasattr(c,'volume_biased'): c.volume_biased=False
SUN_EL,SUN_AZ=math.radians(13),math.radians(138)      # азимут от +Y по часовой
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
s=nt.nodes.new('ShaderNodeTexSky')
for t in('MULTIPLE_SCATTERING','NISHITA'):
    try: s.sky_type=t; break
    except TypeError: pass
s.sun_disc=False; s.sun_elevation=SUN_EL; s.sun_rotation=SUN_AZ; s.altitude=2200; s.ozone_density=1.4
for k,v in(('air_density',1.),('aerosol_density',.55),('dust_density',.55)):
    if hasattr(s,k): setattr(s,k,v)
nt.links.new(s.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.085
L=bpy.data.lights.new('sun','SUN'); L.energy=7.5; L.angle=math.radians(.8); L.color=(1,.80,.58); lo=bpy.data.objects.new('sun',L); sc.collection.objects.link(lo)
d=Vector((math.sin(SUN_AZ)*math.cos(SUN_EL),math.cos(SUN_AZ)*math.cos(SUN_EL),math.sin(SUN_EL))); lo.rotation_euler=d.to_track_quat('Z','Y').to_euler()
def vol(name,dens,an):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); v=nt.nodes.new('ShaderNodeVolumeScatter'); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='density'
    k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=dens; nt.links.new(a.outputs['Fac'],k.inputs[0]); nt.links.new(k.outputs[0],v.inputs['Density']); v.inputs['Color'].default_value=(.999,.999,.999,1); v.inputs['Anisotropy'].default_value=an; nt.links.new(v.outputs[0],o.inputs['Volume']); return m
M=vol('cloud',8.5,.35); V=[]
for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../work/clouds/c*.vdb')):
    v=bpy.data.volumes.new(os.path.basename(f)); v.filepath=os.path.abspath(f); v.materials.append(M); V.append(v)
R=random.Random(5); n=0
def put(i,x,y,z,sc_,sz):
    global n
    o=bpy.data.objects.new('cl',V[i]); sc.collection.objects.link(o); o.location=(x,y,z); o.scale=(sc_,sc_,sc_*sz); o.rotation_euler=(0,0,R.uniform(0,6.28)); n+=1
# море облаков: кольца, чем дальше, тем крупнее; камера в нуле, верх моря ~ -5
for ring in range(13):
    r=5+ring*7.2*(1+ring*.10); k=max(5,int(r*.60/(1+ring*.09)))
    for j in range(k):
        a=(j+R.random()*.7)/k*6.283+ring; q=r+R.uniform(-3,3); far=1+ring*.13; put(R.choice((4,5,6)),q*math.cos(a),q*math.sin(a),-9.6-R.uniform(0,1.3)-ring*.10,R.uniform(1.0,1.35)*far,R.uniform(.75,1.1)/far**.4)
# башни
for _ in range(30):
    a=R.uniform(0,6.283); q=R.uniform(24,120); put(R.choice((0,1,2,3)),q*math.cos(a),q*math.sin(a),-9.2,R.uniform(.9,1.5)*(1+q/140),R.uniform(1.0,1.45))
# дымка у горизонта
bpy.ops.mesh.primitive_cylinder_add(radius=7000,depth=9,location=(0,0,-13),vertices=64); h=bpy.context.object
m=bpy.data.materials.new('haze'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); v=nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value=(.86,.92,1,1); v.inputs['Density'].default_value=.0065; v.inputs['Anisotropy'].default_value=.6; nt.links.new(v.outputs[0],o.inputs['Volume']); h.data.materials.append(m)
bpy.ops.mesh.primitive_circle_add(radius=7000,fill_type='NGON',location=(0,0,-17.5),vertices=128); g=bpy.context.object; m=bpy.data.materials.new('sea'); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.05,.075,.10,1); b.inputs['Roughness'].default_value=.6; g.data.materials.append(m)
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co; cam.clip_end=20000
if len(A)>3:
    az,el,fov=[math.radians(float(x)) for x in A[4:7]]; cam.angle=fov; q=Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el))); co.rotation_euler=q.to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=W; sc.render.resolution_y=W*9//16
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.image_settings.file_format='JPEG'
else:
    cam.type='PANO'
    (cam if hasattr(cam,'panorama_type') else cam.cycles).panorama_type='EQUIRECTANGULAR'; co.rotation_euler=(math.pi/2,0,0); sc.render.resolution_x=W; sc.render.resolution_y=W//2
    sc.render.image_settings.file_format='OPEN_EXR'; sc.render.image_settings.color_depth='16'; sc.render.image_settings.exr_codec='DWAA'
t=time.time(); bpy.ops.file.pack_all() if False else None; bpy.ops.wm.save_as_mainfile(filepath=OUT); print('SAVED',n,os.path.getsize(OUT)//1024,'KB')
