# Blender -b -P shot_razved.py -- файл.blend fly|orbit|zoom ширина лучи
import bpy,sys,os,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector,noise
A=sys.argv[sys.argv.index('--')+1:]; MODE=A[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import kit,razved,field,film
from field import link,H
R=razved.build(); O=Vector((0,6.,.035)); clod=field.build(sc,SUN_AZ=262,C=(0,6.)); rn=random.Random(3)
for n in('tape','po','sg','sgn','sgt'):   # ленты и знаки здесь не нужны
    for o in list(bpy.data.objects):
        if o.name==n or o.name.startswith(n+'.'): bpy.data.objects.remove(o)
# бетонные развалины
con=field.soil('concrete',(.17,.165,.155),(.40,.385,.36)); kit.MAT['concrete']=con; kit.mat('rebar',(.16,.065,.03),.7,.4)
def wall(x,y,w,h,rz,hole,seed):
    r=random.Random(seed); n=26; top=[]
    for i in range(n+1): t=i/n; top.append((w/2-w*t,h*(.62+.38*math.sin(t*2.6+seed))+.22*noise.noise(Vector((t*7,seed,0)))+r.uniform(-.05,.05)))
    e=link(bpy.data.objects.new('wall',None)); e.location=(x,y,H(x,y)-.12); e.rotation_euler=(math.pi/2+r.uniform(-.03,.03),0,rz); hs=[[(hole[0]+a*hole[2]+r.uniform(-.03,.03),hole[1]+b*hole[3]+r.uniform(-.03,.03)) for a,b in((-.5,-.5),(0,-.52),(.5,-.5),(.52,0),(.5,.5),(0,.5),(-.5,.5),(-.52,0))]] if hole else []
    o=kit.plate('wl',[(-w/2,0),(w/2,0)]+top,hs,.20,'concrete',e); o.data.bevel_depth=.012
    for k in range(9): i=r.randrange(1,n); px,py=top[i]; kit.wire('rb',[(px,py-.15,r.uniform(-.06,.06)),(px+.02,py+.10,0),(px+r.uniform(-.15,.15),py+r.uniform(.2,.42),r.uniform(-.2,.2))],.008,'rebar',e)
wall(3.1,10.6,4.2,2.5,-.35,(-.5,1.15,.9,.8),1.2); wall(-3.6,13.5,3.4,2.0,.5,(.4,1.0,.8,.7),2.9); wall(2.9,4.6,1.9,.75,-1.2,None,4.4); wall(-3.9,8.0,1.5,.6,1.1,None,5.7)
def slab(x,y,s,h,rz): o=kit.box('sl',(s,s*.62,h),(x,y,H(x,y)+h*.35),'concrete',.015,None,(rn.uniform(-.25,.25),rn.uniform(-.25,.25),rz))
for _ in range(70):
    c=rn.choice([(3.0,9.9),(3.0,9.6),(-3.3,12.7),(2.5,4.9),(-3.4,8.1)]); slab(c[0]+rn.gauss(0,.75),c[1]+rn.gauss(0,.6),rn.uniform(.06,.40)*rn.choice((.5,1)),rn.uniform(.04,.16),rn.uniform(0,6))
cm=[]
for d in clod: d2=d.copy(); d2.materials.clear(); d2.materials.append(con); cm.append(d2)
for k in range(4): field.scatter('rub%d'%k,[(x,y,H(x,y)+.01,rn.uniform(.008,.05)*(1 if rn.random()<.3 else .5),rn.uniform(0,6),rn.uniform(-1,1),rn.uniform(-1,1)) for x,y in [(c[0]+rn.gauss(0,1.1),c[1]+rn.gauss(0,1.0)) for c in [rn.choice([(3.0,9.9),(-3.3,12.7),(2.5,4.9),(-3.4,8.1),(1.3,8)]) for _ in range(420)]]],cm[k])
# комья из-под задних колёс
C=field.Clods(clod,110); Q=[]
for i,(o,p,v,sz,T,ph,w) in enumerate(C.O): v=Vector((rn.gauss(0,.35),rn.uniform(.4,2.3),rn.uniform(.7,2.5))); T=2*v.z/9.8+.03; Q.append((o,Vector((rn.choice((-1,1))*.30+rn.uniform(-.05,.05),6.42,.06)),v,sz*.42,T,rn.uniform(0,T),w))
C.O=Q
F=film.Film(sc,'razved',O+Vector((-1.92,-2.84,1.22)),O+Vector((.0,.0,.60)),36,-2,7); F.T0=O+Vector((0,-.05,.30)); F.org=O.copy(); F.arc=Vector((-.12,-.10,.10)); F.sh=-.05
frz=lambda f:1-film.smooth((f-46)/12); ts=[0.]
for f in range(1,133): ts.append(ts[-1]+frz(f)/24)
TE=ts[-1]; V=1.15; Y=lambda t:V*(TE-t); WS=[o for o in bpy.data.objects if o.name.startswith('screw_wheel')]
if MODE=='fly':
    def live(f,t,fr):
        t=ts[f]; b=lambda k,a: a*noise.noise(Vector((t*4.6,k,0))); R.location=O+Vector((0,Y(t),.022*noise.noise(Vector((t*5,0,3)))*min(1,(TE-t)*3))); R.rotation_euler=(b(1.7,.10)*min(1,(TE-t)*3),b(5.2,.09)*min(1,(TE-t)*3),0); R.keyframe_insert('location',frame=f); R.keyframe_insert('rotation_euler',frame=f)
        for w in WS: w.rotation_euler=(V*(t-TE)/razved.WR,0,0); w.keyframe_insert('rotation_euler',frame=f)
        if f<=60: C.put(t,Y,f)
    F.fly((-30,1.75,.34,30,3),live)
else:
    R.location=O; C.put(TE,Y)
    if MODE=='orbit': F.orbit()
    else: F.zoom([('eyes',['eyes','lidar'],(-.55,-1.0,.22),42,1.55,-.08),('brain',['brain','battery','driver'],(-.70,-1.0,.55),42,1.30,-.08),('wheel',['wheelRT','wheelRR','wheelRM','wheelRQ'],(-.45,-1.0,.36),40,1.36,-.05),('body',['frame','shell','tub'],(-1.0,-.80,.30),36,1.25,-.07)])
    F.labels(MODE,['frame','tub','shell','lidar','eyes','battery','brain','driver','wheelRT','wheelRR','wheelRM','wheelRQ','wheelL'],dict(shell=('shell',(-.13,.05,.44)),tub=('tub',(-.35,.335,.372)),frame=('frame',(.055,-.02,.172)),wheelRT=('wheelRT',(.03,-.150,.045)),wheelRQ=('wheelRQ',(0,-.01,.079)),wheelRM=('wheelRM',(.015,-.02,.058)),wheelRR=('wheelRR',(0,-.03,.095)),wheelL=('wheelL',(.32,-.375,.30)),eyes=('eyes',(-.034,-.07,.572)),battery=('battery',(-.06,.19,.255)),brain=('brain',(0,-.115,.235)),driver=('driver',(0,-.29,.215))))
F.save(A[0],int(A[2]),int(A[3]),.55,8,0,.025)
