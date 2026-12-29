# Стыки серий: насколько отличаются кадры, которые обязаны совпасть (0..255, меньше 6 — глазу не видно)
import subprocess,os,sys
H=os.path.dirname(os.path.abspath(__file__))
def px(f):
    r=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf','scale=240:135,format=rgb24','-f','rawvideo','-'],capture_output=True).stdout; return r
def diff(a,b):
    if not(os.path.exists(a) and os.path.exists(b)): return None
    A,B=px(a),px(b); return sum(abs(x-y) for x,y in zip(A,B))/len(A)
for m,g in(('sapsan',4),('razved',4),('uran',5),('obzor',5),('pult',3)):
    p=lambda s,i: f'{H}/work/out/{m}_{s}/frames/{i:04d}.jpg'
    out=[('разлёт→вращение',diff(p('fly',132),p('orbit',1))),('круг 72→1',diff(p('orbit',72),p('orbit',1)))]+[(f'подлёт {k+1}',diff(p('orbit',1),p('zoom',1+30*k))) for k in range(g)]
    print(m,', '.join(f'{n} {"нет" if d is None else round(d,1)}' for n,d in out))
