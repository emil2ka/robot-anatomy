// Снимки страницы: node shot.mjs папка ширина высота шаги... (шаг: номер, home или машина:номер)
import {createRequire} from 'node:module';import fs from 'node:fs';import {pathToFileURL} from 'node:url';import path from 'node:path'
const cand=[process.env.PW,'../robo7','../org-chem','../mkt','../steklo','../../popularity-lab','../../popularity-lab/app'].filter(Boolean);let chromium
for(const c of cand){try{chromium=createRequire(path.resolve(c,'x.js'))('playwright-core').chromium;break}catch{try{chromium=createRequire(path.resolve(c,'x.js'))('playwright').chromium;break}catch{}}}
// Проверка сайта по ссылке: node net.mjs URL секунд_на_шаг шаг шаг ...
const b=await chromium.launch({channel:'chrome'}),p=await b.newPage({viewport:{width:1600,height:900}});let miss=0,err=0;const seen={}
p.on('response',r=>{const u=r.url();if(u.startsWith('http')){seen[u]=(seen[u]||0)+1;if(r.status()>=400){miss++;console.log(r.status(),u.slice(-30))}}});p.on('pageerror',e=>{err++;console.log(e.message)})
const t0=Date.now();await p.goto(process.argv[2]);await p.waitForFunction(()=>window.__a&&document.querySelector('#load').classList.contains('off'),null,{timeout:50000});console.log('главный экран',Date.now()-t0+'мс')
for(const s of process.argv.slice(4).map(Number)){await p.waitForTimeout(process.argv[3]*1000);const t=Date.now();await p.evaluate(s=>__a.go(s),s);await p.waitForFunction(s=>!__a.state().busy&&__a.state().step===s,s,{timeout:55000});console.log('шаг',s,await p.evaluate(()=>(document.querySelector('#info h1')||document.querySelector('#home h1')).innerText.replace('\n',' ')),Date.now()-t+'мс')}
console.log('пропало',miss,'ошибок',err,'скачано файлов',Object.keys(seen).length,'дважды',Object.values(seen).filter(n=>n>1).length);await b.close()
