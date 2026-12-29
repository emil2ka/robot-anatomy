# Blender -b -P shot_pult.py -- файл.blend fly|orbit|zoom ширина лучи
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; MODE=A[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import kit,pult,field,film
import uran
C=(-14.2,-21.6); U=uran.build(); clod=field.build(sc,SUN_AZ=286,C=C,skip=lambda x,y:abs(x-C[0])<.72 and -1.15<y-C[1]<.38); field.dust(U); field.Clods(clod).put(3.,lambda t:0); kit.PARTS.clear()
for o in list(bpy.data.objects):
    if o.name.startswith('P_'): o.name='u_'+o.name
R=pult.build(); G=Vector((C[0],C[1],field.H(*C))); R.location=G
F=film.Film(sc,'pult',G+Vector((-1.18,-2.12,1.60)),G+Vector((.10,.04,1.07)),33,-2,6); F.T0=G+Vector((-.09,.24,1.10)); F.arc=Vector((-.08,-.10,.08)); F.sh=-.05; F.org=G+Vector((-.09,.24,0))
if MODE=='fly': F.fly((22,.70,G.z+1.18,34,0),lambda f,t,fr:None,F0=30,F1=44)   # начинаем с экрана, где летит Sapsan
elif MODE=='orbit': F.orbit()
else: F.zoom([('screens',['screens'],(-.34,-1.0,.16),38,1.12,-.08),('sticks',['desk','sticks'],(-.40,-1.0,.80),38,1.12,-.08),('radio',['radio','battery'],(-.30,-1.0,.95),38,1.16,-.07)])
if MODE!='fly': F.labels(MODE,['base','desk','sticks','stop','radio','battery','lid','screens','ant','headset'],dict(screens=('screens',(-.10,.29,.012)),lid=('lid',(-.27,.12,0)),ant=('ant',(.95,.38,1.50)),base=('base',(.10,-.21,.80)),desk=('desk',(.167,.135,.875)),sticks=('sticks',(-.195,-.055,.95)),stop=('stop',(0,-.052,.88)),headset=('headset',(-.60,-.13,.79)),radio=('radio',(-.19,.0,.80)),battery=('battery',(.165,-.06,.83))))
F.save(A[0],int(A[2]),int(A[3]),.55,8,0,.025)
