# «Уран-6» по рис. 7.6 учебника (стр. 126). Внутренности — реконструкция. Вперёд -Y, метры, земля z=0
from kit import *
import kit
from obzor import rpoly,sq,yz,bolt
def xz(o,y): o.matrix_local=Matrix(((1,0,0,0),(0,0,-1,y),(0,1,0,0),(0,0,0,1))); return o
def pl(name,pts,x,t,m,P,holes=(),b=.004):   # броневой лист в плоскости YZ
    o=plate(name,pts,list(holes),t,m,P); o.data.bevel_depth=b; o.data.bevel_resolution=2; return yz(o,x)
def weld(a,b,P,r=.006): rod('weld',a,b,r,'greend',P,None,8)
def poly(name,v,f,m,P,b=.012):
    import bmesh as B
    o=mesh(name,v,f,m,30,None,P); q=B.new(); q.from_mesh(o.data); B.ops.recalc_face_normals(q,faces=q.faces); q.to_mesh(o.data); q.free(); return bev(o,b,3,20)
def ram(a,b,r,P,ext=.5):   # гидроцилиндр
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); L=(b-a).length; m=a+d*L*ext
    rod('cyl',a+d*.05,m,r,'green',P,None,32); rod('cap',m-d*.03,m+d*.012,r*1.14,'greend',P,None,32); rod('rodc',m,b-d*.04,r*.55,'chrome',P,None,28)
    for q in(a,b): cyl('eye',r*1.15,r*1.5,q,'greend','X',28,P); cyl('pin',r*.5,r*2.3,q,'steel','X',20,P)
    s=Vector((1,0,0)); wire('hose',[a+d*.09+Vector((0,0,r)),a+d*.05+Vector((0,.06,r+.06)),a+Vector((0,.20,.05))],.011,'rubber',P)
def paint(name,c,r=.5,dust=.78,metal=0,edge=True):   # армейская краска: потёртые кромки, пыль снизу
    m=mat(name,c,r,metal,.05,.14,120); nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); co=N.new('ShaderNodeTexCoord'); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=5; n1.inputs['Detail'].default_value=10; n1.inputs['Roughness'].default_value=.7; L.new(co.outputs['Object'],n1.inputs['Vector'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=1.0; mr.inputs[2].default_value=.15; L.new(s.outputs['Z'],mr.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(mr.outputs[0],mu.inputs[0]); r1=N.new('ShaderNodeMapRange'); r1.inputs[1].default_value=.38; r1.inputs[2].default_value=.64; L.new(n1.outputs[0],r1.inputs[0]); L.new(r1.outputs[0],mu.inputs[1])
    n2=N.new('ShaderNodeMath'); n2.operation='MULTIPLY_ADD'; n2.inputs[1].default_value=dust; n2.inputs[2].default_value=.05; L.new(mu.outputs[0],n2.inputs[0])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(*c,1); mx.inputs[7].default_value=(.23,.165,.10,1); L.new(n2.outputs[0],mx.inputs[0])
    n3=N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=26; n3.inputs['Detail'].default_value=8; L.new(co.outputs['Object'],n3.inputs['Vector']); r3=N.new('ShaderNodeMapRange'); r3.inputs[1].default_value=.66; r3.inputs[2].default_value=.70; r3.inputs[4].default_value=.55; L.new(n3.outputs[0],r3.inputs[0]); m2=N.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.inputs[7].default_value=(.10,.085,.07,1); L.new(mx.outputs[2],m2.inputs[6]); L.new(r3.outputs[0],m2.inputs[0]); out=m2.outputs[2]
    if edge:
        bv=N.new('ShaderNodeBevel'); bv.samples=4; bv.inputs[0].default_value=.011; dt=N.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L.new(bv.outputs[0],dt.inputs[0]); L.new(g.outputs['Normal'],dt.inputs[1]); e1=N.new('ShaderNodeMapRange'); e1.inputs[1].default_value=.985; e1.inputs[2].default_value=.90; L.new(dt.outputs['Value'],e1.inputs[0]); e2=N.new('ShaderNodeMath'); e2.operation='MULTIPLY'; L.new(e1.outputs[0],e2.inputs[0]); r4=N.new('ShaderNodeMapRange'); r4.inputs[1].default_value=.44; r4.inputs[2].default_value=.60; r4.inputs[4].default_value=.85; L.new(n3.outputs[0],r4.inputs[0]); L.new(r4.outputs[0],e2.inputs[1])
        m3=N.new('ShaderNodeMix'); m3.data_type='RGBA'; m3.inputs[7].default_value=(.25,.23,.20,1); L.new(out,m3.inputs[6]); L.new(e2.outputs[0],m3.inputs[0]); out=m3.outputs[2]
    L.new(out,b.inputs['Base Color'])
    ro=N.new('ShaderNodeMapRange'); ro.inputs[3].default_value=r; ro.inputs[4].default_value=.92; L.new(n2.outputs[0],ro.inputs[0]); L.new(ro.outputs[0],b.inputs['Roughness']); return m
def tracks(s,P):
    X=s*.74; W=.36; YA,YB,ZB=-.92,1.06,.075; ra,rb=.235,.255   # ведущее сзади, направляющее спереди
    zc=ZB+.03
    ca,cb=Vector((YA,zc+ra)),Vector((YB,zc+rb))
    path=[]; 
    for i in range(24): path.append(Vector((ca.x+(cb.x-ca.x)*i/24,zc)))
    for i in range(14): a=-pi/2+pi*i/14; path.append(cb+Vector((math.cos(a),math.sin(a)))*rb)
    for i in range(24): t=i/24; path.append(Vector((cb.x+(ca.x-cb.x)*t,zc+2*rb+(2*ra-2*rb)*t-.030*math.sin(pi*t)*(1+.35*math.sin(t*12)))))
    for i in range(14): a=pi/2+pi*i/14; path.append(ca+Vector((math.cos(a),math.sin(a)))*ra)
    Lc=[0]; 
    for a,b in zip(path,path[1:]+path[:1]): Lc.append(Lc[-1]+(b-a).length)
    n=52; T=part('track'+('L' if s>0 else 'R'),(s*.66,0,.30),(0,0,0),(.05,.55))
    # звено
    g=bpy.data.objects.new('g',None); link(g,T); src=[box('shoe',(W,.082,.022),(0,0,0),'track',.004,g),box('gr',(W*.98,.016,.034),(0,-.022,-.024),'track',.004,g),box('gr2',(W*.98,.014,.022),(0,.020,-.018),'track',.004,g)]+[box('lk',(.030,.092,.034),(x,0,.026),'track',.004,g) for x in(-.045,.045)]+[box('horn',(.022,.034,.060),(0,0,.050),'track',.008,g)]
    dg=bpy.context.evaluated_depsgraph_get(); import bmesh as B; q=B.new()
    for o in src:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(Matrix.Translation(o.location)); q.from_mesh(me)
    me=bpy.data.meshes.new('shoe'); q.to_mesh(me); me.materials.append(MAT['track']); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.6)
    for o in src: bpy.data.objects.remove(o)
    SH=[]
    LL=Lc[-1]
    def pos(d):   # точка и угол звена на гусенице, угол без скачков
        w=math.floor(d/LL); d-=w*LL; i=max(j for j in range(len(path)) if Lc[j]<=d); a,b=path[i],path[(i+1)%len(path)]; t=(d-Lc[i])/max(1e-6,Lc[i+1]-Lc[i]); p=a.lerp(b,t); dr=(b-a); an=math.atan2(dr.y,dr.x)
        if an<-.3: an+=tau
        return p,an+w*tau
    for k in range(n):
        o=link(bpy.data.objects.new('sh',me),T); o['d']=k/n*LL; SH.append(o); p,an=pos(o['d']); o.location=(X,p.x,p.y); o.rotation_euler=(an,0,0)
    kit.TR.append((SH,pos,X))
    D=part('wheels'+('L' if s>0 else 'R'),(s*.46,0,.0),(0,0,0),(.2,.7),T)
    pl('beam',rpoly([(-.78,.17,.03),(.86,.17,.03),(.90,.30,.04),(-.80,.30,.04)],.03),X*.985,.09,'greend',D)
    def wheel(y,z,r,w=.13,m='track'):
        lathe('w',[(.03,-w/2),(r-.03,-w/2),(r,-w/2+.012),(r,-.022),(r-.03,-.018),(r-.03,.018),(r,.022),(r,w/2-.012),(r-.03,w/2),(.03,w/2)],(X,y,z),m,'X',56,D); lathe('hb',[(0,.0),(r*.42,0),(r*.38,.022),(r*.22,.034),(0,.036)],(X+s*w/2-(0 if s>0 else 0),y,z),'greend','X',40,D).rotation_euler=(0,s*pi/2,0)
        for k in range(6): a=k/6*tau; bolt((X+s*(w/2+.004),y+r*.62*math.cos(a),z+r*.62*math.sin(a)),D,'X',s,.010)
    for y in lin_(-.66,.80,7): wheel(y,zc+.115,.082,.12)
    wheel(YA,zc+ra,ra-.045,.12); wheel(-.25,zc+2*ra-.085,.050,.10); wheel(.45,zc+2*rb-.095,.050,.10)
    pts=[]; nt_=13
    for k in range(nt_):
        for a_,r in((-.5,rb-.055),(-.28,rb-.055),(-.14,rb-.004),(.14,rb-.004),(.28,rb-.055)): a=(k+a_)/nt_*tau; pts.append((r*math.cos(a),r*math.sin(a)))
    o=plate('spr',pts,[circ(.125*math.cos(k/6*tau),.125*math.sin(k/6*tau),.026,18) for k in range(6)],.045,'track',D); yz(o,X); o.location=(X,YB,zc+rb); lathe('sh',[(0,0),(.075,0),(.070,.05),(.05,.062),(0,.064)],(X+s*.02,YB,zc+rb),'greend','X',40,D).rotation_euler=(0,s*pi/2,0)
    return SH,Lc[-1]
def lin_(a,b,n): return [a+(b-a)*i/(n-1) for i in range(n)]
def build():
    palette(); paint('green',(.043,.064,.036),.54,.70); paint('greend',(.026,.037,.024),.57,.65); paint('track',(.050,.044,.040),.50,.34,.55); paint('hammer',(.060,.052,.046),.42,.26,.75); paint('cast',(.070,.075,.080),.62,.22,.35); paint('castl',(.16,.165,.17),.5,.18,.5); mat('chrome',(.80,.81,.82),.08,1); mat('grey',(.16,.17,.18),.5,.2,.1,.1,300); mat('filter',(.75,.62,.30),.6); mat('screen',(.05,.35,.55),.15,0,1,0,0,None,1.2); mat('lampu',(1,.96,.86),.3,0,0,0,0,None,14); mat('redp',(.45,.02,.015),.4,0,.4)
    kit.PARTS.clear(); kit.TR=[]; SH=[]
    for s in(-1,1): SH.append(tracks(s,None))
    # корпус-ванна и верхняя броня
    U=part('tub',(0,0,.20),(0,0,0),(0,.4)); prof=[(-1.02,.42),(-.86,.20),(1.10,.20),(1.20,.34),(1.20,.70),(-1.02,.70)]
    v=[(x,y,z) for x in(-.50,.50) for y,z in prof]; n=len(prof); f=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n) if i!=4]; poly('tub',v,f,'green',U).modifiers.new('s','SOLIDIFY').thickness=.012
    for s in(-1,1): poly('fend',[(s*.50,-1.0,.690),(s*.95,-1.0,.690),(s*.95,1.2,.690),(s*.50,1.2,.690),(s*.50,-1.0,.704),(s*.95,-1.0,.704),(s*.95,1.2,.704),(s*.50,1.2,.704)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'green',U,.004)
    A=part('armor',(0,.42,1.50),(0,0,0),(.08,.55)); 
    P0=[(-.93,.705),(-.40,1.02),(.95,1.02),(1.21,.93),(1.21,.705)]; P1=[(-.80,.705+.04)]
    v=[(s*w,y,z) for s,w in((-1,1),(1,1)) for (y,z),w in zip(P0,(.90,.80,.80,.86,.92))]; n=5; f=[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n) if i!=4]; o=poly('armor',v,f,'green',A,.014); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.014; m.offset=-1
    # решётки, люки, ушки, болты
    for cx,cy,w,l in((0,.42,.62,.62),):
        box('hr',(w+.05,l+.05,.022),(cx,cy,1.030),'greend',.006,A)
        for i in range(15): box('lv',(w-.03,.013,.030),(cx,cy-l/2+.035+i*(l-.07)/14,1.046),'greend',.002,A,(.6,0,0))
        for sx in(-1,1):
            for sy in(-1,0,1): bolt((cx+sx*(w/2+.008),cy+sy*(l/2+.004),1.041),A,'Z',1,.010)
    H=part('lid',(0,-.10,.30),(-.10,0,0),(.4,.85),A); box('lid',(.86,.30,.020),(0,-.145,1.031),'green',.006,H); 
    for sx in(-1,1): box('hin',(.09,.040,.030),(sx*.28,.005,1.045),'greend',.006,H); wire('hnd',[(sx*.20-.06,-.24,1.041),(sx*.20-.06,-.24,1.075),(sx*.20+.06,-.24,1.075),(sx*.20+.06,-.24,1.041)],.008,'steel',H)
    for sx in(-1,1):
        for sy in(-1,1): bolt((sx*.40,-.145+sy*.125,1.041),H,'Z',1,.010)
    for sx in(-1,1):
        for y in(-.33,.98): o=plate('lug',rpoly([(-.05,0,.004),(.05,0,.004),(.034,.085,.034),(-.034,.085,.034)],.02),[circ(0,.05,.018,20)],.018,'greend',A); yz(o,sx*.74); o.location=(sx*.74,y,1.015)
        for y in lin_(-.30,1.10,8): bolt((sx*(.808+.03),y,.90),A,'X',sx,.009)
        UP=Vector((-sx*.112,0,.315)).normalized(); RT=Vector((0,sx,0)); NN=RT.cross(UP); lb=label('n','УРАН-6',.215,(0,0,0),(0,0,0),'white',A); lb.matrix_local=Matrix((RT,UP,NN)).transposed().to_4x4(); lb.location=(sx*.862,.18,.862)
        def sd(name,w,h,t,y,z,mm,b=.006):
            q=box(name,(w,h,t),(0,0,0),mm,b,A); q.matrix_local=Matrix((RT,UP,NN)).transposed().to_4x4(); q.location=Vector((sx*(.912-.112*(z-.705)/.315),y,z))+NN*(t/2-.002); return q
        sd('apl',.42,.225,.020,.80,.862,'green'); sd('apl',.30,.225,.020,-.40,.850,'green'); sd('fcap',.15,.11,.034,.80,.875,'greend',.012)
        for yy in(.62,.98,-.52,-.28):
            for zz in(.775,.945): q=sd('bh',.026,.026,.034,yy,zz,'steel',.004)
        for yy in(-.12,.50): wire('hd',[(sx*.862,yy-.07,.985),(sx*.905,yy-.07,1.0),(sx*.905,yy+.07,1.0),(sx*.862,yy+.07,.985)],.009,'steel',A)
        wire('weld',[(sx*.803,-.38,1.018),(sx*.803,.95,1.018)],.007,'greend',A); wire('weld',[(sx*.803,-.40,1.018),(sx*.90,-.925,.712)],.007,'greend',A)
        lathe('lp',[(0,.0),(.050,.0),(.058,.02),(.058,.055),(.052,.060),(.050,.052),(0,.052)],(sx*.52,-.70,.90),'black','Y',40,A).rotation_euler=(pi/2+.0,0,0); cyl('le',.046,.006,(sx*.52,-.752,.90),'lampu','Y',36,A)
    wire('tow',[(-.42,-.80,.80),(-.30,-.62,.905),(0,-.585,.925),(.30,-.62,.905),(.42,-.80,.80)],.013,'steel',A)
    for x in(-.42,.42): box('tb',(.07,.05,.04),(x,-.80,.80),'greend',.006,A,(.52,0,0))
    for x in lin_(-.74,.74,9): bolt((x,-.44,1.02),A,'Z',1,.009)
    rod('shv',(-.62,-.32,1.045),(-.62,.36,1.045),.014,'wood',A); box('shb',(.17,.24,.012),(-.62,-.20+.70,1.045),'track',.004,A)
    for y in(-.10,.22): box('clp',(.05,.03,.045),(-.62,y,1.04),'black',.005,A)
    E1=wire('exh',[(.64,.80,1.0),(.64,.80,1.12),(.64,.84,1.20),(.64,.96,1.23)],.040,'steel',A); box('box',(.28,.30,.16),(-.55,.80,1.10),'green',.014,A); 
    for i in range(3): box('rib',(.284,.020,.164),(-.55,.70+i*.10,1.10),'greend',.004,A)
    # мачта: камеры, антенны, маяк
    M=part('mast',(.0,.12,.34),(0,0,0),(.0,.5),A); cyl('mt',.030,.34,(.52,.10,1.18),'greend','Z',32,M); box('mb',(.13,.13,.020),(.52,.10,1.030),'greend',.006,M); box('mh',(.30,.13,.12),(.52,.10,1.40),'green',.012,M)
    for x in(.44,.60): lathe('cam',[(0,.0),(.036,0),(.042,-.012),(.042,-.050),(.036,-.054),(.032,-.040),(0,-.040)],(x,.035,1.405),'black','Y',40,M); lathe('cg',[(0,-.052),(.014,-.050),(.028,-.043),(.031,-.040),(0,-.040)],(x,.035,1.405),'lensdk','Y',36,M)
    lathe('bc',[(0,0),(.040,0),(.040,.03),(.036,.034),(.036,.075),(.026,.095),(0,.1)],(.52,.12,1.46),'orange','Z',40,M)
    for x,y,h in((-.66,1.02,1.05),(-.40,1.02,.80)): lathe('ab',[(0,0),(.028,0),(.026,.03),(.016,.05),(.012,.10),(0,.10)],(x,y,1.0),'black','Z',28,M); rod('ant',(x,y,1.08),(x+.02,y+.05,1.08+h),.0052,'black',M)
    for sx in(-1,1): box('cs',(.09,.09,.075),(sx*.845,-.42,.93),'black',.010,M); lathe('cg',[(0,-.052),(.012,-.050),(.026,-.045),(.028,-.040),(0,-.040)],(sx*.845,-.425,.93),'lensdk','Y',32,M)
    # двигатель
    G=part('engine',(0,.12,.86),(0,0,0),(.2,.7)); y0,z0=.38,.50
    box('blk',(.34,.78,.28),(0,y0,z0),'cast',.018,G); box('pan',(.27,.70,.09),(0,y0,z0-.185),'black',.020,G); box('head',(.27,.76,.10),(0,y0,z0+.19),'cast',.010,G); box('vcov',(.21,.74,.065),(0,y0,z0+.272),'redp',.022,G); label('dz','ДИЗЕЛЬ',.075,(0,y0,z0+.3115),(0,0,pi/2),'white',G)
    for i in range(6):
        y=y0-.31+i*.124; cyl('inj',.013,.05,(-.085,y,z0+.255),'steel','Z',16,G); wire('fl',[(-.085,y,z0+.28),(-.13,y+.01,z0+.30),(-.19,y,z0+.22),(-.20,y0-.05+.03*i,z0+.09)],.0050,'steel',G); wire('ex',[(.12,y,z0+.19),(.20,y,z0+.18),(.235,y,z0+.13)],.026,'copper' if False else 'rust_',G) if 'rust_' in MAT else wire('ex',[(.12,y,z0+.19),(.20,y,z0+.18),(.235,y,z0+.13)],.026,'track',G)
        for zz in(-.05,.05): bolt((.171,y,z0+zz),G,'X',1,.008)
    rod('man',(.235,y0-.36,z0+.13),(.235,y0+.34,z0+.13),.038,'track',G,None,32); cyl('pump',.050,.30,(-.215,y0+.02,z0+.06),'alu','Y',32,G); cyl('of',.052,.14,(-.22,y0+.26,z0-.06),'black','Z',36,G); cyl('of2',.052,.14,(-.22,y0+.13,z0-.06),'wwht','Z',36,G)
    lathe('tb',[(.02,-.05),(.075,-.045),(.098,-.02),(.100,.02),(.080,.045),(.03,.05)],(.27,y0-.05,z0+.26),'track','Y',48,G); lathe('tc',[(.034,-.075),(.044,-.075),(.050,-.05),(.088,-.03),(.098,0),(.085,.03),(.03,.04)],(.27,y0-.16,z0+.26),'alu','Y',48,G); wire('air',[(.27,y0-.24,z0+.26),(.27,y0-.32,z0+.27),(.15,y0-.38,z0+.30),(-.05,y0-.36,z0+.30),(-.16,y0-.25,z0+.24)],.036,'alu',G)
    for x,z,r in((0,-.10,.085),(-.13,.06,.050),(.13,.10,.058),(0,.13,.060)): lathe('pul',[(.01,-.018),(r-.012,-.018),(r,-.012),(r-.010,0),(r,.012),(r-.012,.018),(.01,.018)],(x,y0-.425,z0+z),'steel','Y',44,G)
    wire('belt',[(.088,y0-.425,z0-.10),(.188,y0-.425,z0+.10),(.06,y0-.425,z0+.19),(-.06,y0-.425,z0+.185),(-.18,y0-.425,z0+.06),(-.085,y0-.425,z0-.12),(0,y0-.425,z0-.186)],.0085,'rubber',G).data.splines[0].use_cyclic_u=True
    for k in range(9): box('rb',(.016,.014,.225),(-.176,y0-.33+k*.082,z0+.005),'cast',.004,G); box('rb',(.016,.014,.225),(.176,y0-.33+k*.082,z0+.005),'cast',.004,G)
    for zz in(-.128,.138): box('fl',(.362,.80,.018),(0,y0,z0+zz),'castl',.003,G)
    for k in range(13):
        for sx in(-1,1): bolt((sx*.171,y0-.36+k*.06,z0+.147),G,'Z',1,.0065); bolt((sx*.171,y0-.36+k*.06,z0-.137),G,'Z',-1,.0065)
    for k in range(6): cyl('plug',.026,.010,(-.180,y0-.289+k*.082*1.4,z0-.055),'castl','X',28,G)
    cyl('start',.052,.20,(-.235,y0-.26,z0-.075),'aludk','Y',36,G); cyl('sol',.028,.14,(-.235,y0-.25,z0-.005),'black','Y',28,G); lathe('snose',[(0,0),(.040,0),(.034,.05),(.02,.07),(0,.07)],(-.235,y0-.36,z0-.075),'castl','Y',32,G).rotation_euler=(pi/2,0,0)
    for yy in(.13,.26): tube('band',.0535,.050,.030,(-.22,y0+yy,z0-.055),'yellow','Z',36,G); cyl('ftop',.040,.03,(-.22,y0+yy,z0+.025),'castl','Z',32,G)
    wire('dip',[(-.175,y0+.05,z0-.10),(-.20,y0+.05,z0+.10),(-.19,y0+.055,z0+.27),(-.205,y0+.06,z0+.31)],.0045,'yellow',G)
    for q,mm in enumerate(('wred','wblk','wyel','blue')): wire('har',[(-.16,y0-.36,z0+.215+q*.006),(-.187-.004*q,y0-.2,z0+.20),(-.182-.004*q,y0+.1,z0+.205+.004*q),(-.187,y0+.33,z0+.19),(-.16,y0+.39,z0+.08+.02*q)],.0042,mm,G)
    for k in range(5): box('hc',(.012,.016,.030),(-.187,y0-.28+k*.15,z0+.203),'black',.003,G)
    for sx in(-1,1):
        for yy in(-.24,.28): box('mnt',(.10,.09,.022),(sx*.215,y0+yy,z0-.115),'castl',.004,G); cyl('mr',.034,.045,(sx*.235,y0+yy,z0-.15),'rubber','Z',28,G)
    for k in range(7): box('vr',(.216,.010,.010),(0,y0-.30+k*.10,z0+.305),'redp',.003,G)
    Q=part('radiator',(0,.42,.0),(0,0,0),(.4,.9),G); yq=y0+.56; box('rad',(.62,.075,.44),(0,yq,z0+.04),'aludk',.006,Q)
    for i in range(44): box('rf',(.0045,.079,.40),(-.29+i*.0135,yq,z0+.04),'alu',0,Q)
    lathe('shr',[(.19,-.05),(.212,-.05),(.212,.03),(.19,.03),(.19,-.05)],(0,yq-.075,z0+.04),'black','Y',72,Q)
    for k in range(7): a=k/7*tau; box('fb',(.055,.006,.135),(.115*math.cos(a),yq-.085,z0+.04+.115*math.sin(a)),'black',.003,Q,(.0,-a+pi/2,0)).rotation_euler=(0,-a+pi/2,.5)
    cyl('fh',.045,.05,(0,yq-.09,z0+.04),'alu','Y',36,Q)
    # гидравлика и мозг
    Y=part('hydro',(-.16,-.10,1.00),(0,0,0),(.25,.75)); box('tank',(.30,.26,.32),(-.30,-.25,.46),'green',.020,Y); cyl('tcap',.040,.03,(-.36,-.28,.635),'black','Z',36,Y); box('sight',(.03,.006,.16),(-.36,-.383,.46),'yellow',.002,Y); box('vblk',(.17,.24,.12),(-.0,-.26,.36),'alu',.008,Y)
    for i in range(5): cyl('sol',.020,.075,(-.05+(i%2)*.09,-.345+i*.042,.455),'black','Z',24,Y); wire('hh',[(.085,-.345+i*.042,.36),(.16,-.36+i*.045,.38+.01*i),(.20,-.50+i*.02,.42+.012*i),(.10-.05*i,-.62,.50)],.0125,'rubber',Y); cyl('fit',.016,.03,(.095,-.345+i*.042,.36),'gold','X',6,Y)
    C=part('control',(.12,-.34,1.36),(0,0,0),(.3,.8)); box('ctl',(.34,.26,.15),(.27,-.28,.50),'aludk',.010,C)
    for i in range(12): box('cf',(.31,.007,.022),(.27,-.395+i*.021,.585),'aludk',.0015,C)
    label('cl','УПРАВЛЕНИЕ',.040,(.27,-.4113,.505),(pi/2,0,0),'white',C)
    for i in range(6): lathe('cn',[(0,0),(.017,0),(.017,.018),(.013,.022),(.013,.04),(0,.04)],(.13+i*.055,-.410,.455),'gold','Y',24,C).rotation_euler=(pi/2,0,0); wire('cw',[(.13+i*.055,-.45,.455),(.13+i*.055,-.52,.44),(.10+i*.05,-.55,.36),(.05+i*.04,-.50,.28)],.0085,('black','wred','black','wyel','black','blue')[i],C)
    # стрелы: гусак над корпусом
    B=part('arms',(0,-.62,.30),(0,0,0),(.05,.55)); 
    for s in(-1,1):
        out=rpoly([(-.10,.72,.05),(.06,.72,.05),(.02,.95,.10),(-.62,1.36,.20),(-1.02,1.42,.16),(-1.42,1.10,.12),(-1.62,.62,.05),(-1.48,.56,.04),(-1.28,.98,.14),(-.98,1.24,.14),(-.66,1.18,.16),(-.12,.86,.10)],.06,10)
        for dx in(-.055,.055): pl('arm',out,s*.60+dx,.022,'green',B)
        o=plate('armi',rpoly([(p[0]*.985-.008,p[1]-.012) for p in [(-.10,.76),(.02,.76),(-.02,.93),(-.62,1.33),(-1.02,1.39),(-1.38,1.09),(-1.56,.66),(-1.49,.62),(-1.29,1.0),(-.98,1.27),(-.66,1.21),(-.14,.88)]],.05,8),[],.088,'greend',B); yz(o,s*.60)
        for y,z,r in((-.02,.79,.045),(-.98,1.33,.040),(-1.53,.63,.042)): cyl('pin',r,.19,(s*.60,y,z),'steel','X',36,B); 
        for sx in(-1,1):
            for y,z in((-.98,1.33),(-1.53,.63)): bolt((s*.60+sx*.092,y,z),B,'X',sx,.020)
        ram((s*.60,-.42,.66),(s*.60,-1.05,1.20),.045,B,.55)
    rod('cross',(-.60,-.70,1.27),(.60,-.70,1.27),.045,'greend',B)
    # трал: щит, щёки, ротор с молотками
    S=part('shield',(0,-.95,.34),(0,0,0),(.0,.5)); yr,zr=-1.98,.50
    cheek=rpoly([(-1.52,.98,.06),(-1.40,.60,.05),(-1.56,.10,.05),(-2.38,.02,.05),(-2.46,.12,.04),(-2.10,1.00,.08)],.05,10)
    for s in(-1,1):
        pl('cheek',cheek,s*.94,.026,'green',S,[circ(yr,zr,.075,36)]); pl('cheek2',rpoly([(p[0]*.94-.118,p[1]*.84+.07) for p in [(-1.52,.98),(-1.40,.60),(-1.56,.10),(-2.38,.02),(-2.46,.12),(-2.10,1.00)]],.05,8),s*.958,.012,'greend',S,[circ(yr,zr,.10,36)])
        lathe('brg',[(.045,0),(.115,0),(.115,.020),(.085,.036),(.085,.060),(.045,.062)],(s*.960,yr,zr),'steel','X',48,S).rotation_euler=(0,s*pi/2,0)
        for k in range(8): a=k/8*tau; bolt((s*.985,yr+.098*math.cos(a),zr+.098*math.sin(a)),S,'X',s,.011)
        for y,z in((-1.60,.90),(-1.52,.62),(-1.62,.30),(-2.05,.88),(-2.28,.16)): bolt((s*.972,y,z),S,'X',s,.014)
    arc=[(-1.42,.62),(-1.46,.82),(-1.56,.97),(-1.75,1.04),(-1.98,1.05),(-2.22,1.00),(-2.36,.93)]; v=[(x,y,z) for x in(-.93,.93) for y,z in arc]+[(x,y,z-.020) for x in(-.93,.93) for y,z in arc]; n=7; f=[]
    for i in range(6): f+=[(i,i+1,n+i+1,n+i),(2*n+i,3*n+i,3*n+i+1,2*n+i+1)]
    f+=[(0,n,3*n,2*n),(6,2*n+6,3*n+6,n+6)]+[(i,2*n+i,2*n+i+1,i+1) for i in range(6)]+[(n+i,n+i+1,3*n+i+1,3*n+i) for i in range(6)]; poly('roof',v,f,'green',S,.006)
    for x in(-.62,-.20,.20,.62): pl('rib',[(-1.46,.84),(-1.56,.99),(-1.75,1.06),(-1.98,1.07),(-1.98,1.105),(-1.72,1.11),(-1.52,1.03),(-1.42,.86)],x,.016,'greend',S)
    for s in(-1,1): o=pl('mount',rpoly([(-1.62,.52,.05),(-1.42,.54,.05),(-1.42,.80,.05),(-1.56,.84,.05)],.04),s*.70,.030,'greend',S); pl('mount',rpoly([(-1.62,.52,.05),(-1.42,.54,.05),(-1.42,.80,.05),(-1.56,.84,.05)],.04),s*.50,.030,'greend',S)
    for i in range(9): box('flap',(.196,.010,.24),(-.80+i*.20,-2.345,.84),'rubber',.004,S,(.10*math.sin(i*2.1),0,0))
    T=part('rotor',(0,-1.72,.16),(0,0,0),(.05,.6)); sp=bpy.data.objects.new('screw_rotor',None); link(sp,T); sp.location=(0,yr,zr)
    cyl('shaft',.085,1.78,(0,0,0),'hammer','X',48,sp); cyl('ax',.045,1.96,(0,0,0),'steel','X',36,sp)
    for x in lin_(-.86,.86,3): cyl('fl',.125,.022,(x,0,0),'hammer','X',44,sp)
    R2=random.Random(2); HM=None
    for k in range(38):
        a=k*2.39996; x=-.80+1.60*k/37; e=bpy.data.objects.new('g',None); link(e,sp); e.location=(x,0,0); e.rotation_euler=(a,0,0)
        if HM is None:
            HM=[]; box('lug',(.050,.050,.060),(0,0,.100),'hammer',.008,e)
            for i in range(4):
                t=wire('lk',[(.018*math.cos(q),0,.150+i*.044+.030*math.sin(q)) for q in [j/10*tau for j in range(10)]],.0085,'hammer',e); t.data.splines[0].use_cyclic_u=True; 
                if i%2: t.rotation_euler=(0,0,pi/2)
            lathe('hm',[(0,.300),(.022,.302),(.030,.318),(.036,.345),(.058,.372),(.066,.395),(.064,.420),(.050,.438),(0,.446)],(0,0,0),'hammer','Z',28,e); HM=list(e.children)
        else:
            for o in HM: c=link(bpy.data.objects.new(o.name,o.data),e); c.matrix_local=o.matrix_local.copy(); [c.modifiers.new(m.name,m.type) and None for m in []]
    # привод ротора: гидромотор и шланги
    for s in(-1,1): cyl('hm',.080,.15,(s*.80,yr+.20,zr+.34),'greend','X',40,S); wire('hs',[(s*.72,yr+.24,zr+.38),(s*.66,-1.55,1.12),(s*.62,-1.15,1.34),(s*.56,-.60,1.22),(s*.45,-.30,1.03)],.020,'rubber',S if False else B)
    R=bpy.data.objects.new('URAN',None); link(R)
    for e in kit.PARTS:
        if not e.parent: e.parent=R
    R['len']=SH[0][1]; return R
