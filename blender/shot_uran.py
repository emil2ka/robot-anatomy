# Blender -b -P shot_uran.py -- файл.blend fly|orbit|zoom ширина лучи
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; MODE=A[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import kit,uran,field,film
R=uran.build(); clod=field.build(sc); field.dust(R); C=field.Clods(clod)
F=film.Film(sc,'uran',(-5.30,-8.05,3.35),(.25,-1.12,1.62),36,-2,8); F.T0=Vector((0,-1.45,.72)); F.arc=Vector((-.5,-.4,.35)); F.sh=-.045
N0,F0=132,46; frz=lambda f: 1-film.smooth((f-F0)/12)
ts=[0.]; 
for f in range(1,N0+1): ts.append(ts[-1]+frz(f)/24)
TE=ts[-1]; V=.42; Y=lambda t: V*(TE-t)      # едет вперёд (-Y) и к остановке времени приходит в ноль
SP=bpy.data.objects['screw_rotor']
def tracks(d,key=None):
    for SH,pos,X in kit.TR:
        for o in SH:
            p,an=pos(o['d']+d); o.location=(X,p.x,p.y); o.rotation_euler=(an,0,0)
            if key: o.keyframe_insert('location',frame=key); o.keyframe_insert('rotation_euler',frame=key)
if MODE=='fly':
    def live(f,t,fr):
        t=ts[f]; R.location=(0,Y(t),.004*math.sin(t*31)*fr); R.rotation_euler=(.004*math.sin(t*23)*fr,.003*math.sin(t*17)*fr,0); R.keyframe_insert('location',frame=f); R.keyframe_insert('rotation_euler',frame=f)
        SP.rotation_euler=(t*21,0,0); SP.keyframe_insert('rotation_euler',frame=f)
        if f<=60: C.put(t,Y,f); tracks(V*t,f)
    F.fly((-24,4.4,.80,30,2),live)
else:
    C.put(TE,Y); tracks(V*TE); SP.rotation_euler=(TE*21,0,0)
    if MODE=='orbit': F.orbit()
    else: F.zoom([('trawl',['rotor','shield'],(-.75,-1.0,.42),34,1.02,-.07),('engine',['engine','radiator'],(-1.0,-.62,.16),40,1.25,-.08),('brain',['control','hydro'],(-.50,-1.0,.34),40,1.42,-.08),('mast',['mast'],(-.75,-1.0,.10),40,.95,-.06),('body',['trackR','wheelsR'],(-1.0,-.62,.42),36,.98,-.07)])
    F.labels(MODE,['trackR','trackL','wheelsR','tub','armor','lid','mast','engine','radiator','hydro','control','arms','shield','rotor'],dict(mast=('mast',(.52,.03,1.42)),ants=('mast',(-.66,1.04,1.45)),trackR=('trackR',(-.74,-.15,.62)),wheelsR=('wheelsR',(-.80,1.06,.36)),hydro=('hydro',(-.30,-.38,.50)),arms=('arms',(-.67,-.98,1.33)),tub=('tub',(-.50,.55,.45)),shield=('shield',(-.2,-1.98,1.05)),armor=('armor',(-.35,-.66,.86)),engine=('engine',(-.17,.30,.55)),radiator=('radiator',(-.25,.93,.68)),control=('control',(.20,-.41,.52))))
F.save(A[0],int(A[2]),int(A[3]),.55,8,1,.025)
