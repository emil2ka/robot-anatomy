# Пульт оператора: кейс с экранами, джойстики, радио, батарея. Учебная реконструкция. Оператор сидит со стороны -Y, метры, стол z=.74
from kit import *
import kit
from obzor import rpoly,bolt
ROOT=HERE+'/..'
def scr(name,img,em=1.0):   # светящийся экран с кадром нашей же съёмки
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(img)); u=N.new('ShaderNodeUVMap'); L.new(u.outputs[0],t.inputs[0]); L.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=em; b.inputs['Base Color'].default_value=(.005,.005,.006,1); b.inputs['Roughness'].default_value=.18; b.inputs['Coat Weight'].default_value=.6; MAT[name]=m
def pane(name,w,h,m,P,c,crop=(0,0,1,1)):   # плоскость экрана: смотрит вдоль +Z узла
    o=mesh(name,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,0,None,P); o.location=c; uv=o.data.uv_layers.new(name='UVMap'); a,b,cc,d=crop
    for i,q in enumerate(((a,b),(cc,b),(cc,d),(a,d))): uv.data[i].uv=q
    return o
def rbox(name,w,d,h,c,m,P,r=.03,b=.004):   # скруглённая коробка
    o=plate(name,rpoly([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],r,8),[],h,m,P); o.data.bevel_depth=b; o.data.bevel_resolution=3; o.location=c; return o
def ring(name,w,d,t,h,c,m,P,r=.03,b=.002): o=plate(name,rpoly([(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)],r,8),[rpoly([(-w/2+t,-d/2+t),(-w/2+t,d/2-t),(w/2-t,d/2-t),(w/2-t,-d/2+t)],max(.004,r-t),8)],h,m,P); o.data.bevel_depth=b; o.data.bevel_resolution=2; o.location=c; return o
def stick(P,x,y,z):
    G=bpy.data.objects.new('stk',None); link(G,P); G.location=(x,y,z); lathe('sb',[(0,0),(.034,0),(.034,.004),(.030,.007),(.026,.007),(.022,.018),(.024,.021),(.018,.030),(.020,.033),(.013,.042),(0,.042)],(0,0,0),'rubber','Z',48,G); cyl('ss',.0048,.050,(0,0,.055),'steel','Z',20,G)
    lathe('sk',[(0,.072),(.009,.072),(.0125,.080),(.0135,.092),(.0128,.108),(.0140,.116),(.0135,.124),(.0095,.128),(.007,.1265),(0,.1262)],(0,0,0),'black','Z',44,G)
    for k in range(14): a=k/14*tau; box('kn',(.0016,.0016,.022),(.0136*math.cos(a),.0136*math.sin(a),.095),'black',.0004,G)
    G.rotation_euler=(-.10,.07 if x<0 else -.05,0); return G
def build():
    palette(); mat('case',(.055,.066,.045),.55,0,0,.35,260,'paint'); mat('caseb',(.014,.016,.015),.6,0,0,.25,400); mat('panel',(.022,.024,.026),.42,.6,0,.05,900); mat('foam',(.02,.02,.022),.95,0,0,.6,500); mat('btn',(.75,.75,.73),.5); mat('redb',(.75,.02,.012),.3,0,.5,0,0,None,.6); mat('lcd',(.05,.35,.30),.2,0,.8,0,0,None,1.4); mat('tablet',(.26,.17,.09),.55,0,.1,.2,90,'wood'); mat('canvas',(.10,.115,.07),.92,0,0,.7,900)
    O=ROOT+'/work/out/'; scr('s_fly',O+'sapsan_fly/frames/0030.jpg'); scr('s_uran',ROOT+'/work/out/uc/frames/0020.jpg'); scr('s_ob',O+'obzor_fly/frames/0040.jpg'); kit.PARTS.clear(); Z=.74
    # стол (не разбирается)
    TB=bpy.data.objects.new('table',None); link(TB)
    for k in range(7): box('tb',(1.56,.096,.022),(0,-.30+k*.100,Z-.012),'tablet',.003,TB)
    for sx in(-1,1):
        box('tr',(.045,.70,.035),(sx*.62,0,Z-.042),'black',.003,TB)
        for sy in(-1,1): rod('leg',(sx*.62,sy*.28,Z-.05),(sx*.62,-sy*.30,.01),.014,'aludk',TB)
        rod('lb',(sx*.62,-.30,.02),(sx*.62,.30,.02),.012,'aludk',TB)
    rod('lx',(-.62,0,.36),(.62,0,.36),.010,'aludk',TB)
    W,D=.62,.42
    # нижняя половина кейса
    B=part('base',(0,0,.0),(0,0,0),(0,.4)); ring('bs',W,D,.012,.115,(0,0,Z+.0615),'case',B,.035,.004); rbox('bb',W-.01,D-.01,.006,(0,0,Z+.005),'case',B,.03,.002)
    for x in(-.20,-.07,.07,.20): box('rib',(.022,.010,.10),(x,-D/2-.003,Z+.060),'case',.003,B); box('rib',(.022,.010,.10),(x,D/2+.003,Z+.060),'case',.003,B)
    for sx in(-1,1):
        box('lt',(.052,.014,.060),(sx*.235,-D/2-.009,Z+.082),'caseb',.004,B); box('lt2',(.040,.008,.030),(sx*.235,-D/2-.019,Z+.092),'steel',.003,B)
        for sy in(-1,1): lathe('foot',[(0,0),(.017,0),(.015,-.012),(0,-.012)],(sx*.26,sy*.17,Z+.012),'rubber','Z',28,B)
    wire('hnd',[(-.075,-D/2-.006,Z+.045),(-.070,-D/2-.040,Z+.045),(0,-D/2-.046,Z+.045),(.070,-D/2-.040,Z+.045),(.075,-D/2-.006,Z+.045)],.010,'caseb',B); ring('gas',W-.006,D-.006,.006,.006,(0,0,Z+.123),'rubber',B,.034,.001)
    # панель с органами управления
    P=part('desk',(0,-.17,.15),(0,0,0),(.12,.62)); zp=Z+.112; plate('pn',rpoly([(-.292,-.192),(.292,-.192),(.292,.192),(-.292,.192)],.026,8),[circ(-.195,-.055,.036,40),circ(.195,-.055,.036,40)],.005,'panel',P).location=(0,0,zp)
    for x,y in [(sx*.275,sy*.176) for sx in(-1,1) for sy in(-1,1)]+[(sx*.275,0) for sx in(-1,1)]+[(0,sy*.18) for sy in(-1,1)]: bolt((x,y,zp+.0025),P,'Z',1,.0048)
    J=part('sticks',(0,-.05,.13),(0,0,0),(.30,.85),P); stick(J,-.195,-.055,zp); stick(J,.195,-.055,zp)
    for sx in(-1,1): tube('bz',.044,.0355,.004,(sx*.195,-.055,zp+.004),'aludk','Z',56,J); label('jl',('КУРС','КАМЕРА')[sx>0],.016,(sx*.195,-.125,zp+.0032),(0,0,0),'white',P)
    # клавиши, тумблеры, крутилки, предохранитель
    for r in range(3):
        for c in range(6): box('key',(.0215,.0185,.009),(-.0675+c*.027,-.150+r*.024,zp+.007),'caseb' if (r+c)%5 else 'btn',.0025,P)
    for i in range(6):
        x=-.255+i*.040; lathe('tn',[(0,0),(.0078,0),(.0078,.004),(.0052,.005),(.0052,.010),(0,.010)],(x,.135,zp+.0025),'steel','Z',6,P); rod('tl',(x,.135,zp+.011),(x+(.004 if i%2 else -.002),.135+(.010 if i%3 else -.010),zp+.030),.0026,'chr' if 'chr' in MAT else 'alu',P); cyl('led',.0032,.004,(x,.160,zp+.0035),('ledg','ledg','ledr','ledg','ledg','orange')[i],'Z',18,P); label('tl',('РАДИО','ФАРЫ','СТОП','ВИДЕО','КАРТА','МОТОР')[i],.0085,(x,.112,zp+.0032),(0,0,0),'white',P)
    for i in range(3): x=.105+i*.062; lathe('kb',[(0,0),(.0185,0),(.0185,.003),(.0155,.004),(.0145,.017),(.0125,.019),(0,.019)],(x,.135,zp+.0025),'black','Z',40,P); box('ki',(.0016,.012,.001),(x,.141,zp+.0220),'white',0,P); [box('kt',(.0009,.0035,.0006),(x+.0235*math.sin(a),.135+.0235*math.cos(a),zp+.0029),'white',0,P,(0,0,-a)) for a in[-2.2+q*.44 for q in range(11)]]
    box('lcf',(.160,.052,.006),(0,.050,zp+.004),'black',.002,P); box('lcd',(.148,.040,.001),(0,.050,zp+.0076),'lcd',0,P); label('lt','СВЯЗЬ 98%   ВЫСОТА 1200 М',.0115,(0,.057,zp+.0084),(0,0,0),'black',P); label('lt','СКОРОСТЬ 96 КМ/Ч   БАТАРЕЯ 74%',.0105,(0,.042,zp+.0084),(0,0,0),'black',P)
    X=part('stop',(0,-.02,.07),(0,0,0),(.55,.95),P); lathe('sr',[(0,0),(.024,0),(.024,.005),(.016,.006),(.016,.014),(0,.014)],(0,-.052+.0,zp+.0025),'yellow','Z',44,X); lathe('sb',[(0,.014),(.010,.014),(.020,.018),(.0205,.024),(.017,.029),(0,.031)],(0,-.052,zp+.0025),'redb','Z',52,X)
    # плата и радио под панелью
    E=part('radio',(-.47,-.02,.17),(0,0,0),(.25,.8)); rn=random.Random(5); ze=Z+.055
    box('rp',(.30,.30,.0018),(-.12,.0,ze),'pcb',.0002,E); used=[]
    for w_,h_,d_,mm,q in((.036,.036,.004,'chip',2),(.060,.045,.012,'alu',2),(.022,.022,.003,'chip',4),(.030,.018,.008,'aludk',3),(.012,.012,.010,'alu',5)):
        for _ in range(q):
            for _t in range(60):
                x=rn.uniform(-.26+w_/2,.02-w_/2); y=rn.uniform(-.14+h_/2,.14-h_/2)
                if all(abs(x-a)>(w_+c)/2+.004 or abs(y-b)>(h_+d)/2+.004 for a,b,c,d in used): used.append((x,y,w_,h_)); box('ic',(w_,h_,d_),(x,y,ze+.0009+d_/2),mm,.0005,E); break
    for _ in range(150):
        x=rn.uniform(-.262,.022); y=rn.uniform(-.142,.142)
        if any(abs(x-a)<c/2+.002 and abs(y-b)<d/2+.002 for a,b,c,d in used): continue
        k=rn.choice([(.0022,.0012),(.0016,.0009),(.0040,.0024)]); box('smd',(k[0],k[1],.0014),(x,y,ze+.0016),rn.choice(['chip','wwht','gold','copper']),0,E)
    for i in range(4): cyl('sma',.0042,.014,(-.235+i*.022,.155,ze+.006),'gold','Y',20,E); wire('coax',[(-.235+i*.022,.163,ze+.006),(-.235+i*.022,.185,ze+.012),(-.20+i*.015,.19,ze+.035)],.0022,'black',E)
    box('rl',(.10,.030,.0006),(-.19,.128,ze+.0014),'white',0,E); label('r','РАДИОМОДУЛЬ',.015,(-.19,.128,ze+.0019),(0,0,0),'black',E)
    A=part('battery',(.40,-.02,.14),(0,0,0),(.25,.8)); rbox('bt',.20,.28,.058,(.165,0,ze+.004),'caseb',A,.012,.003); box('bl',(.150,.12,.0008),(.165,-.03,ze+.0345),'yellow',0,A); label('b1','БАТАРЕЯ',.030,(.165,-.010,ze+.0352),(0,0,0),'black',A); label('b2','6 ЧАСОВ РАБОТЫ',.0135,(.165,-.050,ze+.0352),(0,0,0),'black',A)
    for q,mm in((.13,'wred'),(.15,'wblk')): wire('bw',[(q,.145,ze+.01),(q-.01,.175,ze+.03),(q-.05,.17,ze+.05),(q-.09,.13,ze+.04)],.0042,mm,A)
    box('bc',(.040,.018,.016),(.14,.146,ze+.008),'yellow',.002,A)
    # крышка с экранами: петля сзади, наклон 107°
    H=bpy.data.objects.new('hinge',None); link(H); H.location=(0,D/2-.002,Z+.128); H.rotation_euler=(math.radians(73),0,0)   # локально: X вправо, Y вверх по крышке, Z к оператору
    C=part('lid',(0,.02,-.16),(0,0,0),(.10,.6),H); rbox('ls',W,D,.050,(0,D/2,-.030),'case',C,.035,.004); ring('lr',W,D,.012,.030,(0,D/2,.000),'case',C,.035,.003)
    for x in(-.20,-.07,.07,.20): box('lrib',(.022,D*.8,.010),(x,D/2,-.060),'case',.003,C)
    F=part('screens',(0,.20,.09),(0,0,0),(.30,.85),H); plate('bez',rpoly([(-.290,.012),(.290,.012),(.290,D-.012),(-.290,D-.012)],.024,8),[],.012,'panel',F).location=(0,0,.004)
    pane('m',.352,.198,'s_fly',F,(-.098,.292,.0118)); ring('mf',.366,.212,.007,.004,(-.098,.292,.0115),'black',F,.006,.001); pane('m1',.166,.0935,'s_uran',F,(.190,.344,.0118)); pane('m2',.166,.0935,'s_ob',F,(.190,.238,.0118))
    for yy in(.344,.238): ring('mf',.178,.1055,.006,.004,(.190,yy,.0115),'black',F,.005,.001)
    hud=[('l',-.232,.292,.0010,.060),('l',.036,.292,.0010,.060)]
    for q in range(4): sx,sy=(-1,1)[q%2],(-1,1)[q//2]; box('h',(.026,.0012,.0004),(-.098+sx*.040,.292+sy*.032,.0125),'white',0,F); box('h',(.0012,.018,.0004),(-.098+sx*.053,.292+sy*.0236,.0125),'white',0,F)
    for x_,y_,w_,h_ in((-.223,.378,.090,.021),(-.193,.203,.150,.018),(.136,.380,.054,.0145),(.143,.274,.068,.0145)): box('hb',(w_,h_,.0003),(x_,y_,.0122),'black',0,F)
    label('h1','SAPSAN 3000',.015,(-.262,.378,.0125),(0,0,0),'white',F,'LEFT'); label('h2','ЦЕЛЬ? РЕШАЕТ ЧЕЛОВЕК',.012,(-.262,.203,.0125),(0,0,0),'white',F,'LEFT'); label('h3','УРАН-6',.0105,(.112,.380,.0125),(0,0,0),'white',F,'LEFT'); label('h4','ОБЗОР-600',.0105,(.112,.274,.0125),(0,0,0),'white',F,'LEFT')
    for x in(-.272,.272):
        for y in(.030,.392): bolt((x,y,.010),F,'Z',1,.0048)
    for i in range(12): box('sp',(.0028,.030,.002),(-.230+i*.0065,.120-.02,.0108),'black',.0006,F)
    for i in range(5): box('sbtn',(.030,.013,.005),(-.110+i*.040,.100,.012),'btn',.002,F); 
    label('sl','ПУЛЬТ ОПЕРАТОРА',.026,(.175,.100,.0108),(0,0,0),'white',F)
    # антенна на треноге и гарнитура
    T=part('ant',(.10,.06,.10),(0,0,0),(.0,.5)); a0=Vector((.95,.42,0))
    for k in range(3): a=k/3*tau+.4; rod('tl',a0+Vector((0,0,.72)),a0+Vector((.34*math.cos(a),.34*math.sin(a),.0)),.011,'aludk',T)
    rod('mst',a0+Vector((0,0,.55)),a0+Vector((0,0,1.62)),.013,'aludk',T); box('mh',(.05,.05,.06),a0+Vector((0,0,.72)),'black',.006,T); g=bpy.data.objects.new('g',None); link(g,T); g.location=a0+Vector((0,-.03,1.50)); g.rotation_euler=(math.radians(74),0,math.radians(-32)); rbox('pa',.26,.26,.022,(0,0,0),'btn',g,.02,.004); rbox('pb',.20,.20,.02,(0,0,-.02),'aludk',g,.02,.002); label('pl','АНТЕННА',.030,(0,-.09,.0155),(0,0,0),'black',g); wire('cb',[a0+Vector((0,.01,1.46)),a0+Vector((.05,.06,1.1)),a0+Vector((-.04,.05,.7)),Vector((.70,.30,.60)),Vector((.52,.26,Z+.03)),Vector((.32,.12,Z+.05))],.0055,'black',T)
    K=part('headset',(-.02,-.13,.05),(0,0,.3),(.1,.7)); hc=Vector((-.52,-.13,Z)); 
    for s in(-1,1): lathe('cup',[(0,-.016),(.034,-.016),(.042,-.008),(.042,.006),(.038,.014),(0,.016)],hc+Vector((s*.074,0,.044)),'case','X',48,K); lathe('pad',[(.018,0),(.030,-.009),(.041,0),(.030,.009),(.018,0)],hc+Vector((s*.054,0,.044)),'rubber','X',48,K)
    wire('band',[hc+Vector((-.080,0,.06)),hc+Vector((-.088,.05,.10)),hc+Vector((-.05,.135,.115)),hc+Vector((0,.155,.118)),hc+Vector((.05,.135,.115)),hc+Vector((.088,.05,.10)),hc+Vector((.080,0,.06))],.0075,'black',K); wire('mic',[hc+Vector((-.088,-.01,.035)),hc+Vector((-.10,-.08,.02)),hc+Vector((-.05,-.135,.016)),hc+Vector((-.01,-.145,.016))],.0028,'black',K); lathe('mc',[(0,-.012),(.008,-.010),(.010,0),(.008,.010),(0,.012)],hc+Vector((.004,-.146,.016)),'foam','X',24,K)
    # складной стул оператора
    q0=Vector((0,-.88,0)); CH=bpy.data.objects.new('chair',None); link(CH)
    for sx in(-1,1): rod('c',q0+Vector((sx*.23,.20,0)),q0+Vector((sx*.23,-.20,.46)),.012,'black',CH); rod('c',q0+Vector((sx*.23,-.20,0)),q0+Vector((sx*.23,.20,.46)),.012,'black',CH); rod('c',q0+Vector((sx*.23,-.20,.46)),q0+Vector((sx*.23,-.30,.90)),.012,'black',CH)
    mesh('seat',[q0+Vector((sx*.225,-.20+.40*j/8,.462-.035*math.sin(pi*j/8))) for j in range(9) for sx in(-1,1)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(8)],'canvas',60,None,CH).modifiers.new('s','SOLIDIFY').thickness=.004; mesh('bk',[q0+Vector((sx*.225,-.245-.055*j/6-.02*0,.62+.26*j/6)) for j in range(7) for sx in(-1,1)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(6)],'canvas',60,None,CH).modifiers.new('s','SOLIDIFY').thickness=.004
    R=bpy.data.objects.new('PULT',None); link(R)
    for e in list(kit.PARTS)+[TB,H,CH]:
        if not e.parent: e.parent=R
    return R
