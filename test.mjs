// Проверка управления страницей
import {createRequire} from 'node:module';import fs from 'node:fs';import {pathToFileURL} from 'node:url';import path from 'node:path'
const cand=[process.env.PW,'../robo7','../org-chem','../mkt','../steklo','../../popularity-lab','../../popularity-lab/app'].filter(Boolean);let chromium
for(const c of cand){try{chromium=createRequire(path.resolve(c,'x.js'))('playwright-core').chromium;break}catch{try{chromium=createRequire(path.resolve(c,'x.js'))('playwright').chromium;break}catch{}}}
// Проверка управления: node test.mjs (PAGE=страница)
const b=await chromium.launch({channel:'chrome',args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:1600,height:900}});let err=0,bad=0
p.on('pageerror',e=>{err++;console.log('ERR',e.message)});p.on('requestfailed',r=>{err++;console.log('MISS',r.url().slice(-40))})
const st=()=>p.evaluate(()=>__a.state()),idle=n=>p.waitForFunction(n=>{const a=__a.state();return!a.busy&&(n<0||a.step===n)},n,{timeout:40000}),ok=(t,c)=>{console.log(c?'ok  ':'FAIL',t);if(!c)bad++}
await p.goto(pathToFileURL(process.env.PAGE||'site/index.html').href);await p.waitForFunction(()=>document.querySelector('#load').classList.contains('off'));await p.waitForTimeout(500)
const S=await p.evaluate(()=>__a.steps.length);console.log('шагов',S)
const L=p.locator('#labels button'),M=p.locator('#row button');ok('на главном экране все машины',await M.count()===await p.evaluate(()=>MACHINES.length))
await M.first().click();await p.waitForTimeout(2300);ok('в начале фильма видно название',await p.evaluate(()=>document.querySelector('#cap').className==='on'));await idle(1);ok('клик по названию открывает машину',(await st()).step===1)
const i0=(await st()).at.i;await p.mouse.move(1150,640);await p.mouse.down();for(let k=1;k<=12;k++)await p.mouse.move(1150-k*30,640,{steps:2});await p.mouse.up();await p.waitForTimeout(900);const i1=(await st()).at.i;ok(`мышка крутит (${i0} → ${i1})`,i1!==i0)
await L.nth(1).click();await idle(-1);const s2=await st();ok('клик по детали подлетает к группе',s2.at.s==='zoom'&&s2.step>1)
await p.keyboard.press('Escape');await idle(1);ok('Esc возвращает к машине',(await st()).step===1)
await p.keyboard.press('ArrowRight');await idle(2);await p.keyboard.press(' ');await idle(3);await p.keyboard.press('ArrowLeft');await idle(2);ok('стрелки и пробел',(await st()).step===2)
await p.keyboard.press('4');await idle(4);ok('цифра 4',(await st()).step===4);await p.keyboard.press('PageDown');await p.waitForTimeout(200);await p.keyboard.press('PageUp');await idle(4);ok('передумал на ходу, вернулся',(await st()).step===4)
await p.keyboard.press('0');await idle(0);await p.waitForFunction(()=>rot>30,null,{timeout:9000});ok('модели делают оборот',true);await p.mouse.move(490,470);await p.waitForTimeout(500);ok('наведение увеличивает модель',await p.evaluate(()=>hov[1])>.9);await p.mouse.click(490,470);await idle(-1);ok('клик прямо по модели',(await st()).at.d===await p.evaluate(()=>HOME.order[1]))
await p.setViewportSize({width:1280,height:720});await p.waitForTimeout(400);ok('другой размер экрана',(await st()).tags>3)
await p.click('#snd');await p.waitForTimeout(200);ok('звук включается',await p.evaluate(()=>document.querySelector('#snd').getAttribute('aria-pressed')==='true'))
console.log(err||bad?`ПЛОХО: ошибок ${err}, не прошло ${bad}`:'ВСЁ ХОРОШО');await b.close()
