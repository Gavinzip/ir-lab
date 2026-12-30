const form = document.querySelector('#ask-form');
const input = form.elements.q;
const message = document.querySelector('#pending');
const initial = message.textContent;
function clearPrevious() {
  if (document.querySelector('#answer,[role=alert]')) document.querySelector('#current-query').hidden = true;
}
document.querySelectorAll('.examples a').forEach(link => link.addEventListener('click', event => {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  input.value = new URL(link.href).searchParams.get('q');
  clearPrevious();
  input.focus();
}));
form.addEventListener('input',clearPrevious);
document.querySelectorAll('form').forEach(target => target.addEventListener('submit', event => {
  if (target.getAttribute('aria-busy') === 'true') return event.preventDefault();
  input.value = input.value.replace(/[\r\n]+/g, ' ');
  target.setAttribute('aria-busy','true');
  message.textContent = ({inspect:'正在檢索本機文件…',ask:'已送出，等待模型回答…',reflect:'已送出，等待策略提案…'})[event.submitter?.value] || '正在處理…';
}));
document.querySelectorAll('.source-jump').forEach(a => a.addEventListener('click', () => {
  document.getElementById(a.hash.slice(1)).open = true;
}));
window.addEventListener('pageshow', () => {
  document.querySelectorAll('form').forEach(target => target.removeAttribute('aria-busy'));
  message.textContent = initial;
});

const target = document.querySelector('[role=alert], #answer');
if (target && !location.hash && performance.getEntriesByType('navigation')[0]?.type === 'navigate') {
  target.tabIndex = -1;
  target.focus({preventScroll:true});
  target.scrollIntoView({block:'start'});
}
