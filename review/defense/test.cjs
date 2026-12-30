const {chromium,webkit}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs')
const origin=process.env.ORIGIN||'http://127.0.0.1:5098/',dir=process.env.CAPTURE_DIR
if(dir)fs.mkdirSync(dir,{recursive:true})
;(async()=>{
for(const [mode,engine,w,h] of [['desktop',chromium,1360,850],['mobile',webkit,390,844]]){
const b=await engine.launch()
try{
const p=await b.newPage({viewport:{width:w,height:h}}),issues=[],api=[]
p.on('pageerror',e=>issues.push(e.message));p.on('request',r=>{if(r.method()==='POST')api.push(new URL(r.url()).pathname)})
p.setDefaultTimeout(6000)
const shot=async name=>{await p.waitForTimeout(360);assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));if(dir)await p.screenshot({path:dir+'/'+mode+'-'+name+'.png'})}
await p.goto(origin);await shot('home')
await p.locator('nav a').last().click()
for(const term of ['packet diagram','zzqqxvvznosuchterm']){
await p.fill('#query',term);await p.press('#query','Enter');await p.waitForSelector('.response');assert.equal(await p.locator('.hit').count(),term.startsWith('p')?10:0)
}
await p.click('.again');await p.click('.saved-examples summary');await p.click('a[href*="A01"]');await shot('answer')
await p.locator('.cite-link').first().click();await p.waitForSelector('#reader mark');await shot('quote');await p.keyboard.press('Escape');await p.waitForSelector('#reader',{state:'hidden'})
await p.click('#trace a');await p.click('.control summary');await shot('memory')
assert.match(await p.innerText('.trace'),/25/);await p.click('.sample-nav a[href*="A04"]');await p.click('#trace summary');await shot('fact')
await p.click('.sample-nav a[href*="evaluation"]');await shot('checks');assert.match(await p.innerText('.checks'),/實際拒絕/)
console.log(mode,api,issues);assert.deepEqual(api,[]);assert.deepEqual(issues,[])
}finally{await b.close()}
}
})().catch(e=>{console.error(e);process.exitCode=1})
