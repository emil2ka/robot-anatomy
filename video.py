# Серии кадров -> H.264 короткими группами, каждая начинается с опорного кадра: можно идти вперёд, назад и прыгать.
# Два набора: usb (для флешки, качество с запасом, части .js, потому что страница с диска не может читать соседние файлы) и net (для сайта, .bin, качество прежних webp).
# Подлёты режутся по группам z0, z1...: по сети качается только нужная. python3 video.py [машина/серия ...], указатели -> work/video/usb|net/*.json
import subprocess,sys,os,json,base64,re
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); V=H+'/work/video'; PART=3<<20
CS='scale=1920:1080:in_range=pc:in_color_matrix=bt601:out_color_matrix=bt709:out_range=tv,format=yuv420p'
SET=dict(usb=dict(g=8,crf=23,row=17),net=dict(g=10,crf=25,row=20)); GR=dict(sapsan=4,razved=4,uran=5,obzor=5,pult=3)
def enc(a):
    k,kind=a; m,s=k.split('/'); q=SET[kind]; G=q['g']; crf=q['crf']; z=int(s[1:]) if re.fullmatch(r'z\d',s) else None; ser='zoom' if z is not None else s; cs=CS; ext='jpg'
    if s=='white': cs=CS.replace('in_range=pc:in_color_matrix=bt601:','in_range=pc:'); ext='png'
    if m=='dio': cs='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'; ext='png'; crf=q['row']
    r=subprocess.run(['nice','ffmpeg','-loglevel','error','-framerate','24','-start_number',str(1+30*(z or 0)),'-i',f'{H}/work/out/{m}_{ser}/frames/%04d.{ext}']+(['-frames:v','30'] if z is not None else [])+['-vf',cs,'-c:v','libx264','-preset','slow','-profile:v','high','-level','5.1' if m=='dio' else '4.0','-crf',str(crf),'-g',str(G),'-keyint_min',str(G),'-sc_threshold','0','-bf','0','-x264-params','aud=1:repeat-headers=1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-f','h264','-'],capture_output=True); assert not r.stderr,r.stderr[:400]
    b=r.stdout; at=[x.start() for x in re.finditer(rb'\x00\x00\x00\x01\x09',b)]+[len(b)]; L=[at[i+1]-at[i] for i in range(len(at)-1)]; D=f'{H}/site/{m}'; part=[]; x0=o=0
    if kind=='net': open(f'{D}/{s}.bin','wb').write(b)
    else:
        for i in range(0,len(L),G):
            o+=sum(L[i:i+G])
            if o-x0>PART or i+G>=len(L): part.append((x0,o)); x0=o
        for p,(x,y) in enumerate(part): open(f'{D}/{s}.{p}.js','w').write(f'__v("{k}",{x},"{base64.b64encode(b[x:y]).decode()}")')
        p=len(part)
        while os.path.exists(f'{D}/{s}.{p}.js'): os.remove(f'{D}/{s}.{p}.js'); p+=1
    d=dict(g=G,l=L,c='avc1.'+b[b.index(b'\x00\x00\x00\x01\x67')+5:][:3].hex())
    if part: d['p']=len(part)
    if m=='dio': d.update(w=3200,h=1280)
    if z is not None: d.update(b=m+'zoom',o=30*z)
    os.makedirs(f'{V}/{kind}',exist_ok=True); json.dump(d,open(f'{V}/{kind}/{m}_{s}.json','w')); return kind,k,len(L),len(b)
if __name__=='__main__':
    K=sys.argv[1:] or ['dio/row']+[f'{m}/{s}' for m,n in GR.items() for s in ['fly','orbit','white']+[f'z{i}' for i in range(n)]]; T=dict(usb=0,net=0)
    with ThreadPoolExecutor(4) as e:
        for kind,k,n,z in e.map(enc,[(k,q) for k in K for q in SET]): T[kind]+=z; print(kind,k,n,'кадров',round(z/2**20,1),'МБ',flush=True)
    print({k:round(v/2**20) for k,v in T.items()},'МБ')
