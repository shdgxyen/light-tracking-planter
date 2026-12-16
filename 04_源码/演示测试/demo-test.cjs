const {chromium}=require('playwright'), assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
const page=await browser.newPage({viewport:{width:1180,height:800},locale:'zh-CN',offline:true});
let err=[];page.on('pageerror',e=>err.push(String(e)));
await page.goto(pathToFileURL(path.resolve(process.argv[2])).toString());await page.waitForTimeout(500);
const snap=async name=>page.screenshot({path:path.join(__dirname,name+'.png'),fullPage:true});
await snap('default');
const grid=await page.evaluate(()=>loop.map((v,i)=>[v,...point(i)]));
assert.equal(new Set(grid.map(x=>x[0])).size,18);
grid.forEach(([,x,y],i)=>{let [,a,b]=grid[(i+1)%18];assert.equal(Math.abs(x-a)+Math.abs(y-b),120)});
for(let [p,trace] of [['high','A3 → A4 → A5'],['mid','A3'],['low','A3 → A2 → A1']]){
 await page.selectOption('#kind',p);await page.click('#run');await page.waitForFunction(()=>finished);
 await page.waitForTimeout(450);
 console.log(p,await page.textContent('#journey'),await page.textContent('#act'));assert.equal(await page.textContent('#journey'),trace);
}
await page.setViewportSize({width:390,height:844});
await snap('phone');
await page.setViewportSize({width:1180,height:800});
await page.selectOption('#kind','high');await page.selectOption('#scene','shift');await page.click('#run');
await page.waitForTimeout(755);await page.click('#run');const before=await page.textContent('#journey');await page.waitForTimeout(750);
assert.equal(before,await page.textContent('#journey'));await page.click('#run');await page.waitForFunction(()=>finished);await page.waitForTimeout(450);
await snap('shift');
console.log('shift',await page.textContent('#journey'),await page.textContent('#act'));
await page.click('#restart');await page.click('[data-pos="4"]');assert.equal(await page.evaluate(()=>start),4);
await page.uncheck('#memory');await page.selectOption('#scene','night');await page.click('#run');assert.equal(await page.textContent('#act'),'夜间休眠');
let count=await page.evaluate(()=>{
 let n=0;for(const scene of Object.keys(scenes))for(const plant of Object.keys(profiles))for(const use of [false,true])for(let idx=0;idx<18;idx++){
  $('scene').value=scene;$('kind').value=plant;$('memory').checked=use;start=idx;prepare();
  let safe=30;while(!finished&&safe-->0)advance();if(!finished||$('reason').innerText.includes('undefined')||$('at').innerText.includes('undefined'))throw Error('wrong finish');
  n++;
 }return n;
});
console.log('UI tests',count,err);assert.deepEqual(err,[]);
}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
