# Кадры студии (все машины подряд, план в work/studio/plan.json) -> серии <машина>_white на белом: сначала оборот, потом по кадру на группу
import json,os,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); P=json.load(open(H+'/work/studio/plan.json')); F={(n,k,i):f'{H}/work/out/studio/frames/{q:04d}.png' for q,(n,k,i) in enumerate(P,1) if os.path.exists(f'{H}/work/out/studio/frames/{q:04d}.png')}
def one(a):
    s,d=a; x=np.asarray(Image.open(s).convert('RGBA')).astype(np.float32); al=np.clip((x[...,3:]/255-.03)/.97,0,1); Image.fromarray((x[...,:3]*al+255*(1-al)).round().astype(np.uint8)).save(d,compress_level=1)
J=[]
for n in('sapsan','razved','uran','obzor','pult'):
    o=[F.get((n,'o',k)) for k in range(72)]; o=o if all(o) else [F[(n,'o',k)] for k in range(0,72,2)]; z=[F[(n,'z',g)] for g in range(sum(1 for q in P if q[0]==n and q[1]=='z'))]; D=f'{H}/work/out/{n}_white/frames'; os.makedirs(D,exist_ok=True); print(n,'оборот',len(o),'групп',len(z))
    J+=[(s,f'{D}/{i:04d}.png') for i,s in enumerate(o+z,1)]
with ThreadPoolExecutor(6) as e: list(e.map(one,J))
