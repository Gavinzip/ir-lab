(() => {
  const all = selector => Array.from(document.querySelectorAll(selector));
  const query = document.querySelector('#query');
  const storage = 'ir-lab.last-search';
  try {
    if (query && document.querySelector('.results')) sessionStorage.setItem(storage, location.pathname + location.search);
    const saved = sessionStorage.getItem(storage);
    if (!query && saved) {
      const url = new URL(saved, location.origin);
      if (url.origin === location.origin && url.pathname === '/')
        all('[data-route=home]').forEach(a => a.href = url.href);
    }
  } catch { /* With browser storage disabled the ordinary home link still works. */ }
  all('[data-query-link]').forEach(link => link.addEventListener('click', () => {
    const url = new URL(link.href);
    if (query.value.trim()) url.searchParams.set('q', query.value);
    else url.searchParams.delete('q');
    link.href = url.href;
  }));
  function setActive(button,active) {
    button.classList.toggle('active',active);
    button.setAttribute('aria-current',String(active));
  }
  function announce(group,description) {
    if (!group) return;
    group.setAttribute('role','group');
    group.setAttribute('aria-label',description);
    let live = group.querySelector('[role=status]');
    if (!live) {
      live = document.createElement('span');
      live.className='sr-only';
      live.setAttribute('role','status');
      group.append(live);
    }
    live.textContent=description;
  }
  function filter(key) {
    all('[data-filter]').forEach(b => setActive(b,b.dataset.filter === key));
    all('.official').forEach(d => d.hidden = key !== 'all' && d.dataset[key] !== '1');
    announce(document.querySelector('[data-filter]')?.parentElement, '顯示 '+all('.official:not([hidden])').length+' 題');
  }
  all('[data-filter]').forEach(b => b.onclick = () => filter(b.dataset.filter));
  filter('all');
  function chart(key) {
    const meters = all('meter[data-right]');
    const max = key === 'cost' ? Math.max(...meters.map(m => Number(m.dataset.cost))) : 120;
    all('[data-chart]').forEach(b => setActive(b,b.dataset.chart === key));
    meters.forEach(m => {
      m.max = max;
      m.value = m.dataset[key];
      m.nextElementSibling.textContent = m.dataset[key];
      m.setAttribute('aria-valuetext', m.dataset[key] + (key === 'cost' ? ' 美元' : ' 題'));
    });
    announce(document.querySelector('[data-chart]')?.parentElement, key==='cost'?'開發集費用，美元':'開發集答對題數');
  }
  all('[data-chart]').forEach(b => b.onclick = () => chart(b.dataset.chart));
  chart('right');
  function openRecord(hash) {
    const d = document.getElementById(hash.slice(1));
    const record = d?.closest('details.official');
    if (!record) return;
    if (record.hidden) filter('all');
    record.open = true;
    d.open = true;
    d.scrollIntoView();
  }
  window.addEventListener('hashchange', () => openRecord(location.hash));
  all('a[href^="#row-"]').forEach(a => a.addEventListener('click', () => openRecord(a.hash)));
  // Keep disclosure and filter state on the entry that the user is leaving.
  const saveView = () => {
    const expanded = all('main details').flatMap((d,i) => d.open ? [i] : []);
    history.replaceState({...history.state,expanded,
      filter: document.querySelector('[data-filter].active')?.dataset.filter,
      chart: document.querySelector('[data-chart].active')?.dataset.chart},'');
  };
  window.addEventListener('pagehide',saveView);
  if (history.state?.expanded) {
    filter(history.state.filter || 'all');
    chart(history.state.chart || 'right');
    all('main details').forEach((d,i) => d.open = history.state.expanded.includes(i));
  }
  openRecord(location.hash);
  document.querySelector('#prompt')?.addEventListener('input', () => {
    all('.outcome,[role=alert]').forEach(el => el.hidden=true);
    all('.chosen').forEach(el => {
      el.classList.remove('chosen');
      el.querySelector('.skill-state').textContent='技能說明';
    });
  });
  all('.lab-width table').forEach(t => {
    const names = [...t.tHead.rows[0].cells].map(c => c.textContent);
    for (const row of t.tBodies[0].rows)
      [...row.cells].forEach((c,i) => c.dataset.heading = names[i]);
  });
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  all('details > summary').forEach(summary => {
    const d = summary.parentElement;
    const panel = d.querySelector(':scope > .panel-body');
    if (!panel) return;
    let anim;
    summary.addEventListener('click', e => {
      if (reduce.matches) return;
      e.preventDefault();
      if (anim) {anim.reverse();return}
      const opening = !d.open;
      d.open = true;
      anim = panel.animate([{opacity:0, height:'0px'}, {opacity:1,height:panel.scrollHeight+'px'}],
        {duration:240, easing:'ease-in-out', direction:opening?'normal':'reverse', fill:'both'});
      anim.onfinish = () => {
        d.open = anim.playbackRate > 0 ? opening : !opening;
        anim.cancel();
        anim = null;
      };
    });
  });
})();

// Deep links into retrieved excerpts must open their parent disclosure first.
(() => {
  const group = document.querySelector('#paired #documents');
  if (!group) return;
  function reveal(hash) {
    const t = document.getElementById(hash.slice(1));
    if (t && group.contains(t)) {
      group.open = true;
      t.scrollIntoView({block:'start'});
    }
  }
  group.closest('#paired').querySelectorAll('a[href^="#cite-"]').forEach(a =>
    a.addEventListener('click', () => reveal(a.hash)));
  window.addEventListener('hashchange', () => reveal(location.hash));
  reveal(location.hash);
})();
