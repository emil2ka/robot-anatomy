# Кадры ряда: убрать слабый серый хвост тени, растворить края и перевести в webp. python3 row.py папка_png папка_webp
import sys,os,subprocess,numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
A,B=sys.argv[1:3]; os.makedirs(B,exist_ok=True); H,W=640,3200
y=np.arange(H)[:,None]; x=np.arange(W)[None,:]%640; q=np.hypot((x-319.5)/312,(y-478)/160); f=np.clip((1-q)/.55,0,1); f=np.maximum(.9*f*f*(3-2*f),np.clip((395-y)/45,0,1)) # выше пола тени нет, там только тонкие детали; тень тает к краям овалом
def one(n):
    a=np.asarray(Image.open(f'{A}/{n}').convert('RGBA')).astype(np.float32); al=a[...,3]/255; al2=np.clip((al-.045)/.955,0,1); solid=np.clip((al-.80)/.15,0,1); a[...,3]=255*al2*(solid+(1-solid)*f)
    p=a[...,:3]*(a[...,3:]/255); g=np.repeat(a[...,3:],3,2); Image.fromarray(np.vstack([p,g]).round().astype(np.uint8)).save(f'{D}/{n}',compress_level=1) # для видео: сверху цвет, снизу прозрачность
    im=Image.fromarray(a.round().astype(np.uint8),'RGBA'); im.save(f'{B}/{n[:-4]}.webp',quality=int(os.environ.get('Q',80)),alpha_quality=80,method=4); return os.path.getsize(f'{B}/{n[:-4]}.webp')
D=os.path.dirname(os.path.abspath(__file__))+'/work/out/dio_row/frames'; os.makedirs(D,exist_ok=True)
N=sorted(n for n in os.listdir(A) if n.endswith('.png'))
with ThreadPoolExecutor(6) as e: s=list(e.map(one,N))
print(len(N),'кадров, средний',sum(s)//len(s)//1024,'КБ, всего',sum(s)//2**20,'МБ')
