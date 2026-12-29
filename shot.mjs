// Снимки страницы: node shot.mjs папка ширина высота шаги... (шаг: номер, home или машина:номер)
import {createRequire} from 'node:module';import fs from 'node:fs';import {pathToFileURL} from 'node:url';import path from 'node:path'
const cand=[process.env.PW,'../robo7','../org-chem','../mkt','../steklo','../../popularity-lab','../../popularity-lab/app'].filter(Boolean);let chromium
for(const c of cand){try{chromium=createRequire(path.resolve(c,'x.js'))('playwright-core').chromium;break}catch{try{chromium=createRequire(path.resolve(c,'x.js'))('playwright').chromium;break}catch{}}}
if(!chromium){console.log('NO PLAYWRIGHT');process.exit(1)}
const[dir,w,h,...steps]=process.argv.slice(2);fs.mkdirSync(dir,{recursive:true});const b=await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:+w,height:+h}});p.on('pageerror',e=>console.log('ERR',e.message));let miss=0;p.on('requestfailed',r=>{if(miss++<3)console.log('НЕТ КАДРА',r.url().slice(-28))})
await p.goto(pathToFileURL(process.env.PAGE||'site/index.html').href);await p.waitForFunction(()=>document.querySelector('#load').classList.contains('off'));await p.waitForTimeout(700)
for(const s of steps){const t0=Date.now(),n=await p.evaluate(s=>{const[a,k]=s.split(':'),m=MACHINES.findIndex(x=>x.id===a),t=s==='home'?0:m>=0?__a.stepOf(m,+k):+s;__a.go(t);return t},s)
 if(process.env.MID&&s!=='home'){await p.waitForTimeout(+process.env.MID);await p.screenshot({path:`${dir}/${w}x${h}-${s.replace(':','_')}-mid.jpg`,quality:85,type:'jpeg'})}
 await p.waitForFunction(n=>{const a=__a.state();return!a.busy&&a.step===n},n,{timeout:40000});const ms=Date.now()-t0;await p.waitForTimeout(600);await p.screenshot({path:`${dir}/${w}x${h}-${s.replace(':','_')}.jpg`,quality:85,type:'jpeg'});console.log(s,ms+'ms',JSON.stringify(await p.evaluate(()=>__a.state())))}
if(miss)console.log('пропало кадров:',miss);await b.close()
