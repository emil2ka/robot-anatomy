# Разобранные машины на белом: тот же ракурс, что в фильме, но без места действия. Все пять в одном файле, чтобы облако запускалось один раз
# Blender -b --factory-startup -P studio.py -- файл.blend ширина лучи. План кадров -> work/studio/plan.json
import bpy,sys,os,math,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Quaternion,Matrix
from field import link,nn
A=sys.argv[sys.argv.index('--')+1:]; W,SPP=int(A[1]),int(A[2]); S=os.path.abspath(os.path.dirname(os.path.abspath(__file__))+'/../work/studio'); ORD=['sapsan','razved','uran','obzor','pult']
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; CAM={}
m=bpy.data.materials.new('pol'); m.use_nodes=True; next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.8,.8,.8,1)
for i,n in enumerate(ORD):
    with bpy.data.libraries.load(f'{S}/{n}.blend') as (a,b): b.objects=a.objects
    off=Vector((120*i,0,0)); hold=link(bpy.data.objects.new(n+'_hold',None)); hold.location=off
    for o in b.objects:
        if o is None: continue
        sc.collection.objects.link(o)
        if o.parent is None: o.parent=hold
    a,z=json.load(open(f'{S}/{n}_orbit.json')),json.load(open(f'{S}/{n}_zoom.json')); CAM[n]=[a['cam'],z['cam']]
    if n not in('sapsan','obzor'):
        bpy.ops.mesh.primitive_plane_add(size=60,location=off+Vector((0,0,a['floor']-.004))); fl=bpy.context.object; fl.is_shadow_catcher=True; fl.data.materials.append(m)
P=[(n,'z',g) for n in ORD for g in range(len(CAM[n][1]))]+[(n,'o',k) for n in ORD for k in range(0,72,2)]+[(n,'o',k) for n in ORD for k in range(1,72,2)]
json.dump(P,open(S+'/plan.json','w'))
w=bpy.data.worlds.new('studio'); sc.world=w; nt,N,L=nn(w); bg=next(n for n in N if n.type=='BACKGROUND'); t0=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(t0.outputs['Generated'],mp.inputs[0]); sx=N.new('ShaderNodeSeparateXYZ'); L.new(mp.outputs[0],sx.inputs[0])
mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; mr.inputs[3].default_value=.16; mr.inputs[4].default_value=.36; L.new(sx.outputs['Z'],mr.inputs[0]); acc=mr.outputs[0]
for d,a0,a1,pw in(((-.62,-.52,.62),24,30,4.2),((.86,.30,.42),15,20,4.6),((.10,.25,1),26,34,1.5),((.55,-.80,.10),10,16,1.3)):
    v=N.new('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; v.inputs[1].default_value=Vector(d).normalized(); L.new(mp.outputs[0],v.inputs[0]); r_=N.new('ShaderNodeMapRange'); r_.interpolation_type='SMOOTHSTEP'; r_.inputs[1].default_value=math.cos(math.radians(a1)); r_.inputs[2].default_value=math.cos(math.radians(a0)); r_.inputs[4].default_value=pw; L.new(v.outputs['Value'],r_.inputs[0]); ad=N.new('ShaderNodeMath'); L.new(acc,ad.inputs[0]); L.new(r_.outputs[0],ad.inputs[1]); acc=ad.outputs[0]
L.new(acc,bg.inputs[0])
try: w.cycles.sampling_method='MANUAL'; w.cycles.sample_map_resolution=512
except Exception: pass
c=bpy.data.cameras.new('cam'); co=link(bpy.data.objects.new('cam',c)); sc.camera=co; co.rotation_mode='QUATERNION'; c.clip_start=.02; c.clip_end=90
for f,(n,k,i) in enumerate(P,1): # свет стоит вместе с камерой: машина как на поворотном столе
    v=CAM[n][0 if k=='o' else 1][i]; q=Quaternion(v[3:7]); co.location=Vector(v[:3])+Vector((120*ORD.index(n),0,0)); co.rotation_quaternion=q; c.lens=v[7]; c.shift_x=v[8]; d=q@Vector((0,0,-1)); az=math.atan2(d.x,d.y); mp.inputs['Rotation'].default_value=(0,0,az)
    co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_quaternion',frame=f); c.keyframe_insert('lens',frame=f); c.keyframe_insert('shift_x',frame=f); mp.inputs['Rotation'].keyframe_insert('default_value',frame=f)
r=sc.render; r.engine='CYCLES'; r.film_transparent=True; r.fps=24; r.resolution_x=W; r.resolution_y=W*9//16; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.compression=15; r.use_persistent_data=True; r.use_motion_blur=False; sc.frame_start,sc.frame_end=1,len(P)
y=sc.cycles; y.device='GPU'; y.samples=SPP; y.use_denoising=True; y.denoising_prefilter='FAST'; y.use_adaptive_sampling=True; y.adaptive_threshold=.03; y.max_bounces=6; y.glossy_bounces=4; y.diffuse_bounces=2; y.transparent_max_bounces=10; y.sample_clamp_indirect=6; y.caustics_reflective=False; y.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=.55
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[0]),compress=True); print('SAVED',len(P),'кадров',os.path.getsize(A[0])//1024,'KB')
if len(A)>3: # крошечная проба ракурса: 480 точек, 6 лучей
    r.resolution_x,r.resolution_y=480,270; y.samples=6
    for f in map(int,A[3].split(',')): sc.frame_set(f); r.filepath=f'{S}/try_{f:03d}.png'; bpy.ops.render.render(write_still=True)
