const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('fs');
const base="http://127.0.0.1:5106/",name=process.argv[2],mobile=name.includes('mobile'),w=mobile?390:1440,h=mobile?844:900;
async function run(){
 for(const ext of ['webm','json','png'])assert(!fs.existsSync(__dirname+'/'+name+'.'+ext),'choose a unique recording name');
 const browser=await chromium.launch();
 const ctx=await browser.newContext({viewport:{width:w,height:h},hasTouch:mobile,recordVideo:{dir:__dirname,size:{width:w,height:h}}});
 await ctx.addInitScript((mobile)=>{
   // Recording pointer only. No page styles, data, responses or application state are changed.
   let dot;
   function draw(e,down=false) {
     if(!document.body)return;
     const parent=document.querySelector('dialog[open]')||document.body;
     if(!dot){
       dot=document.createElement('div');dot.setAttribute('aria-hidden','true');
       dot.style.cssText='position:fixed;z-index:2147483647;pointer-events:none;width:0;height:0;left:0;top:0';
       if(!mobile)dot.innerHTML='<svg viewBox="0 0 30 34" width="28" height="32" style="position:absolute;left:-3px;top:-3px;filter:drop-shadow(1px 2px 2px #0004)"><path d="M3 3L5 27L11 21L16 31L21 28L16 18L25 17Z" fill="#201a33" stroke="white" stroke-width="2.2" stroke-linejoin="round"/></svg>';
     }
     if(dot.parentElement!==parent)parent.append(dot);
     dot.style.transform='translate('+e.clientX+'px,'+e.clientY+'px)';
     if(down){
       const ring=document.createElement('i');
       ring.style.cssText='position:absolute;left:-19px;top:-19px;pointer-events:none;width:38px;height:38px;border-radius:50%;background:#7257ff44;border:2px solid #5033c9;z-index:2147483646';
       dot.prepend(ring);ring.animate([{opacity:1,scale:.52},{opacity:0,scale:1.55}],{duration:425,fill:'forwards'}).onfinish=()=>ring.remove()
     }
   }
   if(!mobile)window.addEventListener('pointermove',e=>draw(e),true);
   window.addEventListener('pointerdown',e=>draw(e,true),true);
 },mobile)
 const p=await ctx.newPage(),video=p.video(),events=[],errors=[];
 let x=780,y=660;const requests=[];
 const start=Date.now(),wait=n=>p.waitForTimeout(n),q=s=>p.locator(s).first()
 const log=s=>{events.push([+((Date.now()-start)/1000).toFixed(2),s]);console.log(...events.at(-1))}
 p.setDefaultTimeout(5000)
 p.on('pageerror',e=>errors.push(e.message))
 p.on('response',r=>{if(r.status()>=400)errors.push(r.url());if(r.request().method()==='POST')requests.push(new URLSearchParams(r.request().postData()).get('action'))})
 async function move(nx,ny,dur=470){
   const ax=x,ay=y,frames=Math.ceil(dur/21),t=Date.now()
   for(let i=1;i<=frames;i++){
    const s=(1-Math.cos(Math.PI*i/frames))/2
    x=ax+(nx-ax)*s;y=ay+(ny-ay)*s
    await p.mouse.move(x,y)
    const left=t+i*dur/frames-Date.now();if(left>0)await wait(left)
   }
 }
 async function scroll(s,block='center'){
  await q(s).evaluate((el,block)=>el.scrollIntoView({block,behavior:'smooth'}),block);await wait(850)
 }
 async function target(s,rel=.49){
   await q(s).waitFor()
   let r=await q(s).boundingBox()
   if(r.y<6||r.y+r.height>h-5) {await scroll(s);r=await q(s).boundingBox()}
   const tx=r.x+r.width*rel,ty=r.y+r.height*.5
   if(!mobile)await move(tx,ty,Math.max(320,Math.min(660,Math.hypot(tx-x,ty-y)*.85)))
   await wait(180);return [tx,ty]
 }
 async function tap(s,hold=900,rel=.49){
   const [tx,ty]=await target(s,rel);log(s);
   assert(await q(s).evaluate((el,[tx,ty])=>el.contains(document.elementFromPoint(tx,ty)),[tx,ty]),s+' covered')
   if(mobile)await p.touchscreen.tap(tx,ty);
   else {await p.mouse.down();await wait(105);await p.mouse.up()}
   await wait(hold)
 }
 const {questions}=await import('../../../code/static/questions.js')
 const responses=[]
 p.on('response',async r=>{
   if(r.url().endsWith('/ask/recommend')){
     const data=await r.json()
     responses.push(data)
     log({generation:data,events:JSON.parse(new URLSearchParams(r.request().postData()).get('events'))})
   }
 })
 const limited=()=>assert.deepEqual(errors,[])
 const label=async s=>q(s).textContent()
 const generated=async()=>{
   await q('.catalog[data-state=generated],.catalog[data-state=backup]').waitFor({timeout:165000})
   limited()
   const state=await q('.catalog').getAttribute('data-state')
   log([state,await label('.edition-name'),await label('.topic'),await label('.reason')])
   assert.equal(state,'generated')
   await wait(1550)
 }
 async function search(text,expected){
   await tap('#finder nav a:last-child',690)
   await tap('#query',240);await p.keyboard.type(text,{delay:76});await wait(400)
   await tap('#finder button',1100)
   await q('.hit').waitFor()
   const hits=await p.locator('.hit a').evaluateAll(els=>els.slice(0,5).map(el=>+new URL(el.href).pathname.split('/').pop()))
   log([text,hits])
   await tap('.hit a',1370,.27)
   await q('#reader .folio').waitFor()
   await tap('#reader button',530)
   await tap('.again',900)
   await generated()
   const title=await label('.topic')
   const item=responses.at(-1).items.find(x=>x.title===title)
   assert(item&&hits.includes(item.page))
   assert.equal(item.page,expected)
   assert(!questions.some(x=>x.title===title||x.question===item.question))
   log({shown:item})
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1))
   await tap('.proof',1880)
   await q('#reader .folio').waitFor()
   assert.equal((await q('#reader mark.picked').innerText()).replace(/\s+/g,' '),item.quote)
   await tap('#reader button',890)
   return item
 }
 try{
  await p.goto(base);await q('.topic:not(:empty)').waitFor();await wait(1280)
  assert.equal(await q('.catalog').getAttribute('data-state'),'library')
  const first=mobile?await search('Wireshark statusbar',285):await search('packet diagram',280)
  await p.reload();await generated()
  assert.equal(responses.length,1)
  assert.equal(await label('.topic'),first.title)
  await tap('.interest-history summary',2250)
  log(await label('.generation-detail'))
  assert.match(await label('.generation-detail'),/未重新計費/)
  if(mobile){
    await tap('.forget',1650)
    assert.equal(await q('.catalog').getAttribute('data-state'),'library')
    assert.equal(await label('.interest-history summary'),'探索記憶')
    assert.equal(responses.length,1)
  }else{
    await tap('.interest-history summary',490)
    const second=await search('Zenmap translations',557)
    assert.notEqual(second.title,first.title)
    assert.equal(responses.length,2)
    await tap('.apply-prompt',1540,.77)
    assert.equal(await q('#query').inputValue(),second.question)
    await tap('button[value=ask]',210)
    await q('#answer').waitFor({timeout:155000})
    const copy=await q('.answer-copy').innerText()
    log(copy);log(await label('#basis small'))
    await wait(2900)
    const ids=await p.locator('.rank-line').evaluateAll(els=>els.map(x=>x.dataset.doc))
    assert.equal(ids[second.rank-1],'D'+String(second.page).padStart(3,'0'))
    log(ids);assert.equal(requests.filter(x=>x==='ask').length,1)
    if(await q('.cite-link').count()){
      await tap('.cite-link',1850)
      await tap('#reader button',1120)
    }
  }
  limited();log('verified')
 }finally{
  await ctx.close();await browser.close();fs.renameSync(await video.path(),__dirname+'/'+name+'.webm')
  fs.writeFileSync(__dirname+'/'+name+'.json',JSON.stringify(events))
 }
}
run().catch(e=>{console.error(e);process.exitCode=1})
