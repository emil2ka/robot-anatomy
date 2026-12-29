# ТНПА «Обзор-600» по рис. 7.4 учебника (стр. 125). Внутренности — реконструкция. Вперёд -Y, метры
from kit import *
import kit
def sq(cx,cy,w,h,e=.5,n=64,rot=0):   # скруглённый прямоугольник (суперэллипс)
    P=[]
    for i in range(n):
        a=i/n*tau; c,s=math.cos(a),math.sin(a); x=math.copysign(abs(c)**e,c)*w/2; y=math.copysign(abs(s)**e,s)*h/2; P.append((cx+x*math.cos(rot)-y*math.sin(rot),cy+x*math.sin(rot)+y*math.cos(rot)))
    return P
def rpoly(pts,r=.03,n=8):   # многоугольник со скруглёнными углами
    out=[]; N=len(pts)
    for i in range(N):
        p,a,b=Vector(pts[i][:2]),Vector(pts[i-1][:2]),Vector(pts[(i+1)%N][:2]); rr=pts[i][2] if len(pts[i])>2 else r
        u,v=(a-p).normalized(),(b-p).normalized(); th=u.angle(v); d=min(rr/math.tan(th/2),(a-p).length*.49,(b-p).length*.49); q0,q1=p+u*d,p+v*d
        for k in range(n+1): t=k/n; out.append(tuple((q0*(1-t)**2+p*2*t*(1-t)+q1*t*t)))
    return out
def yz(o,x): o.matrix_local=Matrix(((0,0,1,x),(1,0,0,0),(0,1,0,0),(0,0,0,1))); return o
def bolt(p,P,ax='X',s=1,r=.006,m='steel'):
    o=lathe('bolt',[(0,0),(r*1.7,0),(r*1.7,.0012),(r,.0012),(r,.0052),(r*.9,.006),(r*.52,.006),(r*.52,.0028),(0,.0028)],p,m,'Z',20,P)
    o.rotation_euler={'X':(0,s*pi/2,0),'Y':(-s*pi/2,0,0),'Z':(0 if s>0 else pi,0,0)}[ax]; return o
def thruster(name,c,axis,ex,t,flip=1,cage=True):
    T=part(name,ex,(0,0,0),t); G=bpy.data.objects.new('g',None); link(G,T); G.location=c; G.rotation_euler={'Y':(0,0,0),'Z':(pi/2,0,0),'X':(0,0,pi/2)}[axis]
    lathe('noz',[(.052,-.030),(.058,-.031),(.0605,-.024),(.0595,.0),(.0565,.022),(.0545,.0275),(.052,.027),(.0495,.018),(.0488,0),(.0495,-.02),(.052,-.030)],(0,0,0),'black','Y',72,G)
    for k in range(4 if cage else 3): a=k/(4 if cage else 3)*tau+.4; o=box('vane',(.0022,.026,.030),(.034*math.cos(a),.012,.034*math.sin(a)),'black',.0008,G,(0,-a+pi/2,0))
    lathe('mot',[(0,-.012),(.010,-.012),(.0185,-.006),(.0195,.0),(.0195,.052),(.0165,.062),(.008,.066),(0,.066)],(0,.006,0),'alu','Y',48,G)
    for k in range(10): a=k/10*tau; box('fin',(.0012,.034,.0040),(.0205*math.cos(a),.034,.0205*math.sin(a)),'aludk',.0003,G,(0,-a+pi/2,0))
    P=part(name+'P',(0,0,0),(0,0,0),(.55,1),T); g2=bpy.data.objects.new('g',None); link(g2,P); g2.location=c; g2.rotation_euler=G.rotation_euler; P['ex']=tuple(Vector((0,-.085,0)).rotate(G.rotation_euler) or (G.rotation_euler.to_matrix()@Vector((0,-.085,0))))
    S=bpy.data.objects.new('screw_'+name,None); link(S,g2)
    lathe('hub',[(0,-.016),(.006,-.0155),(.011,-.011),(.0125,-.004),(.0125,.006),(0,.006)],(0,-.010,0),'orange','Y',40,S)
    for b in range(4):
        a0=b/4*tau; v=[];f=[]; R=[.011,.018,.026,.034,.041,.046,.0478]; n=12
        for r in R:
            ch=.030*math.sin(pi*(.22+.62*(r-.011)/.0368)); pt=math.atan2(.020,r)*1.05; sk=.35*((r-.011)/.037)**2
            for i in range(2*n):
                k=i if i<n else 2*n-1-i; u=(1-math.cos(pi*k/(n-1)))/2; hi,lw=af(u,.11,.05); a=(u-.5)*ch; h=(hi if i<n else lw)*ch; ta=a0+sk+(a*math.cos(pt)-h*math.sin(pt))/r
                v.append((r*math.cos(ta),-.012+a*math.sin(pt)+h*math.cos(pt),r*math.sin(ta)))
        m=2*n
        for i in range(len(R)-1):
            for j in range(m): f.append((i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j))
        f.append(tuple(range((len(R)-1)*m,len(R)*m))); mesh('bl',v,f,'orange',50,None,S)
    return T
def build():
    palette(); mat('hdpe',(.010,.0105,.012),.46,0,0,.10,700); mat('lime',(.20,.62,.015),.34,0,.55,.05,240,'paint'); mat('inox',(.70,.71,.72),.13,1,0,.02,60); mat('dome',(1,1,1),.0,0,0,0,0,None,0,1.); mat('tether',(.95,.50,.01),.42,0,.2,.05,400); mat('lamp',(1,.93,.80),.3,0,0,0,0,None,60); mat('brass',(.80,.52,.18),.24,1); mat('foam',(.05,.05,.055),.9)
    kit.PARTS.clear()
    X=.185
    # боковины
    out=rpoly([(-.36,.045,.13),(.27,.012,.05),(.375,.10,.06),(.345,.375,.07),(.20,.425,.05),(-.17,.425,.12),(-.36,.36,.17)],.05,14)
    win=rpoly([(-.165,.060,.045),(.255,.050,.03),(.322,.115,.04),(.312,.185,.03),(-.060,.196,.035),(-.165,.17,.05)],.03,10)
    slot=rpoly([(.0,.352,.012),(.215,.352,.012),(.215,.388,.012),(.0,.388,.012)],.012,8)
    cyw=circ(-.185,.225,.079,72)
    for s in(-1,1):
        P=part('side'+('L' if s>0 else 'R'),(s*.34,0,0),(0,0,0),(0,.5)); o=plate('side',out,[win,slot,cyw],.0125,'hdpe',P); o.data.bevel_depth=.0014; o.data.bevel_resolution=3; yz(o,s*X)
        for y,z in((-.33,.12),(-.31,.32),(-.06,.215),(.10,.215),(.29,.235),(.31,.33),(-.10,.40),(.12,.40),(-.24,.055),(.05,.037),(.27,.035)):
            bolt((s*(X+.0070),y,z),P,'X',s); 
        S=part('bolts'+('L' if s>0 else 'R'),(s*.07,0,0),(0,0,0),(.45,.9),P)
        for y,z in((-.20,.395),(.03,.30),(.20,.30),(.335,.20)): bolt((s*(X+.0070),y,z),S,'X',s,.0072)
    # поплавок
    F=part('float',(0,.02,.20),(0,0,0),(.05,.55)); w=X-.010; v=[];f=[]; Ys=[-.225,-.222,-.212,-.196,-.17,-.10,0,.10,.20,.262,.288,.303,.311,.313]; n=48
    for y in Ys:
        t=min(1,max(0,min((y+.226)/.045,(.314-y)/.045))); k=math.sqrt(max(0,1-(1-t)**2))*.32+.68 if t<1 else 1; hh=.052*(1 if y<.12 else 1-.18*((y-.12)/.19)**2)
        for (a,b) in sq(0,0,2*w*(.90+.10*k),2*hh*k,.30,n): v.append((a,y,.366+b-(0 if y<.12 else .010*((y-.12)/.19)**2)))
    for i in range(len(Ys)-1):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    f+=[tuple(range(n)),tuple(range((len(Ys)-1)*n,len(Ys)*n))]; o=mesh('float',v,f,'lime',50,None,F)
    import bmesh as bmm; b_=bmm.new(); b_.from_mesh(o.data); bmm.ops.recalc_face_normals(b_,faces=b_.faces); b_.to_mesh(o.data); b_.free()
    label('nm','ОБЗОР-600',.062,(0,-.02,.4187),(0,0,0),'white',F)
    for x in(-.12,.12):
        for y in(-.13,.22): tube('ins',.0105,.0055,.004,(x,y,.4175),'steel','Z',28,F)
    # прочный корпус-цилиндр вдоль X: стальная труба, крышки, начинка
    cy,cz,r=-.185,.225,.074; L=.30
    H=part('hull',(0,-.17,.02),(0,0,0),(.10,.6)); tube('hull',r,r-.0045,L,(0,cy,cz),'inox','X',128,H)
    for x in(-.10,.10): tube('band',r+.0024,r+.0002,.016,(x,cy,cz),'black','X',96,H); box('clasp',(.016,.014,.012),(x,cy,cz+r+.006),'steel',.0015,H)
    for s in(-1,1):
        C=part('cap'+('L' if s>0 else 'R'),(s*.20,0,0),(0,0,0),(.45,.9),H); G=bpy.data.objects.new('g',None); link(G,C); G.location=(s*L/2,cy,cz); G.rotation_euler=(0,s*pi/2,0)
        lathe('cap',[(0,.012),(.030,.012),(.034,.0095),(r-.010,.0095),(r-.002,.0075),(r-.002,.0),(r-.006,-.001),(r-.006,-.006),(r-.0085,-.006),(r-.0085,-.010),(r-.006,-.010),(r-.006,-.022),(0,-.022)],(0,0,0),'black','Z',96,G)
        lathe('oring',[(r-.0082,-.0095),(r-.0052,-.0088),(r-.0046,-.008),(r-.0052,-.0068),(r-.0082,-.0062)],(0,0,0),'orange','Z',96,G)
        for k in range(8): a=k/8*tau; bolt((.056*math.cos(a),.056*math.sin(a),.0095),G,'Z',1,.0042)
        for k in range(4 if s>0 else 3):
            a=k/4*tau+.5; q=(.026*math.cos(a),.026*math.sin(a),.012); lathe('conn',[(.0,0),(.0095,0),(.0095,.007),(.0078,.009),(.0078,.022),(.0062,.026),(0,.026)],q,'brass','Z',28,G)
            wire('cab',[(q[0],q[1],.034),(q[0]*1.05,q[1]*1.05,.052),(q[0]*1.8+.01,q[1]*1.8,.064),(q[0]*2.6+.02,q[1]*2.4-.01,.058)],.0034,('black','tether','black','blue')[k],G)
    E=part('brain',(0,-.22,.0),(0,0,0),(.35,.85),H); 
    for y,z in((-.045,-.030),(.045,-.030),(-.045,.038),(.045,.038)): rod('rail',(-.125,cy+y,cz+z),(.125,cy+y,cz+z),.0026,'steel',E)
    for x in(-.122,-.02,.122): p=plate('disc',circ(0,0,.064,56),[circ(.0,.0,.012),circ(.045,.030,.0028,12),circ(-.045,.030,.0028,12)]+[circ(.034*math.cos(a),.034*math.sin(a),.007,16) for a in(1.57,-1.0,-2.1)],.0026,'aludk',E); yz(p,x); p.location=(x,cy,cz)
    R2=random.Random(11)
    def board(x0,x1,y0,y1,z,P,m='pcb',n=46):
        box('pcb',(x1-x0,y1-y0,.0016),((x0+x1)/2,(y0+y1)/2,z),m,.0002,P); u=[]
        for w_,h_,d_,mm in((.020,.020,.0024,'chip'),(.013,.016,.0020,'chip'),(.022,.015,.0040,'alu'),(.010,.010,.0018,'chip')):
            for _ in range(30):
                x=R2.uniform(x0+w_/2+.004,x1-w_/2-.004); y=R2.uniform(y0+h_/2+.003,y1-h_/2-.003)
                if all(abs(x-a)>(w_+c)/2+.003 or abs(y-b)>(h_+d)/2+.003 for a,b,c,d in u): u.append((x,y,w_,h_)); box('ic',(w_,h_,d_),(x,y,z+.0008+d_/2),mm,.0003,P); break
        for _ in range(n):
            x=R2.uniform(x0+.003,x1-.003); y=R2.uniform(y0+.003,y1-.003)
            if any(abs(x-a)<c/2+.0015 and abs(y-b)<d/2+.0015 for a,b,c,d in u): continue
            k=R2.choice([(.0016,.0008),(.001,.0006),(.0026,.0014),(.003,.0025)]); box('smd',(k[0],k[1],.0012),(x,y,z+.0014),R2.choice(['chip','wwht','gold','copper']),0,P)
        for k in range(5): cyl('cap',.0028,.0065,(x0+.010+k*.0072,y1-.006,z+.004),'alu','Z',16,P)
        box('hdr',(.026,.006,.007),(x1-.020,y0+.006,z+.0043),'white',.0004,P)
    board(-.115,-.028,cy-.043,cy+.043,cz+.006,E); board(-.010,.113,cy-.043,cy+.043,cz+.010,E,'blue'); board(-.010,.113,cy-.040,cy+.040,cz-.020,E)
    box('gyro',(.040,.040,.024),(-.070,cy,cz-.018),'orange',.002,E); label('gy','ГИРОСКОП',.0085,(-.070,cy-.0203,cz-.018),(pi/2,0,0),'white',E)
    for i in range(7): wire('hw',[(-.118,cy-.03+.008*i,cz+.013),(-.075,cy-.036+.008*i,cz+.026+.002*(i%3)),(-.02,cy-.03+.009*i,cz+.029),(.012,cy-.036+.010*i,cz+.0165)],.0012,('wred','wblk','wyel','wwht','blue','orange','wblk')[i],E)
    # камера и фары спереди
    K=part('cam',(0,-.62,.03),(0,0,0),(.15,.65)); c=(0,-.315,.255)
    box('kbr',(.29,.010,.022),(0,-.280,.255),'hdpe',.002,K); lathe('ch',[(0,.045),(.024,.045),(.027,.042),(.027,0),(.031,0),(.031,-.010),(.0275,-.012),(.0245,-.012),(.0245,-.004),(0,-.004)],c,'aludk','Y',64,K)
    lathe('lens',[(0,-.022),(.007,-.021),(.0125,-.017),(.0145,-.012),(.0145,-.004),(0,-.004)],c,'lensdk','Y',56,K); lathe('lr',[(.0145,-.004),(.0215,-.004),(.0215,-.013),(.0185,-.0145),(.0145,-.012)],c,'black','Y',56,K)
    D=part('dome',(0,-.075,0),(0,0,0),(.6,.95),K); pr=[(.0245*math.cos(t),-.012-.0225*math.sin(t)) for t in [i/16*pi/2 for i in range(17)]]; pr2=[(.0222*math.cos(t),-.012-.0202*math.sin(t)) for t in [i/16*pi/2 for i in range(16,-1,-1)]]
    lathe('dome',[(max(0,a),b) for a,b in pr+pr2]+[pr[0]],c,'dome','Y',72,D); lathe('dr',[(.0245,-.010),(.030,-.010),(.030,-.014),(.0245,-.0145),(.0245,-.010)],c,'steel','Y',64,D)
    for s in(-1,1):
        q=(s*.105,-.318,.255); lathe('lh',[(0,.040),(.018,.040),(.022,.034),(.023,-.002),(.0265,-.004),(.0265,-.012),(.0225,-.012),(.0195,-.006),(.006,.006),(0,.006)],q,'alu','Y',64,K)
        for k in range(5): tube('hf',.0262,.0215,.0022,(q[0],q[1]+.010+k*.0052,q[2]),'aludk','Y',48,K)
        for k in range(7): a=k/6*tau if k else 0; rr=.0095 if k else 0; cyl('led',.0030,.003,(q[0]+rr*math.cos(a),q[1]-.001,q[2]+rr*math.sin(a)),'lamp','Y',16,K)
        lathe('lg',[(0,-.0085),(.0215,-.0085),(.0215,-.0065),(0,-.0065)],q,'dome','Y',48,K); wire('lw',[(q[0],q[1]+.040,q[2]),(q[0],q[1]+.060,q[2]-.01),(q[0]*.7,q[1]+.065,q[2]-.04)],.0030,'black',K)
    # гидролокатор
    S=part('sonar',(0,.10,.33),(0,0,0),(.0,.5)); q=(0,.235,.428); lathe('sb',[(0,0),(.034,0),(.034,.008),(.029,.012),(.029,.052),(.031,.054),(.031,.058),(0,.058)],q,'aludk','Z',72,S)
    for k in range(6): a=k/6*tau; bolt((q[0]+.0275*math.cos(a)*1.09,q[1]+.0275*math.sin(a)*1.09,q[2]+.008),S,'Z',1,.0022)
    S2=part('sonarH',(0,0,.085),(0,0,.6),(.5,.95),S); lathe('sh',[(0,.0605),(.0295,.0605),(.0305,.063),(.0305,.092),(.029,.100),(.024,.108),(.015,.1125),(0,.114)],q,'black','Z',72,S2); box('sw',(.030,.004,.022),(q[0],q[1]-.0292,q[2]+.079),'orange',.0015,S2); label('sl','СОНАР',.012,(q[0],q[1]-.0316,q[2]+.0795),(pi/2,0,0),'white',S2)
    # движители: два маршевых, вертикальный, боковой
    thruster('thrL',(.105,.27,.115),'Y',(.06,.34,.0),(.1,.6)); thruster('thrR',(-.105,.27,.115),'Y',(-.06,.34,.0),(.1,.6)); thruster('thrV',(0,.075,.262),'Z',(0,.18,-.02),(.15,.65)); thruster('thrX',(0,.165,.115),'X',(0,.10,-.30),(.15,.65))
    # низ: полозья, стяжки, грузы, клешня
    B=part('base',(0,0,-.20),(0,0,0),(.0,.5))
    for y,z in((-.27,.075),(.24,.036),(.02,.050)): rod('bar',(-X+.006,y,z),(X-.006,y,z),.0085,'inox',B)
    for s in(-1,1):
        rod('sk',(s*.10,-.27,.066),(s*.10,.24,.027),.0070,'black',B); 
        for y in(-.10,-.055,-.01,.10,.145): lathe('w',[(.0072,-.020),(.019,-.020),(.0205,-.018),(.0205,.018),(.019,.020),(.0072,.020)],(s*.10,y,.066-.0765*(y+.27)),'steel','Y',36,B)
    G=part('grip',(0,-.42,-.10),(0,0,0),(.2,.7)); cyl('ga',.0115,.16,(.06,-.25,.105),'alu','Y',36,G); cyl('ga2',.0155,.055,(.06,-.20,.105),'black','Y',36,G); cyl('gj',.0135,.016,(.06,-.336,.105),'steel','Y',36,G)
    for s in(-1,1):
        o=plate('jaw',rpoly([(0,0,.003),(.012,-.004,.004),(.034,-.030,.01),(.030,-.066,.006),(.020,-.082,.003),(.017,-.066,.006),(.020,-.036,.01),(.004,-.014,.004)],.004,5),[circ(.006,-.007,.0022,12)],.008,'inox',G); o.matrix_local=Matrix(((s,0,0,.06+s*.002),(0,1,0,-.342),(0,0,s,.105),(0,0,0,1)))
    # кабель к судну
    T=part('tether',(0,.22,.30),(0,0,0),(.0,.5)); y0=.300; lathe('tg',[(.0062,-.004),(.014,-.004),(.0145,.0),(.0145,.018),(.011,.024),(.0085,.050),(.0066,.052)],(0,y0,.402),'black','Z',36,T)
    wire('teth',[(0,y0,.41),(0,y0+.004,.47),(.02,y0+.05,.58),(.05,y0+.20,.78),(.02,y0+.48,1.10),(-.10,y0+.9,1.65),(-.05,y0+1.5,2.6),(.2,y0+2.2,4.2)],.0062,'tether',T)
    R=bpy.data.objects.new('OBZOR',None); link(R)
    for e in kit.PARTS:
        if not e.parent: e.parent=R
    return R
