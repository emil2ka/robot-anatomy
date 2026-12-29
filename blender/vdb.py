# Кучевые облака: гроздья шаров по уровням + размыв шумом -> OpenVDB. 1 единица = 100 м
import numpy as np, openvdb as vdb, sys, os, time
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../work/clouds'); os.makedirs(OUT,exist_ok=True)
def noise(shape,rng,beta,lo):
    f=np.fft.rfftn(rng.standard_normal(shape,dtype=np.float32)); k=np.sqrt(sum(a**2 for a in np.meshgrid(*[np.fft.fftfreq(n)*n for n in shape[:2]],np.fft.rfftfreq(shape[2])*shape[2],indexing='ij',sparse=True)))
    k[0,0,0]=1; f*=(k**-beta)*(k>lo); n=np.fft.irfftn(f,s=shape).astype(np.float32); return n/n.std()
def cloud(i,flat):
    rng=np.random.default_rng(100+i); N=(448,448,208); vox=.0357   # 16 x 16 x 8 ед. = 1,6 x 1,6 x 0,8 км
    S=[]; 
    for _ in range(26 if not flat else 46):
        a=rng.uniform(0,2*np.pi); q=rng.uniform(0,1)**.6*(4.6 if not flat else 5.9); r=rng.uniform(.9,1.7)*(1-.07*q)*(1 if not flat else .72)
        S.append((8+q*np.cos(a),8+q*np.sin(a)*.8,1.5+r*.35+rng.uniform(0,1.5 if not flat else .25)*(1-q/6.5),r))
    lvl=S
    for L in range(4):
        nx=[]; n=[4,5,4,3][L]
        for (x,y,z,r) in lvl:
            for _ in range(n):
                v=rng.standard_normal(3); v/=np.linalg.norm(v); v[2]=abs(v[2])*1.1-.18; v/=np.linalg.norm(v); rr=r*rng.uniform(.38,.62)
                nx.append((x+v[0]*r*.86,y+v[1]*r*.86,z+v[2]*r*(.95 if not flat else .6),rr))
        if len(nx)>9000: nx=[nx[k] for k in rng.choice(len(nx),9000,replace=False)]
        S+=nx; lvl=nx
    D=np.full(N,-1,np.float32)
    for x,y,z,r in S:
        c=np.array((x,y,z))/vox; R=r/vox*1.25; lo=np.maximum(0,(c-R).astype(int)); hi=np.minimum(N,(c+R+2).astype(int))
        if (hi<=lo).any(): continue
        g=np.ogrid[tuple(slice(a,b) for a,b in zip(lo,hi))]; d=np.sqrt(sum((q-k)**2 for q,k in zip(g,c)))*vox
        s=tuple(slice(a,b) for a,b in zip(lo,hi)); np.maximum(D[s],(r-d),out=D[s])       # знаковое расстояние, ед.
    n1=noise(N,rng,2.1,3); n2=noise(N,rng,1.65,18)
    D+=n1*.080+n2*.052+noise(N,rng,1.35,46)*.020
    z=np.arange(N[2])*vox; base=np.clip((z-1.25)/.55,0,1)
    e=np.clip(D/.125,0,1); e=e*e*(3-2*e); e*=base; e*=.55+.45*np.clip(D/.9,0,1)
    e[e<.012]=0
    for ax in range(3):   # края коробки в ноль
        w=np.clip(np.minimum(np.arange(N[ax]),N[ax]-1-np.arange(N[ax]))/10,0,1); e*=w.reshape([-1 if k==ax else 1 for k in range(3)])
    g=vdb.FloatGrid(); g.copyFromArray(e.astype(np.float32),tolerance=.002); g.name='density'; g.gridClass=vdb.GridClass.FOG_VOLUME
    g.transform=vdb.createLinearTransform([[vox,0,0,0],[0,vox,0,0],[0,0,vox,0],[-8,-8,-1.5,1]]); g.prune(); vdb.write(f'{OUT}/c{i}.vdb',grids=[g]); return (e>0).mean()
for i in range(7): t=time.time(); f=cloud(i,i>=4); print('CLOUD',i,round(float(f),3),round(time.time()-t,1),os.path.getsize(f'{OUT}/c{i}.vdb')//1024,'KB')
