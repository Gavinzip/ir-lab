// Native disclosure and radio buttons keep selection and submission usable offline.
for (const box of document.querySelectorAll('.picker')) {
  const trigger=box.querySelector('summary');
  const panel=box.querySelector('.choices');
  function close(restore=false) {
    box.open=false;
    if (restore) trigger.focus({preventScroll:true});
  }
  function position(){
    if(!box.open)return;
    const r=trigger.getBoundingClientRect();
    box.classList.toggle('end',r.left+panel.offsetWidth>innerWidth-12);
    box.classList.toggle('above',r.bottom+panel.offsetHeight+22>innerHeight && r.top>panel.offsetHeight+16);
  }
  box.addEventListener('toggle',()=>{
    if(box.open){
      for (const other of document.querySelectorAll('.picker[open]')) if(other!==box)other.open=false;
      position();
    }
  });
  box.addEventListener('keydown',e=>{
    if(e.key==='Escape'&&box.open){e.preventDefault();close(true)}
    else if(e.target===trigger && ['ArrowDown','ArrowUp'].includes(e.key)){
      e.preventDefault();box.open=true;position();box.querySelector('input:checked').focus();
    } else if(e.key==='Enter'&&e.target.matches('input')){
      e.preventDefault();close(true);
    }
  });
  // Arrow keys change the selected radio without dismissing its group.
  let navigating=false;
  panel.addEventListener('keydown',e=>{navigating=e.key.startsWith('Arrow')});
  panel.addEventListener('keyup',()=>{navigating=false});
  panel.addEventListener('pointerdown',()=>{navigating=false});
  panel.addEventListener('click',e=>{
    if(e.target.matches('input')&&!navigating)close(true);
  });
  box.addEventListener('focusout',e=>{
    if(e.relatedTarget && !box.contains(e.relatedTarget))close();
  });
  document.addEventListener('pointerdown',e=>{if(!box.contains(e.target))close()});
  window.addEventListener('resize',position);
}
