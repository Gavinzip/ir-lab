const {chromium}=require('playwright'),assert=require('node:assert/strict')
const {bg,verifyRows,reader,tones}=require('./colors.cjs')
async function check(browser,width,height){
 const p=await browser.newPage({viewport:{width,height},reducedMotion:'reduce',hasTouch:width<500})
 p.setDefaultTimeout(4000)
 const issues=[]
 p.on('pageerror',e=>issues.push(e.message))
 p.on('response',r=>{if(r.status()>=400||r.request().method()==='POST')issues.push(r.status())})
 const q=s=>p.locator(s).first()
 await p.goto(process.env.ORIGIN)
 await q('.saved-examples summary').click()
 await q('.examples a').click()
 await q('#answer').waitFor()
 const map=await verifyRows(p,'#answer')
 const original=p.url()
 for(const i of [1,4,0,3,2]){
  const row=p.locator('.rank-line').nth(i)
  const id=await row.getAttribute('data-doc')
  await row.locator('a').click()
  await reader(p,tones[i])
  assert((await q('#reader-title').innerText()).startsWith(id))
  if(await p.locator('#reader .turner a').count()>1){
   await p.locator('#reader .turner a').nth(1).click()
   await reader(p,tones[i])
  }
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
  await p.keyboard.press('Escape');await q('#reader').waitFor({state:'hidden'})
  assert.equal(p.url(),original)
 }
 await p.goForward();await reader(p,tones[2]);await p.goBack()
 await q('#reader').waitFor({state:'hidden'})
 for(const a of await p.locator('.cite-link').all()){
  await a.click()
  await reader(p,map[(await a.innerText()).slice(1,-1)])
  await q('#reader button').click();await q('#reader').waitFor({state:'hidden'})
 }
 await q('#basis summary').click();assert.deepEqual(await bg(p,'.originals a'),tones)
 await p.reload();assert.deepEqual(await verifyRows(p,'#answer'),map)
 await q('.cite-link').click({modifiers:['Shift']})
 const other=await p.context().waitForEvent('page',{timeout:1200}).catch(()=>p.context().pages().find(x=>x!==p))
 assert(other);await other.waitForLoadState()
 await other.locator('mark.picked').waitFor()
 assert.deepEqual(await bg(other,'.content-page .eyebrow'),[tones[1]])
 assert.deepEqual(await bg(other,'mark.picked'),[tones[1]])
 await other.close();assert.deepEqual(issues,[])
 await p.close()
 console.log('verified',width,map)
}
;(async()=>{const b=await chromium.launch()
 try{for(const [w,h] of [[1440,900],[390,844],[320,650],[900,768]])await check(b,w,h)}finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
