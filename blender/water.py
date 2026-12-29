# Подводный мир: толща воды, лучи сверху, песок, камни, старая мина, взвесь, пузыри. 1 ед. = 1 м
import bpy,math,random,numpy as np
from mathutils import Vector,noise
import kit
def N(m): m.use_nodes=True; nt=m.node_tree; return nt,nt.nodes,nt.links
def sand():
    m=bpy.data.materials.new('sand'); nt,n,l=N(m); b=next(x for x in n if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.85
    c=n.new('ShaderNodeTexCoord'); a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=1.3; a.inputs['Detail'].default_value=9; l.new(c.outputs['Object'],a.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.055,.046,.032,1); r.color_ramp.elements[1].color=(.21,.175,.12,1); r.color_ramp.elements[0].position=.33; r.color_ramp.elements[1].position=.68; l.new(a.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color'])
    g=n.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=260; g.inputs['Detail'].default_value=4; l.new(c.outputs['Object'],g.inputs['Vector']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.45; bp.inputs['Distance'].default_value=.006; l.new(g.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def rockm(name,c0,c1,sc=5,rough=.8,metal=0):
    m=bpy.data.materials.new(name); nt,n,l=N(m); b=next(x for x in n if x.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    c=n.new('ShaderNodeTexCoord'); a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=sc; a.inputs['Detail'].default_value=12; a.inputs['Roughness'].default_value=.65; l.new(c.outputs['Object'],a.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c0,1); r.color_ramp.elements[1].color=(*c1,1); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.66; l.new(a.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.02; l.new(a.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def link(o): bpy.context.scene.collection.objects.link(o); return o
FLOOR=-1.15
def ground(x,y): v=Vector((x*.16,y*.16,3)); h=.75*noise.fractal(v,1,2,4)+.018*math.sin((y*1.0+.6*noise.noise(Vector((x*.5,y*.5,0))))*26)*(.5+.5*noise.noise(Vector((x*.35,y*.35,9)))); return FLOOR+h*(.35+.65*min(1,math.hypot(x,y)/7))
def build(sc):
    R=random.Random(4)
    n=360; xs=np.sign(np.linspace(-1,1,n))*np.abs(np.linspace(-1,1,n))**1.9*34; v=[(x,y,ground(x,y)) for y in xs for x in xs]; f=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]
    me=bpy.data.meshes.new('floor'); me.from_pydata(v,[],f); me.materials.append(sand()); me.polygons.foreach_set('use_smooth',[True]*len(f)); link(bpy.data.objects.new('floor',me))
    M=[rockm('rock',(.035,.04,.035),(.17,.17,.14)),rockm('rock2',(.02,.045,.03),(.14,.15,.10),7)]; base=[]
    for k in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1); o=bpy.context.object; q=Vector((k*7.1,0,0))
        for p in o.data.vertices: d=p.co.normalized(); p.co=d*(1+.55*noise.fractal(d*1.1+q,1,2,3)+.14*noise.fractal(d*4+q,1,2,4)); p.co.z*=.7
        o.data.materials.append(M[k%2]); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); base.append(o.data); bpy.data.objects.remove(o)
    for k in range(120):
        a=R.uniform(0,6.283); d=1.7+R.random()**.7*16; s=R.uniform(.05,.30)*(1+d*.10)*(3.2 if R.random()<.07 and d>5 else 1); x,y=d*math.cos(a),d*math.sin(a); o=link(bpy.data.objects.new('r',base[k%5])); o.location=(x,y,ground(x,y)+s*.12); o.scale=(s,s*R.uniform(.7,1.2),s*R.uniform(.6,1)); o.rotation_euler=(R.uniform(-.3,.3),R.uniform(-.3,.3),R.uniform(0,6.28))
    # старая морская мина
    rust=rockm('rust',(.05,.022,.012),(.23,.095,.04),9,.75,.3); e=bpy.data.objects.new('mine',None); link(e); e.location=(1.05,-2.0,ground(1.05,-2.0)+.20); e.rotation_euler=(.35,.25,.4); kit.MAT['rust']=rust; kit.MAT['weed']=rockm('weed',(.01,.05,.02),(.06,.16,.05),12)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6,radius=.36); o=bpy.context.object; o.parent=e
    for p in o.data.vertices: d=p.co.normalized(); p.co*=1+.012*noise.fractal(d*6,1,2,4)
    o.data.materials.append(rust); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    kit.lathe('belt',[(.358,-.018),(.376,-.018),(.376,.018),(.358,.018)],(0,0,0),'rust','Z',72,e)
    for k in range(18): a=k/18*6.283; kit.cyl('rv',.008,.012,(.378*math.cos(a),.378*math.sin(a),0),'rust','Z',10,e)
    for th,cnt in((.55,4),(1.15,6)):
        for k in range(cnt): a=k/cnt*6.283+th; d=Vector((math.sin(th)*math.cos(a),math.sin(th)*math.sin(a),math.cos(th))); kit.rod('hb',d*.35,d*.385,.030,'rust',e); kit.rod('hn',d*.38,d*.455,.014,'rust',e)
    # взвесь
    dust=bpy.data.materials.new('dust'); nt,nn,l=N(dust); b=next(x for x in nn if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.75,.8,.7,1); b.inputs['Roughness'].default_value=.7; v=[];f=[]
    for _ in range(5200):
        p=Vector((R.uniform(-5,5),R.uniform(-5,5),R.uniform(-1,2.6))); s=R.uniform(.0007,.0021); k=len(v)
        if p.length<.62: continue
        v+=[p+Vector(q)*s for q in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]; f+=[(k,k+2,k+4),(k+2,k+1,k+4),(k+1,k+3,k+4),(k+3,k,k+4),(k+2,k,k+5),(k+1,k+2,k+5),(k+3,k+1,k+5),(k,k+3,k+5)]
    me=bpy.data.meshes.new('dust'); me.from_pydata(v,[],f); me.materials.append(dust); link(bpy.data.objects.new('dust',me))
    # пузыри
    bub=bpy.data.materials.new('bub'); nt,nn,l=N(bub); nn.clear(); o=nn.new('ShaderNodeOutputMaterial'); g=nn.new('ShaderNodeBsdfGlass'); g.inputs['IOR'].default_value=.75; g.inputs['Roughness'].default_value=0; l.new(g.outputs[0],o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,radius=1); s0=bpy.context.object.data; s0.materials.append(bub); s0.polygons.foreach_set('use_smooth',[True]*len(s0.polygons)); bpy.data.objects.remove(bpy.context.object)
    for _ in range(210):
        q=R.choice([(-.14,.42),(.14,.42),(0,.1)]); t=R.random()**1.3; p=Vector((q[0]+R.gauss(0,.05+.10*t),q[1]+.25*t+R.gauss(0,.05+.09*t),.20+t*2.1)); s=(.002+.010*R.random()**3)*(1+.6*t); o=link(bpy.data.objects.new('b',s0)); o.location=p; o.scale=(s,s,s*R.uniform(.72,.95))
    # толща воды
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,1.8)); w=bpy.context.object; w.scale=(64,64,12); w.name='water'; w.data.materials.clear(); m=bpy.data.materials.new('water'); nt,nn,l=N(m); nn.clear(); o=nn.new('ShaderNodeOutputMaterial'); a=nn.new('ShaderNodeAddShader'); s=nn.new('ShaderNodeVolumeScatter'); z=nn.new('ShaderNodeVolumeAbsorption')
    s.inputs['Color'].default_value=(.42,.86,.92,1); s.inputs['Density'].default_value=.046; s.inputs['Anisotropy'].default_value=.55; z.inputs['Color'].default_value=(.08,.62,.78,1); z.inputs['Density'].default_value=.10; l.new(s.outputs[0],a.inputs[0]); l.new(z.outputs[0],a.inputs[1]); l.new(a.outputs[0],o.inputs['Volume']); w.data.materials.append(m)
    wo=bpy.data.worlds.new('w'); sc.world=wo; wo.use_nodes=True; bg=next(x for x in wo.node_tree.nodes if x.type=='BACKGROUND'); bg.inputs[0].default_value=(.05,.30,.46,1); bg.inputs[1].default_value=.30
    # солнце сквозь рябь: узор прозрачности над сценой
    L=bpy.data.lights.new('sun','SUN'); L.energy=21; L.angle=.0035; L.color=(.86,1,.97); so=link(bpy.data.objects.new('sun',L)); so.rotation_euler=Vector((.30,.42,1)).to_track_quat('Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,7.0)); p=bpy.context.object; p.name='ripple'; m=bpy.data.materials.new('ripple'); nt,nn,l=N(m); nn.clear(); o=nn.new('ShaderNodeOutputMaterial'); t=nn.new('ShaderNodeBsdfTransparent'); c=nn.new('ShaderNodeTexCoord'); vo=nn.new('ShaderNodeTexVoronoi'); vo.feature='SMOOTH_F1'; vo.inputs['Scale'].default_value=2.9; ns=nn.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1.2; mx=nn.new('ShaderNodeVectorMath'); mx.operation='ADD'
    l.new(c.outputs['Object'],ns.inputs['Vector']); l.new(c.outputs['Object'],mx.inputs[0]); l.new(ns.outputs[1],mx.inputs[1]); l.new(mx.outputs[0],vo.inputs['Vector']); r=nn.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.40; r.color_ramp.elements[0].color=(.12,.12,.12,1); r.color_ramp.elements[1].position=.66; r.color_ramp.elements[1].color=(1,1,1,1); l.new(vo.outputs['Distance'],r.inputs[0]); l.new(r.outputs[0],t.inputs[0]); l.new(t.outputs[0],o.inputs[0]); p.data.materials.append(m); p.visible_camera=False
def lamps(power=90):   # лучи фар: привязаны к узлу камеры
    K=bpy.data.objects['P_cam']
    for s in(-1,1):
        L=bpy.data.lights.new('fara','SPOT'); L.energy=power; L.spot_size=math.radians(34); L.spot_blend=.6; L.shadow_soft_size=.015; L.color=(1,.93,.80); o=link(bpy.data.objects.new('fara',L)); o.parent=K; o.location=(s*.105,-.334,.255); o.rotation_euler=Vector((-s*.05,1,.22)).to_track_quat('Z','Y').to_euler()
