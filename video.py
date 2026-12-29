# Серии кадров -> H.264 короткими группами (по 8 кадров, каждая начинается с опорного), чтобы крутить вперёд, назад и прыгать.
# python3 video.py [машина ...]   site/<машина>/<серия>.bin (для сайта) и .js частями (для флешки), указатель -> work/video/index.json
import subprocess,sys,os,json,base64,re
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__)); G=8; V=H+'/work/video'; os.makedirs(V,exist_ok=True); PART=3<<20
CS='scale=1920:1080:in_range=pc:in_color_matrix=bt601:out_color_matrix=bt709:out_range=tv,format=yuv420p'
def enc(k,crf=23):
    m,s=k.split('/'); src=f'{H}/work/out/{m}_{s}/frames/%04d.jpg'
    cs=CS if s!='white' else CS.replace('in_range=pc:in_color_matrix=bt601:','in_range=pc:'); src=src if s!='white' else src.replace('.jpg','.png')
    if m=='dio': cs='scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'; src=src.replace('.jpg','.png'); crf=17
    r=subprocess.run(['nice','ffmpeg','-loglevel','error','-framerate','24','-start_number','1','-i',src,'-vf',cs,'-c:v','libx264','-preset','slow','-profile:v','high','-level','5.1' if m=='dio' else '4.0','-crf',str(crf),'-g',str(G),'-keyint_min',str(G),'-sc_threshold','0','-bf','0','-x264-params','aud=1:repeat-headers=1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-f','h264','-'],capture_output=True); assert not r.stderr,r.stderr[:400]
    b=r.stdout; at=[x.start() for x in re.finditer(rb'\x00\x00\x00\x01\x09',b)]+[len(b)]; L=[at[i+1]-at[i] for i in range(len(at)-1)]
    D=f'{H}/site/{m}'; open(f'{D}/{s}.bin','wb').write(b); part=[]; a=o=0
    for i in range(0,len(L),G):   # части для флешки режем по границам групп
        z=sum(L[i:i+G]); o+=z
        if o-a>PART or i+G>=len(L): part.append((a,o)); a=o
    for p,(x,y) in enumerate(part): open(f'{D}/{s}.{p}.js','w').write(f'__v("{k}",{x},"{base64.b64encode(b[x:y]).decode()}")')
    sps=b[b.index(b'\x00\x00\x00\x01\x67')+5:][:3].hex(); json.dump(dict(**(dict(w=3200,h=1280) if m=='dio' else {}),g=G,l=L,p=len(part),c='avc1.'+sps),open(f'{V}/{m}_{s}.json','w')); return f'{k}: {len(L)} кадров, {len(b)/2**20:.1f} МБ, avc1.{sps}'
if __name__=='__main__':
    K=[a for a in sys.argv[1:]] or [f'{m}/{s}' for m in('sapsan','razved','uran','obzor','pult') for s in('fly','orbit','zoom','white')]+['dio/row']
    with ThreadPoolExecutor(3) as e:
        for t in e.map(enc,K): print(t,flush=True)
