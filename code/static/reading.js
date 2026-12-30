// History keeps the original POST in place. Only follow trusted local document links.
(() => {
  const dialog=document.querySelector('#reader');
  const content=dialog.querySelector('.reader-content');
  const title=dialog.querySelector('b');
  let loading;
  function select(scope,id) {
    const mark=scope.querySelector('#'+id);
    if(!mark)return;
    scope.querySelectorAll('mark').forEach(m=>m.classList.toggle('picked',m===mark));
    scope.querySelectorAll('.turner a').forEach(a=>a.setAttribute('aria-current',String(a.hash==='#'+id)));
    mark.scrollIntoView({block:'center',behavior:'instant'});
  }
  function read(opened=false){
    loading?.abort();
    if(!history.state?.reading){
      dialog.close();
      return;
    }
    const href=location.href;
    const origin=[...document.querySelectorAll('a[data-read]')].find(a=>a.href===href);
    if(!origin)return;
    const paper=origin.closest('[data-paper]');
    if(paper)dialog.dataset.paper=paper.dataset.paper;
    else delete dialog.dataset.paper;
    title.textContent='核對原文';
    content.textContent='讀取索引中…';
    if(!dialog.open)dialog.showModal();
    loading=new AbortController();
    const {signal}=loading;
    fetch(href,{signal}).then(async res=>{
      if(!res.ok)throw Error();
      const doc=new DOMParser().parseFromString(await res.text(),'text/html');
      if(signal.aborted)return;
      title.textContent='D'+location.pathname.split('/').pop().padStart(3,'0')+'　'+doc.querySelector('article h1').textContent;
      const source=doc.querySelector('.source-url a');
      content.replaceChildren(doc.querySelector('.folio'));
      if(source){source.target='_blank'; content.append(source)}
      content.scrollTop=0;
      select(content,'passage');
      if(opened && source)document.dispatchEvent(new CustomEvent('ir:read',{
        detail:{title:doc.querySelector('article h1').textContent,url:source.href}
      }));
    }).catch(()=>{if(!signal.aborted)content.textContent='索引讀取失敗，請關閉後再試。'});
  }
  document.addEventListener('click',e=>{
    if(e.metaKey||e.ctrlKey||e.altKey||e.shiftKey||e.button)return;
    const link=e.target.closest('a');
    if(link?.matches('a[data-read]') && link.origin===location.origin){
      e.preventDefault();
      history.pushState({reading:true},'',link.href);
      read(true);
    }else if(link?.matches('.turner a')){
      e.preventDefault();
      select(link.closest('.folio'),link.hash.slice(1));
    }
  });
  window.addEventListener('popstate',()=>read());
  dialog.querySelector('button').onclick=()=>history.back();
  dialog.oncancel=e=>{e.preventDefault();history.back()};
  if(document.querySelector('main .folio')&&/^#passage[1-6]?$/.test(location.hash))
    window.addEventListener('load',()=>select(document.querySelector('main .folio'),location.hash.slice(1)));
  for(const trail of document.querySelectorAll('.trail')){
    const tracks=trail.querySelector('.tracks');
    const panel=document.createElement('div');
    panel.setAttribute('aria-live','polite');
    panel.className='explain';
    const buttons=[...tracks.children].map((d,i)=>{
      const b=document.createElement('button');
      b.type='button';
      b.className=d.className;
      b.append(...d.querySelector('summary').childNodes);
      b.onclick=(event)=>{
        if(event.isTrusted)b.focus({preventScroll:true});
        for(const other of buttons)other.setAttribute('aria-pressed',String(other===b));
        panel.textContent=d.querySelector('.explain').textContent;
        panel.className='explain s'+(i+1);
        if(!matchMedia('(prefers-reduced-motion: reduce)').matches)
          panel.animate([{opacity:.4,transform:'translateY(4px)'},{opacity:1,transform:'none'}],{duration:185});
      };
      return b;
    });
    tracks.addEventListener('keydown',e=>{
      if(!['ArrowLeft','ArrowRight','Home','End'].includes(e.key))return;
      e.preventDefault();
      const n=buttons.length, index=buttons.indexOf(e.target);
      const next=e.key==='Home'?0:e.key==='End'?n-1:(index+(e.key==='ArrowLeft'?-1:1)+n)%n;
      buttons[next].focus();buttons[next].click();
    });
    tracks.replaceChildren(...buttons);
    trail.append(panel);
    buttons[0].click();
  }
})();
