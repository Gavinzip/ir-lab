// A source catalog and the live top ten use the same index and the same document IDs.
(() => {
  const root=document.querySelector('.catalog');
  root.classList.add('enhanced');
  const files=[...root.querySelectorAll('.file')];
  const drawers=[...root.querySelectorAll('.drawer')];
  const input=document.querySelector('#query');
  const mode=document.querySelector('#search-mode');
  const pulse=document.querySelector('#pulse');
  const layouts=root.querySelector('.layouts');
  const viewKey='ir-lab.source-view', returnKey='ir-lab.source-return';
  const modeValue=()=>mode.querySelector('input:checked').value;
  const entries=drawers.map(d=>[...d.querySelectorAll('li')].map(li=>({
    li,id:Number(li.dataset.id),title:li.textContent.trim().toLowerCase()
  })));
  let hits=[], timer, pending, positions={};
  const live=document.querySelector('#preview-path');
  function layout(value){
    root.dataset.layout=value==='list'?'list':'stack';
    for (const b of layouts.children)b.setAttribute('aria-pressed',String(b.dataset.layout===root.dataset.layout));
  }
  layouts.hidden=false;
  let saved;
  try{saved=sessionStorage.getItem(viewKey)}catch{}
  layout(saved);
  for(const b of layouts.children)b.onclick=()=>{
    layout(b.dataset.layout);
    try{sessionStorage.setItem(viewKey,b.dataset.layout)}catch{}
  };
  let active=-1, returning;
  function refresh(i){
    const d=drawers[i], query=d.querySelector('input').value.trim().toLowerCase();
    let count=0;
    const list=d.querySelector('ol');
    const rankOf=id=>hits.includes(id)?hits.indexOf(id):hits.length;
    const order=entries[i].slice().sort((a,b)=>rankOf(a.id)-rankOf(b.id));
    for(const [position,{li,id,title}] of order.entries()){
      const rank=hits.indexOf(id);
      li.hidden=!!query&&!title.includes(query);
      if(!li.hidden)count++;
      li.classList.toggle('recommended',rank>=0);
      const link=li.firstElementChild;
      if(rank>=0 || link.dataset.rank){
        const url=new URL(link.href);
        if(rank>=0 && positions[id]){
          url.searchParams.set('find',positions[id]);url.hash='passage';
        }else{url.searchParams.delete('find');url.hash=''}
        link.href=url.href;
      }
      if(rank>=0)link.dataset.rank=rank+1;
      else delete link.dataset.rank;
      if(list.children[position]!==li)list.insertBefore(li,list.children[position]);
    }
    d.querySelector('output').textContent=count?count+' 頁':'無相符標題';
    list.scrollTop=returning?.scroll||0;
  }
  function openSource(){
    const i=drawers.findIndex(d=>location.hash==='#'+d.id);
    drawers.forEach((drawer,j)=>drawer.classList.toggle('open',i===j));
    root.querySelector('.files').inert=i>=0;
    root.querySelector('.catalog-tools').inert=i>=0;
    if(i>=0){
      refresh(i);
      drawers[i].focus({preventScroll:true});
    } else if(active>=0){
      files[active].focus({preventScroll:true});
    }
    active=i;
    if(active>=0) pulse.textContent='';
    else announce();
  }
  function changeHash(hash){
    returning=null;
    history.pushState(null,'',hash);
    openSource();
    if(root.getBoundingClientRect().bottom>innerHeight||root.getBoundingClientRect().top<0)root.scrollIntoView({block:'nearest'});
  }
  root.addEventListener('click',e=>{
    const link=e.target.closest('a[href^="#"]');
    if(!link||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    e.preventDefault();changeHash(link.hash);
  });
  drawers.forEach((d,i)=>{
    d.querySelector('.local-filter').hidden=false;
    d.querySelector('input').oninput=()=>{returning=null;refresh(i)};
    d.querySelector('ol').addEventListener('click',e=>{
      if(!e.target.closest('a'))return;
      const state={hash:location.hash,query:input.value,mode:modeValue(),
        filter:d.querySelector('input').value,scroll:d.querySelector('ol').scrollTop};
      history.replaceState({source:state},'',location.href);
      try{sessionStorage.setItem(returnKey,JSON.stringify(state))}catch{}
    });
    d.onkeydown=e=>{
      if(e.key==='Escape'){
        e.preventDefault();
        if(d.querySelector('input').value){d.querySelector('input').value='';refresh(i)}
        else changeHash('#sources');
      }
    };
  });
  window.addEventListener('hashchange',openSource);
  function reflect(){
    files.forEach((file,i)=>{
      const count=entries[i].filter(doc=>hits.includes(doc.id)).length;
      file.classList.toggle('match',count>0);
      file.querySelector('.total').textContent=count?count+' 筆命中':file.dataset.count+' 頁';
    });
    root.classList.toggle('has-hits',hits.length>0);
    if(active>=0)refresh(active);
  }
  function announce(){
    if(active>=0||!hits.length)return;
    pulse.textContent='前 '+hits.length+' 筆來自 '+root.querySelectorAll('.match').length+' 個來源，點選站名查看排名。';
  }
  function preview(){
    clearTimeout(timer);
    pending?.abort();
    pulse.textContent='';hits=[];positions={};live.hidden=true;reflect();
    const q=input.value.trim();
    if(!q||modeValue()!=='baseline')return;
    timer=setTimeout(async()=>{
      live.hidden=false;
      live.textContent='正在查詢本機索引…';
      const control=pending=new AbortController();
      try{
        const response=await fetch('/preview?'+new URLSearchParams({q}),{signal:control.signal});
        if(!response.ok)throw Error();
        const result=await response.json();
        if(control.signal.aborted)return;
        hits=result.hits;positions=result.positions;reflect();returning=null;
        const count=root.querySelectorAll('.match').length;
        live.replaceChildren();
        for(const label of [result.terms.length+' 個查詢詞','TF-IDF',hits.length+' 筆結果',count+' 個來源']){
          const stage=document.createElement('span');
          stage.textContent=label;live.append(stage);
        }
        if(hits.length)announce();
        else pulse.textContent='沒有命中，請試試英文關鍵字。';
      }catch(e){if(!control.signal.aborted){live.hidden=true;pulse.textContent='即時預覽暫時無法使用，請按搜尋查看結果。'}}
    },210);
  }
  input.addEventListener('input',()=>{returning=null;preview()});
  mode.addEventListener('change',preview);
  window.addEventListener('pageshow',()=>{
    let state=history.state?.source;
    try{
      if(!state && location.search==='?mode=baseline')state=JSON.parse(sessionStorage.getItem(returnKey));
      sessionStorage.removeItem(returnKey);
    }catch{}
    const d=drawers.find(el=>'#'+el.id===location.hash);
    if(d&&state?.hash===location.hash){
      returning=state;
      input.value=state.query;
      d.querySelector('input').value=state.filter;
      for(const r of mode.querySelectorAll('input'))r.checked=r.value===state.mode;
      history.replaceState(null,'',location.href);
    }
    openSource();preview();
  });
})();
