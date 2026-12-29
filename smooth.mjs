// Снимки страницы: node shot.mjs папка ширина высота шаги... (шаг: номер, home или машина:номер)
import {createRequire} from 'node:module';import fs from 'node:fs';import {pathToFileURL} from 'node:url';import path from 'node:path'
const cand=[process.env.PW,'../robo7','../org-chem','../mkt','../steklo','../../popularity-lab','../../popularity-lab/app'].filter(Boolean);let chromium
for(const c of cand){try{chromium=createRequire(path.resolve(c,'x.js'))('playwright-core').chromium;break}catch{try{chromium=createRequire(path.resolve(c,'x.js'))('playwright').chromium;break}catch{}}}
// Плавность: node smooth.mjs [url] [замедление процессора]. Сколько раз картинка вовремя сменилась и самые долгие паузы
const u=process.argv[2]||'site/index.html',b=await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:1600,height:900}});p.on('pageerror',e=>console.log('ERR',e.message))
if(+process.argv[3]>1)await(await p.context().newCDPSession(p)).send('Emulation.setCPUThrottlingRate',{rate:+process.argv[3]})
if(process.env.NETK){const c=await p.context().newCDPSession(p);await c.send('Network.enable');await c.send('Network.emulateNetworkConditions',{offline:false,latency:80,downloadThroughput:process.env.NETK*1024,uploadThroughput:1e5})}
const t0=Date.now();await p.goto(/^http/.test(u)?u:pathToFileURL(u).href);await p.waitForFunction(()=>document.querySelector('#load').classList.contains('off'));console.log('загрузка',Date.now()-t0+'мс | декодер',await p.evaluate(()=>typeof VC==='undefined'?'старые картинки':VC),'| защищённая страница',await p.evaluate(()=>isSecureContext))
await p.waitForTimeout(1500)
await p.evaluate(()=>{window.__f=[];let l=performance.now(),a=0,la=l;window.__g=[];(function t(n){__f.push(n-l);l=n;const k=at.d+at.s+at.i;if(k!==a){if(run||at.d==='dio')__g.push(n-la);la=n;a=k}requestAnimationFrame(t)})(l)})
for(const s of(process.argv[4]||'1,2,3,6,11,12').split(',').map(Number)){await p.evaluate(()=>{__f.length=__g.length=0});const t=Date.now();await p.evaluate(s=>__a.go(s),s);await p.waitForFunction(s=>!__a.state().busy&&__a.state().step===s,s,{timeout:60000});const r=await p.evaluate(()=>{const f=__f.slice(2),g=__g.slice(1);return{fps:Math.round(1000*f.length/f.reduce((a,b)=>a+b,0)),max:Math.round(Math.max(...f)),slow:g.filter(x=>x>90).length,gap:Math.round(Math.max(...g))}});console.log('шаг',s,Date.now()-t+'мс | экран',r.fps,'к/с, пауза до',r.max+'мс | фильм: задержек дольше 90мс',r.slow+', худшая',r.gap+'мс');await p.waitForTimeout(+process.env.PAUSE||400)}
await b.close()
