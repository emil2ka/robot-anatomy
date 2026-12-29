'use strict'
const $=s=>document.querySelector(s),cv=$('#c'),cx=cv.getContext('2d',{alpha:false}),W0=1600,H0=900,FREEZE=46,ORD=HOME.order.map(id=>MACHINES.findIndex(m=>m.id===id)).filter(i=>i>=0)
// Шаги: главный экран, дальше у каждой машины «вся» и её группы. Стрелки идут по ним подряд
const STEPS=[{m:-1,k:0}];for(const m of ORD)for(let k=1;k<=1+MACHINES[m].groups.length;k++)STEPS.push({m,k})
const stepOf=(m,k)=>STEPS.findIndex(s=>s.m===m&&s.k===k),LAST=STEPS.length-1
let step=0,target=0,at={d:'dio',s:'row',i:1},run=null,busy=false,vel=0,drag=null,dirty=true,sound=null,fade=0,fadeT=.4,push=0
let bare=false
const S=()=>STEPS[target],cur=()=>MACHINES.find(m=>m.id===at.d)
// ---------- кадры
// Фильмы лежат в H.264 группами по 8 кадров, каждая начинается с опорного: можно идти вперёд, назад и прыгать. Декодер — WebCodecs (обычно на видеокарте).
// По ссылке файл читается потоком, с диска подключается частями .js (браузер не даёт странице читать соседние файлы). Нет WebCodecs — берём старые картинки webp
const NET=/^http/.test(location.protocol),VID=(/^http/.test(location.protocol)?window.VIDNET:window.VIDEO)||{},store=new Map();let VC='VideoDecoder'in window&&Object.keys(VID).length>0
const part=(d,s,i)=>s==='zoom'&&VID[d+'/z0']?[d+'/z'+Math.floor((i-1)/30),(i-1)%30]:[d+'/'+s,i-1],nap=t=>new Promise(r=>setTimeout(r,t)) // подлёты лежат отдельными фильмами по группам
let hot=null,speed=0;const full=o=>o.bad||o.have>=o.buf.length,yields=k=>hot&&hot!==k&&store.has(hot)&&!full(store.get(hot)) // пока нужный фильм не докачан, остальные ждут
const ready=(k,sec)=>{if(!NET||!VC||!VID[k])return 1;const o=film(k);if(full(o))return 1;if(!speed||o.have<2e5)return o.have/o.buf.length*.5;const lag=(o.buf.length-o.have)/speed-sec*.85;return lag<=0?1:Math.min(.98,o.have/(o.have+lag*speed))} // 1 — можно начинать: докачается по ходу
const load=(d,s,i)=>{const m=new Image();m.ok=new Promise(r=>{m.onload=()=>r(m.ready=true);m.onerror=()=>r(m.bad=true)});m.src=`${d}/${s}/${String(i).padStart(4,'0')}.webp`;return m}
let mt=0,mb=0;const meter=(n,dt)=>{mt+=dt;mb+=n;if(mt>600){const v=mb/mt*1000;speed=speed?speed*.4+v*.6:v;mt=mb=0}} // байт в секунду
window.__v=(k,at,s)=>{const o=store.get(k);o.wait.push(fetch('data:application/octet-stream;base64,'+s).then(r=>r.arrayBuffer()).then(b=>{o.buf.set(new Uint8Array(b),at);o.have=at+b.byteLength}))}
function film(k){ // начать загрузку фильма, вернуть его запись
 let o=store.get(k);if(o)return o;const v=VID[k],off=[0];for(const n of v.l)off.push(off[off.length-1]+n)
 o={v,off,have:0,wait:[],buf:new Uint8Array(off[off.length-1])};store.set(k,o)
 o.done=(async()=>{if(!NET){for(let p=0;p<v.p;p++){while(hot!==k&&busy)await nap(60);await new Promise((y,n)=>{const e=document.createElement('script');e.src=`${k}.${p}.js`;e.onload=()=>{e.remove();y()};e.onerror=n;document.head.append(e)}).then(()=>Promise.all(o.wait))}return}
  for(let t=0;;t++)try{while(yields(k))await nap(80);const q=await fetch(k+'.bin',o.have?{headers:{Range:`bytes=${o.have}-`}}:{});if(!q.ok)throw 0;if(o.have&&q.status!==206)o.have=0;for(const rd=q.body.getReader();;){while(yields(k))await nap(80);const t0=performance.now(),{done,value}=await rd.read();if(done)break;o.buf.set(value,o.have);o.have+=value.length;meter(value.length,performance.now()-t0)}if(o.have>=o.buf.length)return;throw 0}catch(e){if(t>5)throw e;await new Promise(r=>setTimeout(r,500*(t+1)))}})()
 o.done.catch(()=>{o.bad=true});return o}
// очередь групп: сначала то, что просили последним кадром, забытое через 0,5 с выбрасывается
let soft=false,working=false;const decs={};const need=new Map(),inbox=new Map();let stamp=0
function decoder(k){const v=VID[k],big=!!v.w,D=decs[big];if(D&&D.state==='configured')return D;const d=decs[big]=new VideoDecoder({output:f=>{const k=inbox.get(f.timestamp);inbox.delete(f.timestamp);if(!k){f.close();return}
  if(big){let b=null;try{b=unpack(f)}catch(e){VID['dio/row']=undefined}f.close();if(b)keep(k,b)}else createImageBitmap(f).then(b=>keep(k,b)).catch(()=>{}).finally(()=>f.close())},error:()=>{if(soft)VC=false;soft=true;inbox.clear();dirty=true}})
 d.configure({codec:v.c,codedWidth:v.w||1920,codedHeight:v.h||1080,optimizeForLatency:true,...(soft?{hardwareAcceleration:'prefer-software'}:{})});return d}
// ряд моделей: в кадре сверху цвет, снизу прозрачность, видеокарта складывает их вместе
let gl=null;function unpack(f){if(!gl){const c=new OffscreenCanvas(f.displayWidth,f.displayHeight/2);gl=c.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false});const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}'],[gl.FRAGMENT_SHADER,'precision mediump float;varying vec2 v;uniform sampler2D t;void main(){float y=clamp(v.y,.0008,.9992)*.5;float a=texture2D(t,vec2(v.x,y+.5)).r;a*=smoothstep(.002,.030,a);gl_FragColor=vec4(min(texture2D(t,vec2(v.x,y)).rgb,vec3(a)),a);}']]){const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);gl.attachShader(p,h)}
  gl.linkProgram(p);gl.useProgram(p);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.bindAttribLocation(p,0,'a');gl.vertexAttribPointer(gl.getAttribLocation(p,'a'),2,gl.FLOAT,false,0,0);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());for(const q of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,q,gl.CLAMP_TO_EDGE);for(const q of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,q,gl.LINEAR)}
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,f);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);return gl.canvas.transferToImageBitmap()}
async function work(){if(working)return;working=true;try{while(need.size&&VC){const now=performance.now();let pick=null;for(const[g,t]of need){if(now-t>500){need.delete(g);continue}const[k,n]=g.split('#'),o=film(k),e=Math.min(o.v.l.length,(+n+1)*o.v.g);if(o.bad){need.delete(g);continue}if(o.have>=o.off[e]){pick=[g,k,+n*o.v.g,e,o];break}}
   if(!pick){await new Promise(r=>setTimeout(r,16));continue}const[g,k,a,e,o]=pick,D=decoder(k);for(let i=a;i<e;i++){const t=++stamp;inbox.set(t,(o.v.b||k.replace('/',''))+(i+1+(o.v.o||0)));D.decode(new EncodedVideoChunk({type:i===a?'key':'delta',timestamp:t,data:o.buf.subarray(o.off[i],o.off[i+1])}))}
   await D.flush().catch(()=>{});need.delete(g)}}catch(e){}working=false;if(need.size&&VC)setTimeout(work,0)}
const imgs={},bm=new Map(),want=new Set(),miss=new Set()
const keep=(k,b)=>{const o=bm.get(k);if(o){bm.delete(k);o.close()}bm.set(k,b);dirty=true;const n=at.d==='dio'?30:36;while(bm.size>n){const f=bm.keys().next().value;bm.get(f).close();bm.delete(f)}}
function bitmap(d,s,i){const k=d+s+i;if(bm.has(k)){const b=bm.get(k);bm.delete(k);bm.set(k,b);return b}
 const[q,z]=part(d,s,i),v=VC&&VID[q];if(v&&!(store.get(q)||{}).bad){const n=Math.floor(z/v.g),o=film(q);need.set(q+'#'+n,performance.now());if(o.have<o.off[Math.min(v.l.length,(n+1)*v.g)]&&!(d==='dio'&&busy))hot=q;work();return null}
 if(miss.has(k))return null;if(!want.has(k)){want.add(k);const m=d==='dio'?imgs[i]||load(d,s,i):load(d,s,i);m.ok.then(()=>m.bad?Promise.reject():createImageBitmap(m)).then(b=>{want.delete(k);keep(k,b)}).catch(()=>{want.delete(k);miss.add(k)})}return null}
// ---------- экран
const old=document.createElement('canvas'),ox=old.getContext('2d',{alpha:false});let W,H,K,OX,OY
const fit=()=>{const d=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;document.documentElement.style.setProperty('--k',Math.max(.62,Math.min(2,W/1600,H/860)).toFixed(3));cv.width=old.width=W*d;cv.height=old.height=H*d;K=Math.max(W/W0,H/H0);OX=(W-W0*K)/2;OY=(H-H0*K)/2;fade=0;dirty=true;if(!busy)place(true)}
const px=p=>[p[0]*W0*K+OX,p[1]*H0*K+OY]
function draw(){const d=cv.width/W;cx.globalAlpha=1;cx.imageSmoothingQuality='high';if(at.d==='dio')row(d);else{const b=bitmap(at.d,at.s,at.i);if(!b)return false;cx.drawImage(b,OX*d,OY*d,W0*K*d,H0*K*d)}
 if(fade>0){const e=fade*fade*(3-2*fade),z=1+push*(1-e);cx.globalAlpha=e;cx.drawImage(old,(1-z)*cv.width/2,(1-z)*cv.height/2,cv.width*z,cv.height*z);cx.globalAlpha=1}return true}
// ---------- главный экран: пять моделей в ряд. Все в одном кадре dio/row, поэтому крутятся вместе
const CELL=640,R=HOME.n.row,hov=HOME.order.map(()=>0),mix=(a,b,t)=>a+(b-a)*t,sm=t=>t*t*(3-2*t),cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));let rot=1,r0=1,lit=-1,intro=0,shown=0,ph=0,all=false
const REST=2.6,TURN=6,turnAt=p=>1+R*sm(cl((p-REST)/TURN)) // стоят лицом, потом вместе делают оборот
const wrap=i=>((Math.round(i)-1)%R+R)%R+1
function strip(i){i=wrap(i);const b=bitmap('dio','row',i);if(b){shown=i;return b}for(let a=1;a<R/2;a++)for(const q of[i-a,i+a]){const k='diorow'+wrap(q);if(bm.has(k))return bm.get(k)}return null}
const place5=()=>{const k=Math.min(W/1600,H/860),pad=28*k,P=(W-2*pad)/5,S=Math.min(P*1.16,H*.54);return{k,pad,P,S,y:H*.525}} // шаг колонки, размер модели, середина по высоте
function row(d){cx.fillStyle='#fff';cx.fillRect(0,0,cv.width,cv.height);const G=place5(),on=at.s==='dive',q=on?HOME.order.indexOf(at.q):-1,t=on?cl(at.i%HOME.n.dive===0?1:(at.i%HOME.n.dive-1)/(HOME.n.dive-1)):0,e=sm(t),to=on?HOME.to[at.q]:null
 if(on){let g=to[0]-r0;g=((g+R/2)%R+R)%R-R/2;rot=r0+g*sm(cl(t*1.15))}
 const b=strip(on?Math.round(rot/2)*2:rot);if(!b)return;const O=HOME.order.map((_,i)=>i).sort((a,b)=>(a===q)-(b===q)||hov[a]-hov[b])
 for(const i of O){let x=G.pad+G.P*(i+.5),y=G.y,s=G.S*(1+.24*hov[i]),a=1;HOME.order.forEach((_,m)=>{if(m!==i)x+=Math.sign(i-m)*14*G.k*hov[m]})
  if(intro<1){const u=cl(intro*1.6-i*.13),v=1-(1-u)**3;a=u;y+=(1-v)*60*G.k;s*=mix(.86,1,v)}
  if(on){if(i===q){x=mix(x,to[1]*W0*K+OX,e);y=mix(y,to[2]*H0*K+OY,e);s=mix(s,to[3]*W0*K*1.12,e)}else{a*=1-cl(t*2.2);x+=(i<q?-1:1)*sm(cl(t*1.3))*W*.16}}
  if(a<=0)continue;cx.globalAlpha=a;cx.drawImage(b,i*CELL,0,CELL,CELL,(x-s/2)*d,(y-s/2)*d,s*d,s*d)}cx.globalAlpha=1}
function cut(to,t=.45,p=0){ox.drawImage(cv,0,0);at=to;fade=1;fadeT=t;push=p;dirty=true} // мягкая склейка двух сцен
// ---------- маршрут: следующий отрезок пути к цели
const Z=g=>g*30,DV=HOME.n.dive,dive=id=>HOME.order.indexOf(id)*DV
function plan(){const t=S(),id=t.m<0?null:MACHINES[t.m].id
 if(at.d==='dio'){if(at.s==='dive'){const q=at.q,b=dive(q);if(q===id)return at.i<b+DV?{to:b+DV,v:62}:(ready(id+'/fly',5.6)<1?(bitmap(id,'fly',1),hot=id+'/fly',{wait:ready(id+'/fly',5.6)}):(cut({d:id,s:'fly',i:1},.6),plan()));return at.i>b+1?{to:b+1,v:-76}:(rot=r0,at={d:'dio',s:'row',i:1},plan())}
  if(!id)return null;r0=rot;at={d:'dio',s:'dive',i:dive(id)+1,q:id};return plan()}
 const M=cur(),same=M.id===id
 // без фона: серия white = оборот (o кадров) и по одному кадру на группу
 if(at.s==='white'){const o=M.white.o;if(same&&bare){if(t.k===1){if(at.i<=o)return null;cut({d:M.id,s:'white',i:1},.55,-.10);return null}const q=o+t.k-1;if(at.i!==q)cut({d:M.id,s:'white',i:q},.55,at.i>o?0:.14);return null}
  cut(at.i<=o?{d:M.id,s:'orbit',i:(at.i-1)*72/o+1}:{d:M.id,s:'zoom',i:(at.i-o)*30},.45);return plan()}
 if(at.s==='zoom'){const g=Math.floor((at.i-1)/30);if(same&&t.k===g+2){if(at.i<Z(g)+30){const u=at.i===Z(g)+1?ready(M.id+'/z'+g,1.1):1;return u<1?(bitmap(M.id,'zoom',at.i),hot=M.id+'/z'+g,{wait:u}):{to:Z(g)+30,v:27}}if(bare)cut({d:M.id,s:'white',i:M.white.o+g+1},.5);return null}if(at.i>Z(g)+1)return{to:Z(g)+1,v:-50};at={d:M.id,s:'orbit',i:1};return plan()}
 if(at.s==='orbit'){if(same&&bare){cut({d:M.id,s:'white',i:Math.round((at.i-1)*M.white.o/72)%M.white.o+1},.5);return plan()}if(same&&t.k===1)return null;if(at.i!==1){const n=M.n.orbit,f=at.i-1;return{spin:f<n/2?-f:n-f,v:56}}
  at=same?{d:M.id,s:'zoom',i:Z(t.k-2)+1}:{d:M.id,s:'fly',i:M.n.fly};return plan()}
 if(same)return at.i<M.n.fly?{to:M.n.fly,v:24}:(at={d:M.id,s:'orbit',i:1},plan())
 if(at.i>2)return{to:1,v:-34,st:3} // время назад: машина собирается
 r0=rot=1;ph=0;cut({d:'dio',s:'dive',i:dive(M.id)+DV,q:M.id},.45);return plan()}
function go(t){t=Math.max(0,Math.min(LAST,t));if(t===target&&!busy&&!(STEPS[t].k===1&&at.i!==1))return;if(STEPS[t].m!==STEPS[target].m)bare=false;target=t;vel=0;busy=true;if(run&&run.spin===undefined)run=null;ui();if(sound)sound.tick()}
$('#bare').onclick=e=>{const M=MACHINES[S().m];if(!M||!M.white||!VC||busy)return;bare=!bare;vel=0;busy=true;ui();e.currentTarget.blur()}
let last=0,acc=0,idle=0
function tick(now){const dt=Math.min(.05,(now-last)/1000);last=now
 if(fade>0&&(at.d==='dio'||bm.has(at.d+at.s+at.i)||miss.has(at.d+at.s+at.i))){fade=Math.max(0,fade-dt/fadeT);dirty=true}
 if(busy&&!run){const r=plan();if(r&&r.wait!==undefined)hold(r.wait);else if(r){hold(-1);if(r.spin!==undefined){r.left=Math.abs(r.spin);r.dir=Math.sign(r.spin)}else r.dir=Math.sign(r.v);r.st=r.st||1;run=r;acc=0}else{hold(-1);busy=false;step=target;ui();show()}}
 if(run){const n=at.s==='orbit'?cur().n.orbit:0,nxt=(i,a)=>run.spin!==undefined?((i-1+run.dir*a)%n+n)%n+1:run.dir>0?Math.min(run.to,i+run.st*a):Math.max(run.to,i-run.st*a);acc+=Math.abs(run.v)*dt
  while(acc>=1&&run){const q=nxt(at.i,1);const film=at.d!=='dio';if(film&&!bitmap(at.d,at.s,q)&&!miss.has(at.d+at.s+q)){acc=1;break}acc--;at={...at,i:q};dirty=true;if(film)for(let a=1;a*run.st<=14;a++)bitmap(at.d,at.s,nxt(q,a));if(run.spin!==undefined?--run.left<=0:q===run.to)run=null}
  if(at.s==='fly'&&run&&run.dir>0)cap(cur());else cap(null)
  if(at.d==='dio'&&at.s==='dive'&&run&&run.dir>0)for(let a=1;a<9;a++)bitmap(at.q,'fly',a);if(at.s==='fly'&&at.i>120)for(let a=1;a<4;a++)bitmap(at.d,'orbit',a)}
 else if(!busy&&at.d==='dio'){ph+=dt;if(!all)ph=Math.min(ph,REST);if(ph>=REST+TURN)ph-=REST+TURN;rot=turnAt(ph);if(wrap(rot)!==shown)dirty=true;for(let a=1;a<7;a++)bitmap('dio','row',wrap(turnAt(ph+a*.05)))}
 if(at.d==='dio'){if(intro<1){intro=Math.min(1,intro+dt/1.3);dirty=true}hov.forEach((h,i)=>{const g=!busy&&lit===i?1:0;if(Math.abs(g-h)>.002){hov[i]=h+(g-h)*(1-Math.exp(-dt*9));dirty=true}else hov[i]=g})}
 else if(!busy&&STEPS[step].k===1&&!drag&&Math.abs(vel)>.4){acc+=Math.abs(vel)*dt;vel*=Math.pow(.06,dt);if(acc>=1){acc--;turn(Math.sign(vel))}}
 if(dirty&&(draw()||miss.has(at.d+at.s+at.i)))dirty=false
 if(!busy&&STEPS[step].m>=0)place()
 if(sound){const M=cur();sound.set(M,at.s==='fly'?(at.i<FREEZE?1:Math.max(0,1-(at.i-FREEZE)/10)):0)}
 requestAnimationFrame(tick)}
const ring=()=>at.s==='white'?cur().white.o:cur().n.orbit
function turn(k){const n=ring(),q=((at.i-1+k)%n+n)%n+1;if(bitmap(at.d,at.s,q)||miss.has(at.d+at.s+q)){at={...at,i:q};dirty=true}for(let a=1;a<9;a++)bitmap(at.d,at.s,((q-1+a*k)%n+n)%n+1);bitmap(at.d,at.s,((q-1-4*k)%n+n)%n+1)}
let hs=0;function hold(v){const e=$('#wait');if(v<0){hs=0;e.className='';return}hs=hs||performance.now();if(performance.now()-hs>250)e.className='on';e.style.transform=`scaleX(${v})`;if(at.d==='dio')cap(MACHINES[S().m])} // сеть не успевает: спокойно ждём с полоской, а не рвём фильм
let capOn=null;function cap(M){if(M===capOn)return;const c=$('#cap');if(M){c.innerHTML=`<h1>${M.name}</h1><p>${M.kind}</p>`;c.className='on'}else c.className='';capOn=M}
// ---------- подписи
let tags=[]
function show(){const L=$('#labels'),G=$('#lines'),{m,k}=STEPS[step],M=MACHINES[m];L.innerHTML='';G.innerHTML='';tags=[];L.className=k>1?'z':'';if(m<0)return
 for(const id of k===1?M.show:M.groups[k-2][2]){const b=document.createElement('button');let g=-1
  {const[p,why]=M.parts[id];g=M.parts[id][2];b.innerHTML=k>1?`${p}<span>${why}</span>`:(M.short[id]||p);if(k>1)b.tabIndex=-1;else b.onclick=()=>go(stepOf(m,g+2))}
  L.append(b);const s=document.createElementNS('http://www.w3.org/2000/svg','g');s.innerHTML='<path/><circle r="4"/>';G.append(s);const t={id,g,b,s,x:0,y:0,w:b.offsetWidth,h:b.offsetHeight,first:true}
  const hl=v=>tags.forEach(u=>{if(k===1&&m>=0?u.g===g:u===t){u.b.classList.toggle('h',v);u.s.classList.toggle('h',v)}});b.onpointerenter=()=>hl(true);b.onpointerleave=()=>hl(false);b.onfocus=()=>hl(true);b.onblur=()=>hl(false);tags.push(t)}
 place(true)}
function esc(p,e,a){ // кратчайший выход из-под панели, лучше в сторону самой детали
 const c=[[e.right+10-p.x,0,a[0]>e.right],[e.left-10-p.w-p.x,0,a[0]<e.left],[0,e.bottom+10-p.y,a[1]>e.bottom],[0,e.top-10-p.h-p.y,a[1]<e.top]].map(([x,y,s])=>{const X=p.x+x,Y=p.y+y;return[x,y,Math.abs(x+y)+(s?0:260)+(X<8||X+p.w>W-8||Y<8||Y+p.h>H-8?900:0)]}).sort((m,n)=>m[2]-n[2])[0];p.x+=c[0];p.y+=c[1]}
function place(snap){if(!tags.length)return
 const{m,k}=STEPS[step],D=k===1?MACHINES[m].orbit:MACHINES[m].zoom,i=at.s!=='white'?at.i-1:at.i<=MACHINES[m].white.o?(at.i-1)*72/MACHINES[m].white.o:(at.i-MACHINES[m].white.o)*30-1,box=[$('#info'),$('nav'),$('header'),$('#hint'),$('#bare')].map(e=>e.getBoundingClientRect()).filter(e=>e.width>30),A=tags.map(t=>px(D[t.id][i]))
 const mx=A.reduce((s,a)=>s+a[0],0)/A.length,my=A.reduce((s,a)=>s+a[1],0)/A.length,far=(k===1?92:110)*Math.min(1.4,W/1600)
 const Q=tags.map((t,j)=>{;let dx=A[j][0]-mx,dy=A[j][1]-my-40;const l=Math.hypot(dx,dy)||1;return{x:A[j][0]+dx/l*far*1.25-t.w/2,y:A[j][1]+dy/l*far-t.h/2,w:t.w,h:t.h}})
 for(let r=0;r<40;r++)for(let a=0;a<Q.length;a++){const p=Q[a]
   for(let b=a+1;b<Q.length;b++){const q=Q[b],ox=Math.min(p.x+p.w,q.x+q.w)-Math.max(p.x,q.x)+12,oy=Math.min(p.y+p.h,q.y+q.h)-Math.max(p.y,q.y)+9;if(ox>0&&oy>0){if(oy<ox){const s=p.y+p.h/2<q.y+q.h/2?-1:1;p.y+=s*oy/2;q.y-=s*oy/2}else{const s=p.x+p.w/2<q.x+q.w/2?-1:1;p.x+=s*ox/2;q.x-=s*ox/2}}}
   for(let b=0;b<A.length;b++){const r=b===a?26:34,X=Math.max(p.x,Math.min(p.x+p.w,A[b][0])),Y=Math.max(p.y,Math.min(p.y+p.h,A[b][1]));let vx=X-A[b][0],vy=Y-A[b][1],l=Math.hypot(vx,vy);if(l<r){if(l<1){vx=0;vy=p.y+p.h/2<A[b][1]?-1:1;l=1;p.y+=vy*(p.h/2)}p.x+=vx/l*(r-l)*.6;p.y+=vy/l*(r-l)*.6}}
   for(const e of box)if(p.x<e.right+8&&p.x+p.w>e.left-8&&p.y<e.bottom+8&&p.y+p.h>e.top-8)esc(p,e,A[a])
   p.x=Math.max(12,Math.min(W-p.w-12,p.x));p.y=Math.max(12,Math.min(H-p.h-12,p.y))
   if(r>30)for(const e of box)if(p.x<e.right+6&&p.x+p.w>e.left-6&&p.y<e.bottom+6&&p.y+p.h>e.top-6)esc(p,e,A[a])}
 tags.forEach((t,j)=>{const q=Q[j],a=A[j],n=box[0],hid=a[0]<4||a[0]>W-4||a[1]<4||a[1]>H-4||(m>=0&&n&&a[0]>n.left&&a[0]<n.right&&a[1]>n.top&&a[1]<n.bottom);t.b.style.visibility=t.s.style.visibility=hid?'hidden':''
  const e=snap||t.first?1:.22;t.first=false;t.x+=(q.x-t.x)*e;t.y+=(q.y-t.y)*e;t.b.style.transform=`translate(${t.x.toFixed(1)}px,${t.y.toFixed(1)}px)`
  const bx=Math.max(t.x,Math.min(t.x+t.w,a[0])),by=Math.max(t.y,Math.min(t.y+t.h,a[1]));t.s.firstChild.setAttribute('d',`M${a[0].toFixed(1)} ${a[1].toFixed(1)}L${bx.toFixed(1)} ${by.toFixed(1)}`);t.s.lastChild.setAttribute('cx',a[0].toFixed(1));t.s.lastChild.setAttribute('cy',a[1].toFixed(1))})}
// ---------- панель и кнопки
$('#row').innerHTML=ORD.map(i=>`<button data-s="${stepOf(i,1)}"><b>${MACHINES[i].name}</b><span>${MACHINES[i].sph}</span></button>`).join('')
document.querySelectorAll('#row button').forEach((b,i)=>{const q=HOME.order.indexOf(MACHINES[ORD[i]].id);b.onpointerenter=b.onfocus=()=>{lit=q;if(VC)film(HOME.order[q]+'/fly')};b.onpointerleave=b.onblur=()=>{if(lit===q)lit=-1}})
let tabsFor=null,hintT=0
function ui(){const I=$('#info'),moving=busy,{m,k}=S(),M=MACHINES[m];for(const e of [$('#labels'),$('#lines')])e.style.opacity=moving?0:1;$('#labels').style.visibility=moving?'hidden':'';if(moving)tags=[]
 if(tabsFor!==m){tabsFor=m;const T=m<0?[]:[[M.tab||'Вся машина',stepOf(m,1)],...M.groups.map((g,j)=>[g[0],stepOf(m,j+2)])];$('#tabs').innerHTML=T.map(t=>`<button data-s="${t[1]}">${t[0]}</button>`).join('')}
 document.querySelectorAll('[data-s]').forEach(b=>b.classList.toggle('on',+b.dataset.s===target||(b.parentNode.id==='pick'&&m>=0&&+b.dataset.s===stepOf(m,1))||(b.parentNode.id==='pick'&&m<0&&+b.dataset.s===0)))
 $('#prev').disabled=target===0;$('#next').disabled=target===LAST;document.body.classList.toggle('turn',!moving&&k===1);document.body.classList.toggle('home',m<0);$('#home').className=moving||m>=0?'off':'';const B=$('#bare');B.className=m>=0&&!moving&&VC&&M.white?'':'off';document.body.classList.toggle('bare',bare&&m>=0&&!moving);B.textContent=bare?'Вернуть фон':'Убрать фон'
 $('#hint').textContent=moving||m<0||k!==1?'':'Потяни, чтобы повернуть. Нажми на часть, чтобы подлететь'
 clearTimeout(hintT);if(!moving&&k===1&&m>=0)hintT=setTimeout(()=>$('#hint').textContent='',5000)
 if(moving){I.className='off';return}cap(null)
 if(m<0){I.innerHTML='';I.className='off'}else{const[t,h]=k===1?M.whole:M.groups[k-2];I.innerHTML=`<h1${k>1?' class="s"':''}>${t}</h1>${h}`;I.className=''}}
$('#pick').innerHTML=[['Все машины',0],...ORD.map(i=>[MACHINES[i].name,stepOf(i,1)])].map(t=>`<button data-s="${t[1]}">${t[0]}</button>`).join('')
addEventListener('click',e=>{const b=e.target.closest('[data-s]');if(b){go(+b.dataset.s);b.blur()}})
$('#prev').onclick=()=>go(target-1);$('#next').onclick=()=>go(target+1)
addEventListener('keydown',e=>{const{m,k}=S();if(['ArrowRight',' ','PageDown','Enter'].includes(e.key)){if(e.key==='Enter'&&document.activeElement.tagName==='BUTTON')return;e.preventDefault();go(target+1)}else if(['ArrowLeft','PageUp','Backspace'].includes(e.key)){e.preventDefault();go(target-1)}else if(e.key==='Escape')go(m<0||k===1?0:stepOf(m,1));else if(e.key==='Home'||e.key==='0')go(0)
 else if(/^[1-9]$/.test(e.key)){const n=+e.key,t=m<0?(ORD[n-1]===undefined?-1:stepOf(ORD[n-1],1)):stepOf(m,n);if(t>=0)go(t)}else if('fFаА'.includes(e.key))$('#full').click();else if('bBиИ'.includes(e.key))$('#bare').click()})
cv.onpointerdown=e=>{if(busy)return;const{m,k}=STEPS[step];if(m<0||k!==1)return;drag={x:e.clientX,t:e.timeStamp,r:0};vel=0;cv.setPointerCapture(e.pointerId);document.body.classList.add('drag')}
cv.onpointermove=e=>{if(!drag){cv.style.cursor='';return}const n=ring(),d=(e.clientX-drag.x)*n/(W*.9);vel=vel*.7+.3*(d*1000/Math.max(8,e.timeStamp-drag.t));drag.r+=d;drag.x=e.clientX;drag.t=e.timeStamp;const q=Math.trunc(drag.r);if(q){drag.r-=q;turn(q)}}
cv.onpointerup=cv.onpointercancel=()=>{drag=null;document.body.classList.remove('drag')}
$('#full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen()
// ---------- звук: у каждой машины свой голос, при остановке времени тишина
$('#snd').onclick=e=>{if(!sound){const a=new AudioContext(),n=a.createBuffer(1,a.sampleRate*4,a.sampleRate),d=n.getChannelData(0);let b=0;for(let i=0;i<d.length;i++){b=(b+.02*(Math.random()*2-1))/1.02;d[i]=b*3.2}
  const w=a.createBufferSource(),lp=a.createBiquadFilter(),g=a.createGain(),o=a.createOscillator(),o2=a.createOscillator(),og=a.createGain(),of=a.createBiquadFilter(),mg=a.createGain();w.buffer=n;w.loop=true;lp.frequency.value=900;o.type='sawtooth';o2.type='triangle';of.type='lowpass';of.frequency.value=520;og.gain.value=.10;g.gain.value=0;mg.gain.value=1
  w.connect(lp).connect(g);o.connect(of);o2.connect(of);of.connect(og).connect(g);g.connect(mg).connect(a.destination);w.start();o.start();o2.start()
  sound={mg,on:true,set(M,v){const[f,l,q]=M?M.snd:[80,400,.4],t=a.currentTime;g.gain.setTargetAtTime(v*q,t,.05);o.frequency.setTargetAtTime(f*(.15+.85*v),t,.06);o2.frequency.setTargetAtTime(f/2*(.15+.85*v),t,.06);lp.frequency.setTargetAtTime(l*(.13+.87*v),t,.06)},tick(){const c=a.createOscillator(),k=a.createGain();c.frequency.value=1700;k.gain.setValueAtTime(.05,a.currentTime);k.gain.exponentialRampToValueAtTime(.0001,a.currentTime+.06);c.connect(k).connect(mg);c.start();c.stop(a.currentTime+.07)}}}
 else{sound.on=!sound.on;sound.mg.gain.value=sound.on?1:0}e.currentTarget.setAttribute('aria-pressed',sound.on);e.currentTarget.blur()}
// ---------- запуск: сначала главный экран, остальное догружается в фоне
addEventListener('resize',fit);fit();ui()
;(async()=>{if(VC)VC=await VideoDecoder.isConfigSupported({codec:Object.values(VID)[0].c,codedWidth:1920,codedHeight:1080}).then(r=>r.supported,()=>false)
 if(!VC&&!window.WEBP){$('#load b').textContent='Открой в Chrome или Edge';return}
 let n=0;const RV=VC&&VID['dio/row'],N=NET?8:40,L=i=>(imgs[i]=load('dio','row',i)).ok
 if(RV){const o=film('dio/row');hot='dio/row';while(!bm.has('diorow1')&&!o.bad&&VID['dio/row']){bitmap('dio','row',1);$('#load i').style.transform=`scaleX(${Math.min(1,o.have/o.off[8])})`;await new Promise(r=>setTimeout(r,20))}}
 if(!RV||!bm.has('diorow1')){VID['dio/row']=undefined;await Promise.all([...Array(N)].map((_,i)=>L(i+1).then(()=>{$('#load i').style.transform=`scaleX(${++n/N})`})))}for(let a=1;a<9;a++)bitmap('dio','row',a);$('#load').classList.add('off');last=performance.now();requestAnimationFrame(tick);show()
 if(VID['dio/row']&&RV)await film('dio/row').done.catch(()=>0);else for(let i=N+1;i<=R;i+=12)await Promise.all([...Array(12)].map((_,a)=>i+a<=R&&L(i+a)));all=true
 const G=(m,a)=>MACHINES[m].groups.map((_,g)=>MACHINES[m].id+'/z'+g).slice(a),order=()=>{const{m,k}=S(),F=i=>MACHINES[i].id+'/fly';if(m<0)return[...ORD.map(F),...ORD.flatMap(i=>[...G(i,0),MACHINES[i].id+'/white',MACHINES[i].id+'/orbit'])]
  const q=ORD.indexOf(m),nx=[...ORD.slice(q+1),...ORD.slice(0,q)],me=MACHINES[m].id;return[F(m),...G(m,Math.max(0,k-1)),me+'/white',...nx.slice(0,1).map(F),me+'/orbit',...nx.flatMap(i=>[F(i),...G(i,0),MACHINES[i].id+'/white',MACHINES[i].id+'/orbit']),...G(m,0)]}
 for(;VC;){const k=order().find(k=>VID[k]&&!store.has(k));if(!k)break;await film(k).done.catch(()=>0)}})()
window.__a={go,state:()=>({step,target,at,busy,tags:tags.length}),steps:STEPS,stepOf}
