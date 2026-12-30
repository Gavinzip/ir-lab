import {suggested,revisionOf} from './terra.js';
import {sources} from './questions.js';
import {signal,recommend,remember,historyForBrowser,clearInterests,subscribe} from './interests.js';

const form=document.querySelector('#finder');
const keyword=form?.method==='get';
const input=form?.querySelector('#query');
const pending='ir:submitted';
function recordResults(container,first){
  if(!first)return;
  const rows=[first,...container.querySelectorAll('.hit,.rank-line')];
  const pages=[...new Set(rows.map(row=>Number(new URL(row.querySelector('a[data-read]').href).pathname.split('/').pop())))].slice(0,5);
  remember(signal('query',input.value,first.dataset.url,pages));
}
if(form){
  // Commit once when a manual submit has actual results. Ignore reloads,
  // stored demos, rank previews and back/forward navigation.
  let submitted=false;
  try{
    submitted=sessionStorage.getItem(pending)==='1';
    sessionStorage.removeItem(pending);
  }catch{}
  if(submitted){
    const first=document.querySelector('.hit, #answer .rank-line');
    recordResults(document,first);
  }
  form.addEventListener('submit',e=>{
    if(e.submitter?.value==='ask'||!input.value.trim())return;
    try{sessionStorage.setItem(pending,'1')}catch{}
  });
  document.addEventListener('ir:answered',({detail})=>{
    const first=detail.querySelector('.rank-line.cited')||detail.querySelector('.rank-line');
    recordResults(detail,first);
  });
  document.addEventListener('ir:read',({detail})=>remember(signal('read',detail.title,detail.url,[Number(location.pathname.split('/').pop())])));
}

function explore(panel){
  const get=sel=>panel.querySelector(sel);
  const link=get('.folio-link'),paging=get('.paging'),leaf=get('.leaf');
  const memory=get('.interest-history'),forget=get('.forget');
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  const two=n=>String(n).padStart(2,'0');
  let active=0,entries=[],cycle=0,touched=false,mode='',generation='';
  const proof=get('.proof'),info=get('.generation-detail');
  function explain(entry){
    proof.hidden=!entry.href;
    if(entry.href){
      proof.href=entry.href;
      proof.textContent='D'+String(entry.page).padStart(3,'0')+' ↗';
      proof.title=entry.quote;
      proof.setAttribute('aria-label','核對推薦原文 '+proof.textContent);
    }else proof.removeAttribute('href');
    get('.reason').textContent=entry.href?entry.reason:mode||entry.reason;
    info.textContent=generation+(entry.href?
      (entry.origin==='history'?'來自近期查到的文件':'延伸到相關手冊')+'，這段引文位於新題的第 '+entry.rank+' 筆結果。':'');
  }
  function cancelTurn(){for(const anim of leaf.getAnimations({subtree:true}))anim.cancel()}
  reduce.addEventListener('change',()=>{if(reduce.matches)cancelTurn()});
  function turn(step){
    if(!entries.length)return;
    if(step)touched=true;
    cancelTurn();
    active=(active+step+entries.length)%entries.length;
    const entry=entries[active];
    const [,topic,edition]=sources[entry.source];
    panel.dataset.edition=edition;
    const name=get('.edition-name');
    name.textContent=entry.source;
    name.setAttribute('font-size','63');
    const width=name.getComputedTextLength();
    if(width>315)name.setAttribute('font-size',String(Math.floor(63*315/width)));
    get('.topic').textContent=entry.title;
    link.setAttribute('aria-label',panel.dataset.action+'，'+entry.title);
    get('.number').textContent='Q.'+two(active+1);
    get('.translation').textContent=entry.href?'Terra  /  '+topic:topic;
    get('.position').textContent=two(active+1)+' / '+two(entries.length);
    explain(entry);
    if(step&&!reduce.matches){
      leaf.animate([
        {transform:'translate('+(step*22)+'px,-30px) rotate('+(step*5)+'deg)',opacity:.42},
        {transform:'none',opacity:1}
      ],{duration:430,easing:'cubic-bezier(.16,.78,.24,1)'});
    }
  }
  const requestNew=get('.generate-prompt');
  requestNew?.addEventListener('click',()=>refresh(true));
  function refresh(requested=false){
    if(!panel.isConnected)return;
    const run=++cycle;
    const history=historyForBrowser();
    const revision=revisionOf(history);
    touched=false;
    const runAI=requested===true && revision && requestNew;
    if(requestNew)requestNew.hidden=!revision||!!runAI;
    mode=runAI?'精選 · Terra 產題中…':'';
    panel.dataset.state=runAI?'loading':'library';
    generation=info.textContent='';
    entries=recommend(history||[]);
    active=0;
    const size=history?.length||0;
    const count=new Map();
    for(const e of history||[])count.set(e.source,1+(count.get(e.source)||0));
    const summary=[...count].sort((a,b)=>b[1]-a[1]).map(([name,n])=>name+' × '+n).join('、');
    get('.interest-count').textContent=history===null?'此瀏覽器無法使用本機儲存，僅顯示館藏精選。':
      size?'最近 '+size+' 次活動　'+summary:'還沒有紀錄。搜尋或讀過原文後，這裡會推薦延伸問題。';
    get('summary').textContent=size?'探索記憶 · '+size:'探索記憶';
    forget.hidden=!size;
    paging.hidden=entries.length<2;
    link.disabled=get('.apply-prompt').disabled=!entries.length;
    get('.pick').hidden=!entries.length;
    if(entries.length)turn(0);
    else{
      proof.hidden=true;
      get('.edition-name').textContent='IR Lab';
      get('.number').textContent='✓';
      get('.translation').textContent='已讀完本輪';
      get('.reason').textContent='已探索所有題目';
    }
    if(!runAI)return;
    suggested(panel,history).then(result=>{
      if(!result||run!==cycle||!panel.isConnected||revisionOf(historyForBrowser())!==revision)return;
      const dynamic=result.items;
      const keep=entries[active];
      if(dynamic.length){
        mode='館藏精選';
        const extras=entries.filter(e=>!dynamic.some(q=>q.source===e.source));
        entries=[...dynamic,...extras];
        if(!touched&&dynamic.length>1&&dynamic[1].source===dynamic[0].source){
          const other=entries.findIndex(x=>x.source!==dynamic[0].source);
          if(other>1)entries.splice(1,0,entries.splice(other,1)[0]);
        }
        if(touched&&keep)entries=[keep,...entries.filter(e=>e!==keep)];
        active=0;
        panel.dataset.state='generated';
        generation='Terra 生成 '+dynamic.length+' 題，已比對前五篇與原文。'+
          (result.reused?'沿用上次結果，未重新計費。':'')+(result.storageError?'瀏覽器未能保存快取。':'');
        link.disabled=get('.apply-prompt').disabled=false;
        get('.pick').hidden=false;
        paging.hidden=entries.length<2;
        turn(0);
        if(!reduce.matches&&!touched&&!result.reused)leaf.animate([
          {opacity:.38,transform:'translateY(15px)'},{opacity:1,transform:'none'}
        ],{duration:390,easing:'ease-out'});
      }else{
        panel.dataset.state='backup';
        const reason=({no_source:'缺少可用原文',budget:'額度不足',network:'連線失敗',unavailable:'Terra 暫停'})[result.status]||'未通過核對';
        mode=reason+' · 館藏精選';
        generation='這次未使用生成題。請在下次搜尋後再試。';
        if(keep)explain(keep);
      }
    });
  }
  forget.addEventListener('click',()=>{
    try{clearInterests()}catch{get('.interest-count').textContent='無法清除，請檢查瀏覽器儲存權限。';return}
    memory.open=false;refresh();get('summary').focus({preventScroll:true});
  });
  document.addEventListener('click',e=>{if(!memory.contains(e.target))memory.open=false});
  memory.addEventListener('keydown',e=>{if(e.key==='Escape'){memory.open=false;get('summary').focus()}});
  for(const btn of paging.querySelectorAll('button'))btn.addEventListener('click',()=>turn(Number(btn.dataset.turn)));
  panel.addEventListener('keydown',e=>{
    if(e.altKey || e.metaKey || e.ctrlKey)return;
    if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
      e.preventDefault();
      turn(e.key==='ArrowLeft'?-1:1);
    }
  });
  let start,swiped=false;
  link.addEventListener('pointerdown',e=>{swiped=false;start=e.pointerType==='touch'?[e.clientX,e.clientY]:null});
  link.addEventListener('pointercancel',()=>{start=null});
  link.addEventListener('pointerup',e=>{
    if(start && Math.abs(e.clientX-start[0])>42 && Math.abs(e.clientY-start[1])<38){
      swiped=true;
      turn(e.clientX<start[0]?1:-1);
    }
    start=null;
  });
  function apply(){
    if(input.readOnly||!entries.length)return;
    touched=true;
    input.value=entries[active][keyword?'terms':'question'];
    input.dispatchEvent(new Event('input',{bubbles:true}));
    input.focus({preventScroll:true});
    input.setSelectionRange(0,0);
    input.scrollTop=0;
    if(input.getBoundingClientRect().top<30 || input.getBoundingClientRect().bottom>innerHeight)
      input.scrollIntoView({block:'center',behavior:reduce.matches?'instant':'smooth'});
    if(!reduce.matches)input.animate([{opacity:.25},{opacity:1}],{duration:210});
  }
  panel.querySelector('.apply-prompt').addEventListener('click',apply);
  link.addEventListener('click',e=>{
    if(!swiped || !e.detail)apply();
    swiped=false;
  });

  subscribe(()=>refresh());
  refresh();
}
const panel=document.querySelector('.catalog');
if(panel)explore(panel);
