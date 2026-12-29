# Blender -b -P shot_obzor.py -- файл.blend fly|orbit|zoom ширина лучи
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; MODE=A[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import kit,obzor,water,film
R=obzor.build(); water.build(sc); water.lamps()
F=film.Film(sc,'obzor',(-1.52,-1.86,.92),(0,-.05,.335),35,-3); F.T0=Vector((0,0,.22)); F.arc=Vector((-.10,-.10,.08)); TILT=(math.radians(4),math.radians(-5),0); SC=[o for o in bpy.data.objects if o.name.startswith('screw_')]
if MODE=='fly':
    st=[0.]
    def live(f,t,fr):
        st[0]+=1.3*fr
        for i,o in enumerate(SC): o.rotation_euler=(0,st[0]*(1 if i%2 else -1)+i,0); o.keyframe_insert('rotation_euler',frame=f)
        b=film.smooth((f-1)/54); R.location=(.03*math.sin(t*1.1)*fr,-.62*(b-1)*-1*0+(1-b)*.22,.035*math.sin(t*1.5)*fr); R.rotation_euler=(TILT[0]*b+.03*math.sin(t*1.3)*fr,TILT[1]*b+.03*math.sin(t*.9)*fr,.05*math.sin(t*.8)*fr); R.keyframe_insert('location',frame=f); R.keyframe_insert('rotation_euler',frame=f)
    F.fly((-47,1.50,.20,34,3),live)
else:
    R.rotation_euler=TILT
    if MODE=='orbit': F.orbit()
    else: F.zoom([('eyes',['cam','dome'],(-.55,-1.0,.40),44,1.55,-.09),('brain',['hull','brain'],(-.62,-1.0,.62),42,1.30,-.08),('thr',['thrL','thrR','thrV','thrX'],(-.85,.80,.55),42,1.25,-.07),('body',['sideR','float','base'],(-1.0,-.62,.50),36,1.28,-.08),('sonar',['sonar','sonarH'],(-.55,-1.0,.10),44,2.3,-.07)])
    F.labels(MODE,['sideL','sideR','float','hull','capL','capR','brain','cam','dome','sonar','sonarH','thrL','thrR','thrV','thrX','thrLP','base','grip','tether'])
F.save(A[0],int(A[2]),int(A[3]),.55,10,1,.025,'AgX - High Contrast')
