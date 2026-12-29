# Главный экран: пять моделей в ряд на чистом фоне, все медленно крутятся. Один кадр = весь ряд, фон прозрачный
# Blender -b --factory-startup -P lineup.py -- файл.blend ширина лучи кадров
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]; W,SPP,N_=int(A[1]),int(A[2]),int(A[3])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import kit,sapsan,uran,obzor,pult,razved
from field import link,nn
def grab(mod,name):
    before=set(bpy.data.objects); own=set(bpy.data.materials); r=mod.build(); kit.PARTS.clear(); new=[o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.name.startswith('P_'): o.name=name+'_'+o.name
    return (r[0] if isinstance(r,tuple) else r),new,[m for m in bpy.data.materials if m not in own]
def shrink(ms,s,up): # грязь по высоте и потёртости кромок заданы в метрах: уменьшаем вместе с моделью
    for m in ms:
        N,L=m.node_tree.nodes,m.node_tree.links
        for n in list(N):
            if n.type=='BEVEL': n.inputs[0].default_value*=s
            if n.type=='NEW_GEOMETRY':
                to=[l.to_socket for l in n.outputs['Position'].links]
                if to:
                    v=N.new('ShaderNodeVectorMath'); v.operation='MULTIPLY_ADD'; v.inputs[1].default_value=(1/s,)*3; v.inputs[2].default_value=(0,0,-up/s); L.new(n.outputs['Position'],v.inputs[0])
                    for t in to: L.new(v.outputs[0],t)
KEEP={'base','battery','desk','lid','radio','screens','sticks','stop'} # у пульта на витрине только сам кейс
EL=math.radians(13); S={}
#        модуль  наклон к зрителю  высота над полом  размер по ширине, по высоте
CFG=[('sapsan',sapsan,36,.31,1.0,.62),('razved',razved,0,0,.88,.62),('uran',uran,0,0,.98,.62),('obzor',obzor,0,0,.80,.52),('pult',pult,0,0,.76,.54)]
for i,(n,mod,tilt,up,fw,fh) in enumerate(CFG):
    root,new,ms=grab(mod,n[0])
    if n=='pult':
        ok={o for o in new if o.name.startswith('p_P_') and o.name[4:].split('.')[0] in KEEP}; ok|={c for o in list(ok) for c in o.children_recursive}
        for o in new:
            if o not in ok and o.type!='EMPTY': o.hide_render=True; o.hide_viewport=True
    for o in new:
        if o.name.startswith('teth') or o.type=='LIGHT': o.hide_render=True; o.hide_viewport=True
    bpy.context.view_layer.update(); P=[o.matrix_world@Vector(v) for o in new if o.type in('MESH','CURVE','FONT') and not o.hide_render for v in o.bound_box]
    lo=Vector([min(p[k] for p in P) for k in range(3)]); hi=Vector([max(p[k] for p in P) for k in range(3)]); c=(lo+hi)/2; r=max(math.hypot(p.x-c.x,p.y-c.y) for p in P); h=hi.z-lo.z
    s=min(fw/(2*r),fh/(h*math.cos(EL)+2*r*math.sin(EL))); print('ROW',n,'габарит',[round(x,2) for x in hi-lo],'масштаб',round(s,3))
    pos=link(bpy.data.objects.new(n+'_place',None)); pos.location=(i-2,0,up); pos.scale=(s,)*3; pos.rotation_euler=(math.radians(tilt),0,0)
    spin=link(bpy.data.objects.new(n+'_spin',None)); spin.parent=pos; mv=link(bpy.data.objects.new(n+'_zero',None)); mv.parent=spin; mv.location=(-c.x,-c.y,-c.z if tilt else -lo.z); root.parent=mv; S[n]=spin; shrink(ms,s,up-lo.z*s)
sc.frame_start,sc.frame_end=1,N_
for sp in S.values():
    for f in range(1,N_+2): sp.rotation_euler=(0,0,math.radians(34)+math.tau*(f-1)/N_); sp.keyframe_insert('rotation_euler',frame=f)
# пол ловит только тень
bpy.ops.mesh.primitive_plane_add(size=30); fl=bpy.context.object; fl.is_shadow_catcher=True; m=bpy.data.materials.new('pol'); m.use_nodes=True; next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.8,.8,.8,1); fl.data.materials.append(m)
# студия: мягкие ящики света заданы направлениями, поэтому у всех пяти машин свет одинаковый
w=bpy.data.worlds.new('studio'); sc.world=w; nt,N,L=nn(w); bg=next(n for n in N if n.type=='BACKGROUND'); tc=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sx.inputs[0])
mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; mr.inputs[3].default_value=.10; mr.inputs[4].default_value=.30; L.new(sx.outputs['Z'],mr.inputs[0]); acc=mr.outputs[0]
for d,a0,a1,pw in(((-.62,-.52,.62),24,30,4.2),((.86,.30,.42),15,20,4.6),((.10,.25,1),26,34,1.3),((.55,-.80,.10),10,16,1.1)):
    v=N.new('ShaderNodeVectorMath'); v.operation='DOT_PRODUCT'; v.inputs[1].default_value=Vector(d).normalized(); L.new(tc.outputs['Generated'],v.inputs[0]); r_=N.new('ShaderNodeMapRange'); r_.interpolation_type='SMOOTHSTEP'; r_.inputs[1].default_value=math.cos(math.radians(a1)); r_.inputs[2].default_value=math.cos(math.radians(a0)); r_.inputs[4].default_value=pw; L.new(v.outputs['Value'],r_.inputs[0]); ad=N.new('ShaderNodeMath'); L.new(acc,ad.inputs[0]); L.new(r_.outputs[0],ad.inputs[1]); acc=ad.outputs[0]
L.new(acc,bg.inputs[0])
c=bpy.data.cameras.new('cam'); c.type='ORTHO'; c.ortho_scale=5; co=link(bpy.data.objects.new('cam',c)); sc.camera=co; T=Vector((0,0,.31)); co.location=T+Vector((0,-math.cos(EL),math.sin(EL)))*12; co.rotation_euler=(T-co.location).to_track_quat('-Z','Y').to_euler(); c.clip_end=60
r=sc.render; r.engine='CYCLES'; r.film_transparent=True; r.fps=24; r.resolution_x=W; r.resolution_y=W//5; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; r.image_settings.compression=30; r.use_persistent_data=True
y=sc.cycles; y.device='GPU'; y.samples=SPP; y.use_denoising=True; y.denoising_prefilter='FAST'; y.use_adaptive_sampling=True; y.adaptive_threshold=.025; y.max_bounces=6; y.glossy_bounces=4; y.diffuse_bounces=3; y.transparent_max_bounces=10; y.sample_clamp_indirect=6; y.caustics_reflective=False; y.caustics_refractive=False
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Punchy'; sc.view_settings.exposure=.55
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A[0]),compress=True); print('SAVED',os.path.getsize(A[0])//1024,'KB')
