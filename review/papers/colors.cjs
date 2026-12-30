const assert=require('node:assert/strict')
const tones=['#a898ff','#ff8654','#ffc947','#70cfbc','#7cafff'].map(hex=>'rgb('+hex.slice(1).match(/../g).map(v=>parseInt(v,16)).join(', ')+')')
async function bg(p,sel){return p.locator(sel).evaluateAll(els=>els.map(e=>getComputedStyle(e).backgroundColor))}
async function verifyRows(p,scope){
 const colors=await bg(p,scope+' .rank-line b')
 assert.deepEqual(colors,tones)
 const map=Object.fromEntries((await p.locator(scope+' .rank-line').evaluateAll(els=>els.map(el=>el.dataset.doc))).map((id,i)=>[id,colors[i]]))
 if(scope==='#answer'){
  const ids=await p.locator('.cite-link').allTextContents()
  assert.deepEqual(await bg(p,'.cite-link'),ids.map(t=>map[t.slice(1,-1)]))
 }
 return map
}
async function reader(p,color){
 await p.locator('#reader .folio').waitFor()
 for(const sel of ['#reader header','#reader .turner [aria-current=true]','#reader mark.picked'])assert.deepEqual(await bg(p,sel),[color],sel)
}
module.exports={bg,verifyRows,reader,tones}
