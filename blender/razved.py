# Казахстанский робот-разведчик по рис. 7.5 учебника (стр. 126). Внутренности — реконструкция. Вперёд -Y, метры, земля z=0
from kit import *
import kit
from obzor import rpoly,yz,bolt
import bmesh as BM
WR,WW=.165,.105; WH=[(s,y) for s in(-1,1) for y in(-.375,.335)]
def camo():   # зелёный, жёлтый, сизый; снизу грязь
    m=mat('camo',(.05,.11,.03),.42,0,.35,.08,160); nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); g=N.new('ShaderNodeNewGeometry'); tc=N.new('ShaderNodeTexCoord')
    def noise(sc,off,det=2,dist=1.2): mp=N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=off; L.new(tc.outputs['Object'],mp.inputs[0]); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=det; t.inputs['Distortion'].default_value=dist; L.new(mp.outputs[0],t.inputs['Vector']); return t.outputs[0]
    def step(o,a,c): r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=c; L.new(o,r.inputs[0]); return r.outputs[0]
    def mix(f,a,bc): x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(f,x.inputs[0]); (L.new(a,x.inputs[6]) if not isinstance(a,tuple) else setattr(x.inputs[6],'default_value',(*a,1))); x.inputs[7].default_value=(*bc,1); return x.outputs[2]
    c=mix(step(noise(3.6,(0,0,0)),.50,.535),(.050,.135,.030),(.022,.060,.032)); c=mix(step(noise(4.3,(4,1,2)),.585,.615),c,(.42,.38,.035)); c=mix(step(noise(4.0,(9,3,5)),.60,.64),c,(.10,.15,.19))
    s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0]); d=step(s.outputs['Z'],.40,.10); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(d,mu.inputs[0]); L.new(step(noise(15,(1,1,1),10,.3),.42,.60),mu.inputs[1]); kit.MAT['camo_dirt']=mu; c=mix(mu.outputs[0],c,(.20,.12,.07)); L.new(c,b.inputs['Base Color']); ro=N.new('ShaderNodeMapRange'); ro.inputs[3].default_value=.40; ro.inputs[4].default_value=.95; L.new(mu.outputs[0],ro.inputs[0]); L.new(ro.outputs[0],b.inputs['Roughness']); del kit.MAT['camo_dirt']; return m
def muddy(name,c,r):   # резина и диск в рыжей грязи
    m=mat(name,c,r,0,0,.2,200); nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); t=N.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=17; t.inputs['Detail'].default_value=11; t.inputs['Roughness'].default_value=.7; tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],t.inputs['Vector']); q=N.new('ShaderNodeMapRange'); q.inputs[1].default_value=.40; q.inputs[2].default_value=.56; L.new(t.outputs[0],q.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(q.outputs[0],x.inputs[0]); x.inputs[6].default_value=(*c,1); x.inputs[7].default_value=(.24,.125,.065,1); L.new(x.outputs[2],b.inputs['Base Color']); return m
ST=[(-.60,(.085,.205),(.130,.250),(.085,.268)),(-.43,(.165,.130),(.232,.262),(.165,.318)),(-.15,(.170,.120),(.240,.275),(.128,.478)),(.32,(.170,.120),(.240,.275),(.128,.486)),(.53,(.150,.165),(.212,.275),(.120,.415))]
def shell(name,rows,m,P,close_top=False,close_bot=False,th=.0035):   # оболочка по сечениям: rows — какие точки сечения брать
    v=[];f=[]; k=len(rows)
    for y,*pt in ST:
        for s in(1,-1):
            for r in rows: v.append((s*pt[r][0],y,pt[r][1]))
    n=2*k; S=len(ST)
    for i in range(S-1):
        for s in(0,1):
            for r in range(k-1): a=i*n+s*k+r; f.append((a,a+1,a+1+n,a+n))
        if close_top: a,b=i*n+k-1,i*n+2*k-1; f.append((a,b,b+n,a+n))
        if close_bot: a,b=i*n,i*n+k; f.append((a,b,b+n,a+n))
    for i in(0,S-1): f.append(tuple([i*n+r for r in range(k)]+[i*n+k+r for r in reversed(range(k))]))
    o=mesh(name,v,f,m,25,None,P); q=BM.new(); q.from_mesh(o.data); BM.ops.recalc_face_normals(q,faces=q.faces); q.to_mesh(o.data); q.free(); bev(o,.006,3,12); x=o.modifiers.new('s','SOLIDIFY'); x.thickness=th; x.offset=-1; return o
def fender(s,y,P):
    v=[];f=[]; A=[(-.232,.235),(-.205,.300),(-.110,.372),(.110,.372),(.205,.300),(.232,.235)]
    for dy,z in A: v+=[(s*.225,y+dy,z+.004),(s*.352,y+dy*1.0,z-.004),(s*.366,y+dy,z-.026)]
    for i in range(5):
        for j in range(2): a=i*3+j; f.append((a,a+1,a+4,a+3))
    o=mesh('fen',v,f,'camo',25,None,P); bev(o,.005,2,12); x=o.modifiers.new('s','SOLIDIFY'); x.thickness=.0045; x.offset=0
    for dy,z in A[1:5]: bolt((s*.232,y+dy*.96,z+.007),P,'Z',1,.0035)
def wheel(i,s,y):
    n='wheel'+'RrLl'[(0 if s<0 else 2)+(0 if y<0 else 1)]; full=(s<0 and y<0); T=part(n,(s*.50,-.12 if y<0 else .12,.05) if full else (s*.26,-.03 if y<0 else .05,0),(0,0,0),(.05,.6)); G=bpy.data.objects.new('screw_'+n,None); link(G,T); G.location=(s*.300,y,WR)
    ty=part(n+'T',(s*.0,0,0),(0,0,0),(.4,.9),G) if full else G
    if full: ty['ex']=(-.25,0,0)
    lathe('tyre',[(.098,-.046),(.112,-.052),(.140,-.053),(.153,-.047),(.158,-.036),(.158,.036),(.153,.047),(.140,.053),(.112,.052),(.098,.046),(.098,-.046)],(0,0,0),'tyre','X',72,ty)
    blk=None
    for k in range(24):
        for q in(-1,1):
            a=(k+(q>0)*.5)/24*tau; e=link(bpy.data.objects.new('g',None),ty); e.rotation_euler=(a,0,0)
            if blk is None: b1=box('trd',(.047,.021,.013),(q*.024,0,.1615),'tyre',.0025,e,(0,0,.32)); b2=box('trs',(.012,.019,.020),(q*.051,0,.148),'tyre',.0025,e); blk=(b1,b2)
            else:
                for src,xx,zz,rz in((blk[0],q*.024,.1615,-.32*q),(blk[1],q*.051,.148,0)): c=link(bpy.data.objects.new(src.name,src.data),e); c.location=(xx,0,zz); c.rotation_euler=(0,0,rz); w=c.modifiers.new('b','BEVEL'); w.width=.0025; w.segments=2; w.limit_method='ANGLE'
    rm=part(n+'R',(-.10,0,0),(0,0,0),(.4,.9),G) if full else G; o=s   # диск смотрит наружу
    tube('rim',.099,.090,.092,(0,0,0),'rim','X',64,rm); tube('lip',.104,.090,.006,(o*.045,0,0),'rim','X',64,rm); tube('lip',.104,.090,.006,(-o*.045,0,0),'rim','X',64,rm)
    for k in range(6): a=k/6*tau; e=link(bpy.data.objects.new('g',None),rm); e.rotation_euler=(a,0,0); box('spk',(.012,.026,.062),(o*.024,0,.062),'rim',.004,e); bolt((o*.031,.0,.040),e,'X',o,.0035)
    lathe('hub',[(0,.036),(.018,.036),(.022,.031),(.036,.029),(.038,.020),(.038,.010),(0,.010)],(0,0,0),'rim','X',48,rm).scale=(1,1,o)
    # мотор-колесо: катушки и ротор с магнитами
    if full:
        M=part(n+'M',(.135,0,0),(0,0,0),(.45,.95),G); lathe('st',[(.0,-.020),(.030,-.020),(.030,.020),(0,.020)],(0,0,0),'aludk','X',40,M); cyl('ax',.008,.13,(.03,0,0),'steel','X',24,M)
        for k in range(18):
            a=k/18*tau; e=link(bpy.data.objects.new('g',None),M); e.rotation_euler=(a,0,0); box('tooth',(.030,.0045,.030),(0,0,.045),'steel',.0005,e); box('tip',(.032,.0120,.005),(0,0,.0615),'steel',.0008,e)
            for q in range(5): t=ring_=wire('coil',[(-.0175,-.0045,.034+q*.0048),(.0175,-.0045,.034+q*.0048),(.0195,0,.034+q*.0048),(.0175,.0045,.034+q*.0048),(-.0175,.0045,.034+q*.0048),(-.0195,0,.034+q*.0048)],.0021,'copper',e); t.data.splines[0].use_cyclic_u=True
        Q=part(n+'Q',(.025,0,0),(0,0,0),(.45,.95),G); tube('rt',.0815,.0745,.036,(-.0,0,0),'steel','X',72,Q)
        for k in range(28): a=k/28*tau; e=link(bpy.data.objects.new('g',None),Q); e.rotation_euler=(a,0,0); box('mg',(.032,.0148,.0036),(0,0,.0722),'alu' if k%2 else 'nick',.0004,e)
    return T
def build():
    palette(); camo(); muddy('tyre',(.012,.012,.013),.82); muddy('rim',(.018,.019,.021),.5); mat('nick',(.62,.58,.50),.2,1); mat('frame',(.045,.048,.052),.42,.6,0,.05,500); mat('thermal',(.10,.02,.01),.08,.4,1); mat('spring',(.70,.04,.015),.3,0,.6); mat('batt',(.03,.10,.28),.4,0,.3)
    kit.PARTS.clear(); X=.232
    # рама
    F=part('frame',(0,0,.0),(0,0,0),(0,.4)); 
    for s in(-1,1): box('rail',(.026,.92,.030),(s*.112,-.02,.150),'frame',.004,F); [cyl('lh',.0045,.028,(s*.112,-.40+k*.09,.150),'steel','X',16,F) for k in range(9)]
    for y in(-.44,-.20,.06,.40): box('cr',(.21,.030,.022),(0,y,.150),'frame',.004,F)
    p=plate('deck',rpoly([(-.122,-.36),(.122,-.36),(.122,.33),(-.122,.33)],.02,6),[circ(sx*.095,y,.010,20) for sx in(-1,1) for y in(-.28,-.10,.12,.26)]+[rpoly([(-.03,-.035),(.03,-.035),(.03,.035),(-.03,.035)],.01,4)],.004,'aludk',F); p.location=(0,0,.170)
    for s,y in WH:   # рычаги и пружины
        for dy in(-.052,.052): rod('arm',(s*.120,y+dy,.140),(s*.240,y+dy*.35,.160),.0080,'frame',F)
        box('kn',(.026,.050,.074),(s*.242,y,.165),'aludk',.006,F); a,b=Vector((s*.128,y,.262)),Vector((s*.226,y,.176)); rod('damp',a,b,.0075,'steel',F); d=(b-a); L_=d.length; q=d.to_track_quat('Z','Y'); wire('spr',[a+q@Vector((.0165*math.cos(t*tau/8),.0165*math.sin(t*tau/8),L_*(.12+.74*t/56))) for t in range(57)],.0030,'spring',F); box('tw',(.030,.046,.120),(s*.118,y,.215),'frame',.005,F)
    # нижний корпус и верхняя оболочка
    U=part('tub',(0,0,-.0),(0,0,0),(0,.4)); shell('tub',(0,1),'camo',U,close_bot=True)
    for s,y in WH: fender(s,y,U)
    for s in(-1,1): box('sill',(.010,.26,.030),(s*.236,-.02,.250),'camo',.003,U); [bolt((s*.243,-.13+k*.073,.250),U,'X',s,.0036) for k in range(4)]
    for s in(-1,1): lathe('fl',[(0,0),(.017,0),(.020,.004),(.020,.020),(.017,.022),(.015,.017),(0,.017)],(s*.072,-.585,.232),'black','Y',32,U).rotation_euler=(pi/2,0,0); cyl('fle',.0145,.002,(s*.072,-.603,.232),'headl','Y',28,U) if 'headl' in MAT else None
    wire('towh',[(-.03,-.60,.215),(-.03,-.635,.208),(.03,-.635,.208),(.03,-.60,.215)],.006,'steel',U)
    H=part('shell',(0,.06,.62),(0,0,0),(.08,.6)); shell('up',(1,2),'camo',H,close_top=True)
    for s in(-1,1):
        o=plate('hat',rpoly([(-.052,-.045),(.052,-.045),(.052,.045),(-.052,.045)],.012,5),[],.004,'camo',H); o.location=(s*.0,.02+s*.13,.487); [bolt((qx*.043,.02+s*.13+qy*.036,.489),H,'Z',1,.003) for qx in(-1,1) for qy in(-1,1)]
        wire('gr',[(s*.120,-.10,.482),(s*.120,-.10,.505),(s*.120,.02,.505),(s*.120,.02,.484)],.0045,'black',H)
        for k in range(5): a=Vector((s*.187,-.02+k*.030,.380)); box('vent',(.004,.018,.052),a,'black',.001,H,(0,s*.505,0))
    box('slit',(.092,.004,.022),(0,-.305,.387),'lensdk',.002,H,(.545,0,0)); box('slb',(.106,.004,.034),(0,-.3035,.384),'black',.003,H,(.545,0,0)); label('kz','KZ 24',.052,(0,-.222,.4395),(.545,0,0),'white',H)
    for s in(-1,1): lathe('ab',[(0,0),(.013,0),(.012,.010),(.007,.020),(.005,.045),(0,.045)],(s*.082,-.085,.480),'black','Z',24,H); rod('ant',(s*.082,-.085,.52),(s*.092,-.055,.86),.0022,'black',H)
    # глаза: лидар, камера, тепловизор
    E=part('lidar',(0,.02,.22),(0,0,0),(.4,.9),H); c=(0,.23,.485); lathe('lb',[(0,0),(.046,0),(.046,.010),(.040,.014),(.040,.024),(0,.024)],c,'aludk','Z',56,E); lathe('lg',[(0,.024),(.039,.024),(.0395,.028),(.0395,.058),(.039,.062),(0,.062)],c,'lensdk','Z',64,E); lathe('lt',[(0,.062),(.041,.062),(.043,.066),(.043,.074),(.038,.080),(0,.081)],c,'black','Z',56,E); label('ll','ЛИДАР',.013,(0,.23-.0465,.4902),(pi/2,0,0),'white',E)
    K=part('eyes',(0,-.16,.15),(0,0,0),(.35,.85),H); cy=-.02; tube('kr',.040,.024,.010,(0,cy,.490),'aludk','Z',48,K); box('kn',(.030,.034,.050),(0,cy,.518),'black',.005,K); box('kh',(.128,.066,.062),(0,cy,.572),'camo',.008,K); box('kv',(.134,.090,.005),(0,cy-.010,.606),'black',.002,K)
    for x,r,m in((-.034,.023,'lensdk'),(.034,.019,'thermal')): lathe('cl',[(0,.0),(r+.005,0),(r+.005,-.016),(r+.001,-.019),(r-.001,-.012),(0,-.012)],(x,cy-.033,.572),'black','Y',48,K); lathe('cg',[(0,-.0165),(r*.5,-.0155),(r*.98,-.012),(0,-.012)],(x,cy-.033,.572),m,'Y',44,K)
    cyl('mic',.006,.026,(.076,cy,.585),'black','Y',20,K)
    # мозг и батареи
    B=part('battery',(0,.16,.24),(0,0,0),(.2,.7)); 
    for s in(-1,1): box('bt',(.092,.190,.080),(s*.052,.190,.214),'batt',.006,B); box('bl',(.066,.120,.0008),(s*.052,.190,.2546),'white',0,B); label('b','LI-ION',.026,(s*.052,.200,.2552),(0,0,0),'black',B); label('b','48 В',.018,(s*.052,.165,.2552),(0,0,0),'black',B); [cyl('tm',.006,.012,(s*.052+q*.03,.118,.257),'gold','Z',20,B) for q in(-1,1)]
    box('st',(.200,.018,.004),(0,.140,.256),'black',.001,B); box('st',(.200,.018,.004),(0,.245,.256),'black',.001,B)
    for q,m in enumerate(('wred','wblk')): wire('bw',[(-.022+q*.044,.118,.262),(-.02+q*.04,.085,.290),(-.01+q*.02,.05,.285),(-.005+q*.012,.01,.262)],.0045,m,B)
    C=part('brain',(0,-.14,.30),(0,0,0),(.28,.8)); box('pc',(.170,.190,.040),(0,-.115,.200),'aludk',.005,C)
    for i in range(15): box('pf',(.0035,.180,.018),(-.077+i*.011,-.115,.228),'alu',.0006,C)
    label('pl','КОМПЬЮТЕР',.021,(0,-.2106,.200),(pi/2,0,0),'white',C)
    for i in range(5): lathe('cn',[(0,0),(.0085,0),(.0085,.010),(.0065,.012),(.0065,.020),(0,.020)],(-.060+i*.030,-.019,.200),'gold','Y',20,C); wire('cw',[(-.060+i*.030,.002,.200),(-.055+i*.028,.020,.206),(-.05+i*.024,.028,.180)],.0036,('black','wyel','black','blue','wred')[i],C)
    D=part('driver',(0,-.30,.16),(0,0,0),(.3,.8)); box('dr',(.150,.110,.030),(0,-.290,.192),'black',.004,D); [box('df',(.140,.004,.014),(0,-.335+i*.0125,.214),'aludk',.0006,D) for i in range(8)]; label('dl','МОТОРЫ',.018,(0,-.3456,.192),(pi/2,0,0),'white',D)
    for s in(-1,1):
        for q,m in enumerate(('wyel','blue','wblk')): wire('mw',[(s*.075,-.30+q*.012,.190),(s*.10,-.31+q*.012,.20),(s*.115,-.33+q*.010,.175)],.0034,m,D)
    for i,(s,y) in enumerate(WH): wheel(i,s,y)
    R=bpy.data.objects.new('RAZVED',None); link(R)
    for e in kit.PARTS:
        if not e.parent: e.parent=R
    return R
