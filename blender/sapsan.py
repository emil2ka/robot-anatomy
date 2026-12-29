# Sapsan 3000 по рис. 7.8 учебника (стр. 127): красный центроплан, тёмно-синие консоли, толкающий винт. Размах 3 м.
# Форма своя: таблица сечений + стандартный профиль NACA с отогнутым хвостиком. Внутренности — реконструкция.
from kit import *
import kit, bmesh
from sapsan_inner import innards
JOIN=.30; E0,E1=.52,1.36; UH=.775; TIP=1.5
#        a    нос    хвост  толщ  высота
ST=[(0,.500,-.415,.172,.010),(.08,.492,-.420,.166,.010),(.17,.445,-.424,.146,.007),(.24,.385,-.418,.128,.004),(.30,.328,-.405,.118,.003),
    (.40,.252,-.392,.110,.005),(.55,.160,-.402,.105,.010),(.90,-.040,-.432,.100,.021),(1.25,-.240,-.470,.095,.034),(1.42,-.337,-.489,.092,.040),(1.5,-.383,-.498,.090,.043)]
_x=np.array([s[0] for s in ST])
def _herm(col):
    y=np.array([s[col] for s in ST]); h=np.diff(_x); d=np.diff(y)/h; m=np.zeros(len(y)); m[-1]=d[-1]
    for i in range(1,len(y)-1): m[i]=0 if d[i-1]*d[i]<=0 else (h[i-1]+h[i])/(h[i-1]/d[i-1]+h[i]/d[i])
    def f(a):
        i=min(max(int(np.searchsorted(_x,a,side='right'))-1,0),len(h)-1); t=(a-_x[i])/h[i]
        return float(y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1))
    return f
_le,_te,_th,_z=[_herm(i) for i in(1,2,3,4)]
def tipk(a): return math.sqrt(max(.0,1-((a-1.41)/(TIP-1.41))**2)) if a>1.41 else 1
def LE(a): c=_le(a)-_te(a); return _le(a)-c*.42*(1-tipk(a))
def TE(a): c=_le(a)-_te(a); return _te(a)+c*.20*(1-tipk(a))
def prof(u,t):
    u=min(max(u,0),1); yt=5*t*(.2969*math.sqrt(u)-.1260*u-.3516*u*u+.2843*u**3-.1036*u**4)+.0009*u
    yc=.021*math.sin(pi*min(1,u/.86))*(1-u)**.35-.010*max(0,(u-.72)/.28)**1.5*(1-max(0,(u-.72)/.28))*2
    return yc+yt,yc-yt
def surf(a,u,up,off=0):
    c=LE(a)-TE(a); hi,lo=prof(u,_th(min(a,1.5))*(.25+.75*tipk(a))); return -(LE(a)-u*c),_z(min(a,1.5))+(hi if up else lo)*c-(off if up else -off)
def u_of(a,y): return (LE(a)+y)/(LE(a)-TE(a))
def lin(a,b,n): return [a+(b-a)*i/(n-1) for i in range(n)]
US=[UH*(i/42)**1.75 for i in range(43)]+[UH+(1-UH)*i/9 for i in range(1,10)]
def skin(name,sts,up,sgn,m,P,skip=None,th=.0017,us=US,off=0,solid=True):
    n=len(us); v=[(sgn*a,)+surf(abs(a),u,up,off) for a in sts for u in us]; f=[]
    for i in range(len(sts)-1):
        for j in range(n-1):
            if skip and skip((abs(sts[i])+abs(sts[i+1]))/2,(us[j]+us[j+1])/2): continue
            q=(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1); f.append(q[::-1] if up==(sgn>0) else q)
    o=mesh(name,v,f,m,42,None,P)
    # наружу: вверх у верхней обшивки, вниз у нижней
    nz=sum(p.normal.z*p.area for p in o.data.polygons)
    if (nz>0)!=up: o.data.flip_normals()
    if solid:
        s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=-1; s.material_offset=1; s.material_offset_rim=1
    return o
def apply(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; return o
def decal(txt,size,a,u,sgn,m,P,up=True,rot=0,font='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf',off=-.00035):
    cu=bpy.data.curves.new('t','FONT'); cu.body=txt; cu.size=size; cu.align_x='CENTER'; cu.align_y='CENTER'
    if os.path.exists(font): cu.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces)
    for _ in range(3):
        L=[e for e in bm.edges if e.calc_length()>size*.12]
        if L: bmesh.ops.subdivide_edges(bm,edges=L,cuts=1); bmesh.ops.triangulate(bm,faces=bm.faces)
    y0,_=surf(a,u,up); c,s=math.cos(rot),math.sin(rot)
    for q in bm.verts:
        x=sgn*a+q.co.x*c-q.co.y*s; y=y0+q.co.x*s+q.co.y*c; aa=abs(x); q.co=(x,y,surf(aa,u_of(aa,y),up,off)[1])
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(MAT[m])
    return link(bpy.data.objects.new('decal',me),P)
def lines(pts,w,m,P,up=True,sgn=1,off=-.0003):   # тонкая полоса по обшивке через точки (a,u)
    v=[];f=[]; R=[]
    for (a0,u0),(a1,u1) in zip(pts,pts[1:]):
        for i in range(24): R.append((a0+(a1-a0)*i/24,u0+(u1-u0)*i/24))
    R.append(pts[-1])
    Q=[Vector((sgn*a,surf(a,u,up)[0])) for a,u in R]
    for i,q in enumerate(Q):
        d=(Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]).normalized(); n=Vector((-d.y,d.x))*w/2
        for k in(-1,1): p=q+n*k; a=abs(p.x); v.append((p.x,p.y,surf(a,u_of(a,p.y),up,off)[1]))
    for i in range(len(Q)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
    return mesh('line',v,f,m,60,None,P)
def rib(a,e,P,m='wood',t=.0032,holes=True):
    c=LE(a)-TE(a); us=[.022+(e-.022)*(i/30)**1.7 for i in range(31)]
    hi=[surf(a,u,True,.0026) for u in us]; lo=[surf(a,u,False,.0026) for u in us]; hi=[(y,max(z,l[1]+.0005)) for (y,z),l in zip(hi,lo)]
    H=[]
    for uc,k in((.12,.29),(.27,0),(.415,.32),(.545,.30),(.66,0)):
        if uc>e-.05: continue
        yh,zh=surf(a,uc,True); zl=surf(a,uc,False)[1]; r=.0093 if uc==.27 else .0054 if uc==.66 else (zh-zl)*k
        if r>.0032: H.append(circ(yh,(zh+zl)/2,r))
    return plate('rib',hi+lo[::-1][:-1],H if holes else [],t,m,P)

def wing(s):
    T='L' if s>0 else 'R'; X=s
    W=part('wing'+T,(X*.40,.03,0),(0,0,0),(.0,.45))
    U=part('skinU'+T,(X*.02,0,.215),(0,-X*.05,0),(.30,.75),W); D=part('skinD'+T,(X*.02,0,-.20),(0,X*.04,0),(.30,.75),W)
    sts=lin(JOIN+.0012,E0,10)+lin(E0,E1,34)[1:]+lin(E1,1.41,4)[1:]+[1.41+(TIP-1.41)*math.sin(i/16*pi/2) for i in range(1,17)]
    cut=lambda a,u: E0<a<E1 and u>UH
    for P,up in((U,True),(D,False)):
        skin('skin',sts,up,X,['navy','weave'],P,cut)
        skin('edge',lin(JOIN+.004,1.40,40),up,X,'edge',P,None,us=[.034*(i/9)**1.75 for i in range(10)],off=-.0004,solid=False)
        lines([(.93,.036),(.93,UH-.004)],.0016,'seam',P,up,X); lines([(E0,UH-.022),(E1,UH-.022)],.012,'navydk',P,up,X)
        for k in(.945,.915): lines([(k,.05),(k,UH-.03)],.0007,'seam',P,up,X)
    if s>0: decal('SAPSAN 3000',.115,.735,.40,1,'white',U,rot=.40)
    else: decal('SAPSAN 3000',.115,.735,.40,-1,'white',U,rot=-.40)
    decal('НЕ НАЖИМАТЬ',.018,1.16,.70,X,'white',U,rot=X*.12)
    for a in lin(.325,1.33,12):
        for uu in(.27,.66): y,z=surf(a,uu,True); screw((X*a,y,z-.0075),U,0,.0030)
    R=part('ribs'+T,(X*.02,0,0),(0,0,0),(.3,.7),W)
    for a in [.312,.40,.49,.545,.63,.72,.81,.90,.955,1.04,1.13,1.22,1.31]:
        p=rib(a,UH-.012 if E0<a<E1 else .975,R); p.matrix_local=Matrix(((0,0,1,X*a),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
    def ax(u,a): yh,zh=surf(a,u,True); return Vector((X*a,yh,(zh+surf(a,u,False)[1])/2))
    sp=part('spar'+T,(0,0,0),(0,0,0),(.4,.8),R)
    def pole(u,a0,a1,r,ri):   # лонжерон ломаной нет: прямая по концам
        rod('spar',ax(u,a0),ax(u,a1),r,'carbon',sp,ri,28)
    pole(.27,.30,.93,.0090,.0072); pole(.27,.93,1.42,.0072,.0056); pole(.66,.30,1.36,.0050,.0036)
    for a in(.302,.918): d=(ax(.27,a+.03)-ax(.27,a)); rod('sleeve',ax(.27,a),ax(.27,a)+d,.0106,'alu',sp,.0090)
    v=[];f=[]    # задняя стенка вдоль петли
    for a in lin(E0,E1,20): yh,zh=surf(a,UH-.012,True,.0026); zl=surf(a,UH-.012,False,.0026)[1]; v+=[(X*a,yh,zl),(X*a,yh,zh)]
    for i in range(19): f.append((2*i,2*i+1,2*i+3,2*i+2))
    o=mesh('web',v,f,'wood',30,None,R); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.0022
    for i,m in enumerate(('wred','wblk','wyel')):
        pts=[]
        for a in lin(.24,1.12,16): p=ax(.36,a); pts.append((p.x,p.y+.0045*i+.004*math.sin(a*31+i),p.z-.005+.003*math.sin(a*23+2*i)))
        wire('w',pts,.0013,m,sp)
    for q,a in enumerate((.76,1.14)):
        S=part(f'servo{T}{q}',(0,.02,-.105),(0,0,0),(.45,.85),W); y,zh=surf(a,UH-.13,True); z=(zh+surf(a,UH-.13,False)[1])/2-.002; x=X*a
        box('servo',(.0205,.040,.024),(x,y,z),'black',.0016,S); box('ear',(.011,.054,.0024),(x,y,z+.006),'black',.0006,S); box('lab',(.0209,.027,.012),(x,y,z-.003),'blue',.0003,S)
        lathe('gear',[(0,0),(.0056,0),(.0056,.0046),(.0036,.0052),(.0036,.0075),(0,.0075)],(x,y+.010,z+.012),'gold','Z',24,S)
        p=plate('horn',[(-.0045,-.005),(.0045,-.005),(.0026,.026),(-.0026,.026)],[circ(0,.021,.0009,10),circ(0,.015,.0009,10)],.0018,'white',S); p.location=(x,y+.010,z+.0205)
        ye,ze=surf(a,UH+.045,True); rod('push',(x,y+.031,z+.0215),(x,ye,ze+.012),.0011,'steel',S); cyl('clev',.0026,.012,(x,ye-.003,ze+.0118),'black','Y',12,S)
        for i,m in enumerate(('wred','wblk','wyel')): wire('sw',[(x+i*.0022,y-.02,z),(x+i*.0022+.003,y-.045,z+.004),(x+i*.0022-.01*X,y-.07,z+.002)],.0010,m,S)
        for sx in(-1,1):
            for sy in(-1,1): screw((x+sx*.0035,y+sy*.0245,z+.0055),S,0,.0016)
    # элевон — кусок той же обшивки
    E=part('elevon'+T,(X*.03,.20,-.02),(-.20,0,0),(.25,.7),W); v=[];f=[]; sts=lin(E0+.0025,E1-.0025,30); us=[UH+.004+(1-UH-.004)*(i/10) for i in range(11)]; m=2*len(us)+3
    for a in sts:
        up=[surf(a,u,True) for u in us]; lo=[surf(a,u,False) for u in us]; y0,zt=up[0]; zb=lo[0][1]; r=(zt-zb)/2
        nose=[(y0-r*.75*math.sin(k),(zt+zb)/2-r*math.cos(k)) for k in(pi*.25,pi*.5,pi*.75)]
        for y,z in up+lo[::-1]+nose: v.append((X*a,y,z))
    for i in range(len(sts)-1):
        for j in range(m): f.append((i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m))
    f+= [tuple(range(m)),tuple(range((len(sts)-1)*m,len(sts)*m))]
    o=mesh('elevon',v,f,'navy',40,None,E); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for a in(.76,1.14):
        ye,ze=surf(a,UH+.045,True); p=plate('ctl',[(-.012,-.002),(.016,-.002),(.003,.0155),(-.004,.0155)],[circ(-.0005,.012,.001,10)],.0016,'alu',E); p.matrix_local=Matrix(((0,0,1,X*a+.004),(1,0,0,ye),(0,1,0,ze),(0,0,0,1)))
    for a in lin(E0+.05,E1-.05,6):
        y,z=surf(a,UH,True); box('hinge',(.022,.016,.0012),(X*a,y+.004,z-.0004),'black',.0004,E)
    lathe('led',[(0,0),(.0045,0),(.0042,.005),(.0025,.0075),(0,.008)],(X*1.488,surf(1.46,.35,True)[0],_z(1.47)+.002),'ledr' if X>0 else 'ledg','X',20,U).rotation_euler=(0,X*pi/2,0)
    return W

def center():
    sts=lin(-JOIN+.0012,JOIN-.0012,49)
    U=part('shellU',(0,0,.30),(0,0,0),(.25,.7)); D=part('shellD',(0,0,-.28),(0,0,0),(.25,.7))
    def shell(up,P,col):
        us=[(i/58)**1.6 for i in range(59)]; o=skin('shell',sts,up,1,[col,'weave'],P,None,.0026,us); return apply(o)
    def boolean(o,k,op):
        m=o.modifiers.new('c','BOOLEAN'); m.operation=op; m.object=k; m.solver='EXACT'; bpy.context.view_layer.update(); apply(o); o.data.set_sharp_from_angle(angle=math.radians(38))
    def cutter(cx,cy,w,l,r,h=.4):
        o=box('k',(w,l,h),(cx,cy,.1),'red',0); m=o.modifiers.new('b','BEVEL'); m.width=r; m.segments=6; m.limit_method='NONE'; m.affect='EDGES'
        bm=bmesh.new(); bm.from_mesh(o.data); lay=bm.edges.layers.float.new('bevel_weight_edge')
        for e in bm.edges: e[lay]=1 if abs(e.verts[0].co.z-e.verts[1].co.z)>.1 else 0
        bm.to_mesh(o.data); bm.free(); m.limit_method='WEIGHT'; bpy.context.view_layer.update(); return apply(o)
    H=[('bhatch',0,-.275,.128,.150,.018,(0,-.10,.80),(.14,0,0),(.02,.55),'БАТАРЕЯ'),('cover',0,-.035,.215,.275,.026,(0,0,.96),(0,0,0),(.0,.55),'АВТОПИЛОТ'),('phatch',0,.215,.150,.165,.020,(0,.13,.80),(-.14,0,0),(.04,.6),'ПАРАШЮТ')]
    u=shell(True,U,'red'); d=shell(False,D,'red')
    for n,cx,cy,w,l,r,ex,rot,t,txt in H:
        P=part(n,ex,rot,t); h=shell(True,P,'red'); k=cutter(cx,cy,w-.0016,l-.0016,r); boolean(h,k,'INTERSECT'); bpy.data.objects.remove(k)
        k=cutter(cx,cy,w,l,r); boolean(u,k,'DIFFERENCE'); bpy.data.objects.remove(k)
        decal(txt,.020,.0001,u_of(0,cy),1,'white',P)
        S=part(n+'S',(0,0,.095),(0,0,0),(.5,.95),P)
        for sx in(-1,1):
            for sy in((-1,0,1) if l>.2 else(-1,1)):
                x,y=cx+sx*(w/2-.013),cy+sy*(l/2-.014); a=abs(x); screw((x,y,surf(a,u_of(a,y),True)[1]-.0072),S,0,.0034)
                tube('rim',.0058,.0032,.0008,(x,y,surf(a,u_of(a,y),True)[1]+.0001),'alu','Z',24,P)
        box('latch',(.026,.012,.0016),(cx,cy-l/2+.016,surf(0,u_of(0,cy-l/2+.016),True)[1]+.0004),'black',.0006,P)
        # полка-рамка под люком
        q=lambda w,l:[(cx+sx*w/2,cy+sy*l/2) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
        v=[];f=[];N=44
        for s_ in(1.0,.86):
            for i in range(N):
                a=i/N*tau; c_,s__=math.cos(a),math.sin(a); e=.28; x=cx+math.copysign(abs(c_)**e,c_)*(w/2+.006)*s_; y=cy+math.copysign(abs(s__)**e,s__)*(l/2+.006)*s_; v.append((x,y,surf(abs(x),u_of(abs(x),y),True,.0035)[1]))
        for i in range(N): f.append((i,(i+1)%N,N+(i+1)%N,N+i))
        o=mesh('lip',v,f,'black',50,None,U); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.0016; m.offset=0
    yc=-.20; k=cyl('k',.047,.3,(0,yc,-.1),'red','Z',64); k=apply(k); boolean(d,k,'DIFFERENCE'); bpy.data.objects.remove(k)
    zb=surf(0,.55,False)[1]
    box('skid',(.046,.30,.010),(0,.07,zb+.002),'rubber',.0035,D); box('hook',(.010,.045,.024),(0,-.02,zb-.012),'steel',.003,D)
    # силовая рама
    F=part('frame',(0,0,0),(0,0,0),(.0,.3))
    for y,w in((-.365,.13),(-.19,.235),(.105,.262),(.15,.262),(.295,.262)):
        pts=[(x,surf(abs(x),u_of(abs(x),y),True,.0045)[1]) for x in lin(-w,w,31)]+[(x,surf(abs(x),u_of(abs(x),y),False,.0045)[1]) for x in lin(w,-w,31)]
        zc=(pts[15][1]+pts[46][1])/2; hh=pts[15][1]-pts[46][1]
        p=plate('bulk',pts,[circ(0,zc,hh*.27,40)]+[circ(s*w*.36,zc,hh*.19) for s in(-1,1)]+[circ(s*w*.64,zc-.002,hh*.12) for s in(-1,1)],.0040,'wood',F)
        p.matrix_local=Matrix(((1,0,0,0),(0,0,-1,y),(0,1,0,0),(0,0,0,1)))
    hs=[circ(sx*.062,y,.012) for sx in(-1,1) for y in(-.30,-.25,-.14,-.09,.19,.24)]+[circ(0,y,.019) for y in(-.27,-.115,.215)]
    p=plate('tray',[(-.075,-.40),(.075,-.40),(.105,-.34),(.105,.31),(.085,.335),(-.085,.335),(-.105,.31),(-.105,-.34)],hs,.0028,'carbon',F); p.location=(0,0,-.022)
    def ax(u,a,s): yh,zh=surf(a,u,True); return Vector((s*a,yh,(zh+surf(a,u,False)[1])/2))
    for uu,r,ri in((.27,.0070,.0056),(.66,.0034,.002)):
        for s in(-1,1): d_=(ax(uu,.40,s)-ax(uu,.30,s)); rod('joint',ax(uu,.30,s)-d_*.55,ax(uu,.30,s)+d_*.75,r,'alu',F,ri)
    for sx in(-1,1):
        rod('long',(sx*.10,-.37,-.010),(sx*.10,.29,-.004),.0042,'alu',F,.003)
        for y in(-.19,.105,.15,.295): box('brk',(.018,.012,.018),(sx*.10,y+.008,-.008),'alu',.0012,F); screw((sx*.10,y+.008,.0005),F,0,.0022)
    # антенны, ПВД
    A=part('antenna',(0,.10,-.42),(0,0,0),(.2,.65)); z=surf(0,.62,False)[1]
    p=plate('blade',[(-.024,0),(.022,0),(.014,-.072),(-.002,-.076)],[],.0036,'carbon',A); p.matrix_local=Matrix(((0,0,1,0),(1,0,0,.155),(0,1,0,z+.001),(0,0,0,1)))
    lathe('abase',[(0,-.004),(.017,-.004),(.018,-.002),(.018,.001),(0,.001)],(0,.155,z),'alu','Z',36,A)
    N=part('nose',(0,-.30,0),(0,0,0),(.1,.55)); yn=-.487
    rod('pitot',(.055,yn+.03,.012),(.055,yn-.075,.012),.0030,'steel',N,.0014); lathe('pc',[(.0032,0),(.0075,.012),(.009,.034)],(.055,yn-.018,.012),'black','Y',28,N)
    lathe('gnss',[(0,.0),(.0235,0),(.0245,.002),(.0225,.008),(.012,.0115),(0,.012)],(0,-.405,surf(0,u_of(0,-.405),True)[1]-.001),'white','Z',48,U)
    innards()
def build():
    palette(); mat('edge',(.012,.013,.016),.55,0,.1,.15,500); mat('seam',(.004,.006,.012),.6); mat('weave',(.02,.02,.022),.42,0,.25,0,0,'carbon')
    kit.PARTS.clear(); wing(1); wing(-1); center(); R=bpy.data.objects.new('SAPSAN',None); link(R)
    for e in kit.PARTS:
        if not e.parent: e.parent=R
    return R
