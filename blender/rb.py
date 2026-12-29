# RenderBoy через дополнение, которое уже стоит в Blender. Токен хранит само дополнение и не печатает.
# Blender -b -P rb.py -- login | credit | submit ФАЙЛ.blend кадры gpus лимит$ | wait ЗАДАНИЕ | fetch ЗАДАНИЕ ПАПКА | cancel ЗАДАНИЕ
import bpy,sys,time,json,os,shutil,tempfile,uuid
import blender_mcp as M
A=sys.argv[sys.argv.index('--')+1:]; cmd=A[0]
KEY=os.path.expanduser('~/.config/renderboy-blender/token')
if os.path.exists(KEY): os.environ['BLENDERMCP_RENDERBOY_TOKEN']=open(KEY).read().strip()
def keep(t):
    os.makedirs(os.path.dirname(KEY),mode=0o700,exist_ok=True); fd=os.open(KEY,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600); os.write(fd,t.encode()); os.close(fd)
def say(*a): print('RB',*a,flush=True)
def stop(e): say('ERROR',json.dumps(e,ensure_ascii=False)); sys.exit(0)
if cmd=='selftest': keep('x'*20); say(os.path.getsize(KEY),oct(os.stat(KEY).st_mode)); os.remove(KEY); sys.exit(0)
if cmd=='login':
    c=M.RenderBoyClient(M.renderboy_api_url()); d,e=c.device_authorization('Blender on Mac')
    if e: stop(e)
    say('LINK',M.renderboy_site_link(d.get('verification_uri_complete') or d.get('verification_uri')),'CODE',d['user_code'],'EXPIRES',d.get('expires_in'))
    t=time.time(); iv=max(3,d.get('interval') or 5)
    while time.time()-t<(d.get('expires_in') or 900):
        time.sleep(iv); s,a=c.device_token(d['token_endpoint'],d['device_code'])
        if s=='approved':
            keep(a['access_token']); say('APPROVED',os.path.getsize(KEY)>10); break
        if s=='slow_down': iv+=5
        if s in('denied','expired','failed'): say('END',s,a); break
    sys.exit(0)
c=M.renderboy_client()
if not c.token: stop('NOT_CONNECTED')
if cmd=='credit':
    d,e=c.request('GET','/v1/me')
    if e: stop(e)
    d.pop('email',None); say(json.dumps(d,ensure_ascii=False))
elif cmd=='submit':
    src,fr,g,lim=A[1],A[2],int(A[3]),float(A[4]); name=os.path.basename(src); w=tempfile.mkdtemp(prefix='rb_'); out=os.path.join(w,name)
    rep,e=M.renderboy_prepare_blend(bpy.app.binary_path,os.path.abspath(src),out)
    if e: stop(e)
    say('PACKED',rep); sha,size=M.renderboy_file_digest(out); say('SIZE',round(size/1e6,1),'MB')
    e=M.renderboy_upload(c,out,sha,size,name)
    if e: stop(e)
    body=dict(idempotency_key=uuid.uuid4().hex,blend_sha256=sha,frames=fr,gpus=g,max_spend_usd=lim)
    for k,v in zip(('machine','memory_gib'),A[5:]): body[k]=int(v) if v.isdigit() else v
    j,e=c.request('POST','/v1/jobs',body)
    shutil.rmtree(w,ignore_errors=True)
    if e: stop(e)
    say('JOB',j['job_id'],j.get('state'),j.get('detail'))
elif cmd=='wait':
    t=time.time(); last=None
    while time.time()-t<float(A[2]) if len(A)>2 else True:
        j,e=c.request('GET','/v1/jobs/'+A[1])
        if e: say('ERROR',e); time.sleep(10); continue
        k=(j.get('state'),j.get('frames_done') or j.get('done'),j.get('cost_usd'))
        if k!=last: say(round(time.time()-t),json.dumps({a:b for a,b in j.items() if not isinstance(b,(dict,list)) and 'url' not in a},ensure_ascii=False)[:600]); last=k
        if j.get('state') in M.RENDERBOY_FINAL_STATES: say('FINAL',json.dumps(j.get('error'),ensure_ascii=False)); break
        time.sleep(8)
elif cmd=='fetch':
    f=dict(folder=os.path.abspath(A[2]),state='run'); os.makedirs(f['folder'],exist_ok=True); M._renderboy_fetch_worker(c,A[1],f); say('FETCH',f.get('state'),f.get('done'),'/',f.get('total'),f['folder'],f.get('error') or '')
elif cmd=='cancel': say(c.request('POST','/v1/jobs/'+A[1]+'/cancel'))
