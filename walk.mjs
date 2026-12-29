// Снимки страницы: node shot.mjs папка ширина высота шаги... (шаг: номер, home или машина:номер)
import {createRequire} from 'node:module';import fs from 'node:fs';import {pathToFileURL} from 'node:url';import path from 'node:path'
const cand=[process.env.PW,'../robo7','../org-chem','../mkt','../steklo','../../popularity-lab','../../popularity-lab/app'].filter(Boolean);let chromium
for(const c of cand){try{chromium=createRequire(path.resolve(c,'x.js'))('playwright-core').chromium;break}catch{try{chromium=createRequire(path.resolve(c,'x.js'))('playwright').chromium;break}catch{}}}
// Весь показ стрелкой вправо, потом назад: время каждого шага, пропавшие кадры, наложения подписей
const b=await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:+(process.argv[2]||1600),height:+(process.argv[3]||900)}});let miss=0,err=0
p.on('requestfailed',()=>miss++);p.on('pageerror',e=>{err++;console.log('ERR',e.message)})
await p.goto(pathToFileURL(process.env.PAGE||'site/index.html').href);await p.waitForFunction(()=>document.querySelector('#load').classList.contains('off'));await p.waitForTimeout(400)
const N=await p.evaluate(()=>__a.steps.length);let slow=0
for(let i=1;i<N;i++){const t=Date.now();await p.keyboard.press('ArrowRight');await p.waitForFunction(i=>{const a=__a.state();return!a.busy&&a.step===i},i,{timeout:40000});const ms=Date.now()-t;slow=Math.max(slow,ms);await p.waitForTimeout(120)
 const r=await p.evaluate(()=>{const B=[...document.querySelectorAll('#labels button')].filter(b=>b.style.visibility!=='hidden').map(b=>[b.innerText.split('\n')[0],b.getBoundingClientRect()]),X=['#info','nav','header','#bare'].filter(s=>document.querySelector(s)).map(s=>[s,document.querySelector(s).getBoundingClientRect()]),o=[];const hit=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>3&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>3;for(let i=0;i<B.length;i++){for(let j=i+1;j<B.length;j++)if(hit(B[i][1],B[j][1]))o.push(B[i][0]+' / '+B[j][0]);for(const x of X)if(hit(B[i][1],x[1]))o.push(B[i][0]+' / '+x[0])}return{h:document.querySelector('#info h1').innerText.replace('\n',' '),n:B.length,o}})
 console.log(String(i).padStart(2),ms+'мс',r.h,'подписей',r.n,r.o.length?'НАЛОЖЕНИЯ: '+r.o.join('; '):'')}
const t=Date.now();await p.keyboard.press('0');await p.waitForFunction(()=>{const a=__a.state();return!a.busy&&a.step===0},null,{timeout:40000});console.log('домой',Date.now()-t+'мс','| самый долгий шаг',slow+'мс','| пропало кадров',miss,'| ошибок',err);await b.close()
