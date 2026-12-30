(() => {
 const field=document.querySelector('#query');
 if(!field)return;
 const note=document.querySelector('#pending');
 const idle=note.textContent;
 let previous=field.value;
 let response=document.querySelector('.response');
 const form=field.form;
 const desk=document.querySelector('.workbench');
 const files=desk.querySelector('.matches');
 const status=desk.querySelector('[role=status]');
 const reduce=matchMedia('(prefers-reduced-motion: reduce)');
 let busy=false,flight;
 field.addEventListener('input',()=>{
   if(!busy && note.textContent!==idle)note.textContent=idle;
   if(response)response.hidden=previous!==field.value;
   const error=document.querySelector('[role=alert]');
   if(error)error.hidden=true;
 });
 field.addEventListener('keydown',event=>{
   if(event.key==='Enter'&&!event.shiftKey&&!event.isComposing&&event.keyCode!==229){
     event.preventDefault();if(!busy)form.requestSubmit(form.querySelector('button'));
   }
 });
 for(const a of form.querySelectorAll('nav a')){
   a.addEventListener('click',e=>{
     if(busy){e.preventDefault();return}
     try{if(field.value)sessionStorage.setItem('finder:draft',JSON.stringify([a.href,field.value]));}catch{}
   });
 }
 try{
   const [url,draft]=JSON.parse(sessionStorage.getItem('finder:draft')||'[]');
   sessionStorage.removeItem('finder:draft');
   if(location.href===url && !field.value)field.value=draft;
 }catch{}

 function reset(){
   busy=false;field.readOnly=false;
   for(const f of document.forms)f.removeAttribute('aria-busy');
   for(const btn of document.querySelectorAll('button[data-original]'))btn.textContent=btn.dataset.original;
   document.body.classList.remove('consulting');
   desk.hidden=true;files.replaceChildren();status.textContent='';
   note.textContent=idle;
 }
 window.addEventListener('pageshow',reset);
 window.addEventListener('pagehide',()=>flight?.abort());
 // Reader entries use the same live page. A back/forward step between
 // distinct searches restores the corresponding GET, never a POST.
 let route=location.pathname+location.search;
 window.addEventListener('popstate',event=>{
   if(!event.state?.reading && location.pathname+location.search!==route)location.reload();
 });
 function showAnswer(fragment,url){
   const next=fragment.querySelector('#answer');
   const oldRank=files.querySelector('.ranking');
   const oldY=oldRank?.getBoundingClientRect().top;
   const oldHeight=desk.getBoundingClientRect().height;
   const main=document.querySelector('#main');
   const finder=form.closest('.finder');
   // Keep the editor, event delegation and source dialog in this document.
   response?.remove();
   main.querySelectorAll('.catalog,[role=alert],.hero,.saved-examples,.examples').forEach(el=>el.remove());
   finder.classList.add('compact');
   document.querySelector('.top').replaceWith(fragment.querySelector('.top'));
   previous=field.value;
   reset();
   response=next;
   document.dispatchEvent(new CustomEvent('ir:answered',{detail:next}));
   finder.after(response);
   if(location.href!==url)history.pushState({answer:true},'',url);
   route=location.pathname+location.search;
   response.tabIndex=-1;
   response.focus({preventScroll:true});
   const ranking=response.querySelector('.ranking');
   if(!ranking || reduce.matches || oldY==null)return;
   // One shared offset preserves the distance between all five rows.
   const shift=oldY-ranking.getBoundingClientRect().top;
   const ease='cubic-bezier(.22,.79,.21,1)';
   const motion={duration:565,easing:ease};
   const h=response.getBoundingClientRect().height;
   response.animate([{clipPath:'inset(0 0 '+Math.max(0,h-oldHeight)+'px round 20px)'},{clipPath:'inset(0 round 20px)'}],motion);
   ranking.animate([{transform:'translateY('+shift+'px)'},{transform:'none'}],motion);
   response.querySelector('.answer-copy').animate([
     {opacity:0,transform:'translateY(-8px)'},{opacity:1,transform:'none'}
   ],{duration:390,delay:125,easing:ease,fill:'backwards'});
   response.querySelector('.answer-tools')?.animate([{opacity:0},{opacity:1}],{duration:240,delay:300,fill:'backwards'});
 }
 // inspect and ask render the same ranking partial from the fixed corpus.
 async function lookup(action){
   const body=new URLSearchParams(new FormData(form));
   files.dataset.phase=action;
   body.set('action',action);
   flight=new AbortController();
   const r=await fetch(form.getAttribute("action"),{method:'POST',body,signal:flight.signal});
   if(!r.ok)throw new Error(action);
   const fragment=new DOMParser().parseFromString(await r.text(),'text/html');
   if(!fragment.querySelector('#answer'))throw new Error('no response');
   if(action==='ask'){
     if(!r.redirected || fragment.querySelector('#query').value!==field.value)throw new Error('answer mismatch');
     showAnswer(fragment,r.url);
     return;
   }
   const ranking=fragment.querySelector('.ranking');
   if(!ranking)return 0;
   ranking.inert=true;
   files.replaceChildren(ranking);
   return ranking.querySelectorAll('.rank-line').length;
 }
 function start(message){
   const box=document.querySelector('.composer');
   const before=box.getBoundingClientRect();
   // Use the real cover for the brief exit. Only the search editor changes column.
   const exits=reduce.matches ? [] : [...document.querySelectorAll('.catalog,.hero,.saved-examples')].map(el=>[el,el.getBoundingClientRect()]);
   for(const [el,r] of exits){
     if(r.top>innerHeight || r.bottom<0)continue;
     const stage=document.createElement('div');
     stage.className='cover-exit';
     stage.inert=true;
     Object.assign(stage.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});
     document.body.append(stage);
     const visual=el.cloneNode(true);

     // Internal SVG references still point to the original definitions.
     visual.querySelectorAll('[id]').forEach(el=>el.removeAttribute('id'));
     stage.append(visual);
     const right=el.classList.contains('catalog');
     const anim=stage.animate([{opacity:1},{opacity:0,transform:right?'translate(28px,8px) rotate(3deg)':'translateY(-12px)'}],
       {duration:245,easing:'ease-out'});
     anim.onfinish=anim.oncancel=()=>stage.remove();
   }
   document.body.classList.add('consulting');
   if(response)response.hidden=true;
   desk.hidden=false;
   status.textContent=message;
   field.blur();
   window.scrollTo({top:0,behavior:'instant'});
   const after=box.getBoundingClientRect();
   const dx=before.left-after.left,dy=before.top-after.top;
   if(!reduce.matches && (dx||dy))box.animate([
     {transformOrigin:'0 0',transform:'translate('+dx+'px,'+dy+'px) scaleX('+before.width/after.width+')'},
     {transformOrigin:'0 0',transform:'none'}],
     {duration:430,easing:'cubic-bezier(.19,.8,.2,1)'});
 }
 document.addEventListener('submit',async e=>{
   const f=e.target;
   if(busy)return e.preventDefault();
   field.value=field.value.replace(/[\r\n]+/g,' ').trim();
   if(f===form&&!field.value){e.preventDefault();field.focus();return}
   const action=e.submitter?.value;
   busy=true;field.readOnly=true;f.ariaBusy='true';
   if(f!==form){
     const message=action==='reflect'?'正在根據回饋整理回答方法…':'正在更新回饋…';
     note.textContent=message;
     if(e.submitter){e.submitter.dataset.original=e.submitter.textContent;e.submitter.textContent=message;}
     return;
   }
   if(action!=='ask'){
     start('正在搜尋館藏…');return;
   }
   e.preventDefault();
   start('正在比對索引…');
   try{
     const count=await lookup('inspect');
     if(!count){
       reset();
       if(response)response.hidden=true;
       note.textContent='沒有找到相關文件，請試試其他英文關鍵字。這次未呼叫 GPT。';
       return;
     }
     status.textContent='找到 '+count+' 篇文件，AI 正在整理回答';
     await lookup('ask');
   }catch(err){
     if(err.name==='AbortError')return;
     reset();
     note.textContent=files.dataset.phase==='ask'?'沒有收到完整回答。請先檢查連線和 API 額度，系統不會自動重送。':'未能讀取索引，請重新整理頁面再試。';
   }
 });
})();
