# Небо: солнце, море облаков, дымка. S — сколько единиц сцены в 100 м
import bpy,os,math,random,glob
from mathutils import Vector
def build(sc,S=100.,SUN_EL=math.radians(16),SUN_AZ=math.radians(105),SUN=9.,SKY=.11,WARM=(1,.80,.58),TOWERS=()):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
    s=nt.nodes.new('ShaderNodeTexSky')
    for t in('MULTIPLE_SCATTERING','NISHITA'):
        try: s.sky_type=t; break
        except TypeError: pass
    s.sun_disc=False; s.sun_elevation=SUN_EL; s.sun_rotation=SUN_AZ; s.altitude=2200; s.ozone_density=1.4
    for k,v in(('air_density',1.),('aerosol_density',.55),('dust_density',.55)):
        if hasattr(s,k): setattr(s,k,v)
    nt.links.new(s.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=SKY
    L=bpy.data.lights.new('sun','SUN'); L.energy=SUN; L.angle=math.radians(.8); L.color=WARM; lo=bpy.data.objects.new('sun',L); sc.collection.objects.link(lo)
    d=Vector((math.sin(SUN_AZ)*math.cos(SUN_EL),math.cos(SUN_AZ)*math.cos(SUN_EL),math.sin(SUN_EL))); lo.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    def vol(name,dens,an):
        m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); v=nt.nodes.new('ShaderNodeVolumeScatter'); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='density'
        k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=dens; nt.links.new(a.outputs['Fac'],k.inputs[0]); nt.links.new(k.outputs[0],v.inputs['Density']); v.inputs['Color'].default_value=(.999,.999,.999,1); v.inputs['Anisotropy'].default_value=an; nt.links.new(v.outputs[0],o.inputs['Volume']); return m
    M=vol('cloud',8.5,.35); V=[]
    for f in sorted(glob.glob(os.path.dirname(os.path.abspath(__file__))+'/../work/clouds/c*.vdb')):
        v=bpy.data.volumes.new(os.path.basename(f)); v.filepath=os.path.abspath(f); v.materials.append(M); V.append(v)
    R=random.Random(5); n=0
    def put(i,x,y,z,sc_,sz):
        nonlocal n
        o=bpy.data.objects.new('cl',V[i]); sc.collection.objects.link(o); o.location=(x*S,y*S,z*S); o.scale=(sc_*S,sc_*S,sc_*sz*S); o.rotation_euler=(0,0,R.uniform(0,6.28)); n+=1
    # море облаков: кольца, чем дальше, тем крупнее; камера в нуле, верх моря ~ -5
    for ring in range(13):
        r=5+ring*7.2*(1+ring*.10); k=max(5,int(r*.60/(1+ring*.09)))
        for j in range(k):
            a=(j+R.random()*.7)/k*6.283+ring; q=r+R.uniform(-3,3); far=1+ring*.13; put(R.choice((4,5,6)),q*math.cos(a),q*math.sin(a),-9.6-R.uniform(0,1.3)-ring*.10,R.uniform(1.0,1.35)*far,R.uniform(.75,1.1)/far**.4)
    # башни
    for _ in range(30):
        a=R.uniform(0,6.283); q=R.uniform(24,120); put(R.choice((0,1,2,3)),q*math.cos(a),q*math.sin(a),-9.2,R.uniform(.9,1.5)*(1+q/140),R.uniform(1.0,1.45))
    for az,q,i,k,z in TOWERS: put(i,q*math.sin(math.radians(az)),q*math.cos(math.radians(az)),-9.4,k,z)
    # дымка у горизонта
    for zc,dp,de in((-13,9,.0055),(-5.5,5.9,.0019),(.25,5.4,.0008),(7.5,8.9,.0003)):
        bpy.ops.mesh.primitive_cylinder_add(radius=7000*S,depth=dp*S,location=(0,0,zc*S),vertices=64); h=bpy.context.object
        m=bpy.data.materials.new('haze'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); v=nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value=(.86,.92,1,1); v.inputs['Density'].default_value=de/S; v.inputs['Anisotropy'].default_value=.6; nt.links.new(v.outputs[0],o.inputs['Volume']); h.data.materials.append(m)
    bpy.ops.mesh.primitive_circle_add(radius=7000*S,fill_type='NGON',location=(0,0,-17.5*S),vertices=128); g=bpy.context.object; m=bpy.data.materials.new('sea'); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.05,.075,.10,1); b.inputs['Roughness'].default_value=.6; g.data.materials.append(m)

    return n
