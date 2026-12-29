# Из сцены фильма взять только разобранную машину и камеру: Blender -b -P studio_grab.py -- машина orbit|zoom
import bpy,sys,os,json,runpy,math
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); A=sys.argv[sys.argv.index('--')+1:]; n,mode=A[:2]; OUT=os.path.abspath(f'{H}/../work/studio/{n}')
TMP=f'{OUT}_{mode}_tmp.blend'
import film,field,water
class NoClods:
    O=[]
    def __init__(s,*a,**k): s.O=[]
    def put(s,*a,**k): pass
field.build=lambda *a,**k:[bpy.data.meshes.new('pusto') for _ in range(5)]; field.dust=lambda *a,**k:None; field.Clods=NoClods; field.scatter=lambda *a,**k:None; water.build=lambda *a,**k:None; water.lamps=lambda *a,**k:None
m=__import__(n); B=m.build
def build(*a,**k): r=B(*a,**k); (r[0] if isinstance(r,tuple) else r)['keep']=1; return r
m.build=build
sys.argv=['b','--',TMP,mode,'1600','24']; runpy.run_path(f'{H}/shot_{n}.py',run_name='__main__')
sc=bpy.context.scene; co=sc.camera; root=next(o for o in bpy.data.objects if o.get('keep')); keep={root,co}|set(root.children_recursive)
if mode=='orbit': FR=list(range(1,73))
else: FR=list(range(30,sc.frame_end+1,30))
cam=[]
for f in FR: sc.frame_set(f); l,q,_=co.matrix_world.decompose(); cam.append([*l,*q,co.data.lens,co.data.shift_x])
json.dump(dict(cam=cam,floor=root.location.z),open(f'{OUT}_{mode}.json','w')); os.remove(TMP)
if mode=='orbit':
    for o in list(bpy.data.objects):
        if o not in keep or o.type=='LIGHT' or o==co: bpy.data.objects.remove(o)
    for x in(bpy.data.worlds,bpy.data.images):
        for i in list(x):
            if x is bpy.data.worlds or i.users==0: x.remove(i)
    bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT+'.blend',compress=True); print('GRAB',n,len(bpy.data.objects),'объектов, корень',[round(v,2) for v in root.location],os.path.getsize(OUT+'.blend')//1024,'КБ')
else: print('GRAB',n,'группы',len(cam))
