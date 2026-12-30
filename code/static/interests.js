import {questions,sources} from './questions.js';

const ignore=new Set('the from and into with does did when where why which who how what about for are can using according its that this guide'.split(' '));
const tokens=text=>(text.toLowerCase().match(/[a-z0-9]+/g)||[]).filter(t=>t.length>1&&!ignore.has(t));
const normalize=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
const bank=questions.map(q=>({...q,words:tokens(q.question+' '+q.terms)}));
const df=new Map();
for(const item of bank)for(const word of new Set(item.words))df.set(word,(df.get(word)||0)+1);
function vector(words){
  const freqs=new Map();
  for(const t of words)if(df.has(t))freqs.set(t,1+(freqs.get(t)||0));
  let length=0;
  for(const [t,n] of freqs){
    const weight=(1+Math.log(n))*(1+Math.log((1+bank.length)/(1+df.get(t))));
    freqs.set(t,weight);length+=weight*weight;
  }
  for(const [word,weight] of freqs)freqs.set(word,weight/Math.sqrt(length));
  return freqs;
}
function cosine(a,b){
  let score=0;
  for(const [word,w] of a)score+=w*(b.get(word)||0);
  return score;
}
for(const item of bank)item.vector=vector(item.words);
const names=Object.keys(sources);
function publisher(url){
  if(!url)return;
  const host=new URL(url).hostname;
  return names.find(name=>host===sources[name][0]||host.endsWith('.'+sources[name][0]));
}
export function signal(kind,text,url,pages=[]){
  const words=tokens(text).filter(w=>df.has(w)).slice(0,40).sort();
  const named=names.find(name=>words.includes(name.toLowerCase().split(' ')[0]));
  // A question may use a product name (Zenmap) instead of the publisher.
  // Match the catalog before inferring a source from the top retrieval.
  const normalized=normalize(text);
  const match=kind==='query'&&bank.find(q=>[q.question,q.terms].some(value=>normalized===normalize(value)));
  const source=kind==='read'?publisher(url):match?.source||named||publisher(url);
  if(!source)return;
  // Keep only catalog vocabulary and a matched prompt label, no raw query or URL.
  const entry={kind,source,words,seen:match?.title,pages};
  if(kind==='query'){
    entry.revision=Array.from(crypto.getRandomValues(new Uint8Array(16)),b=>b.toString(16).padStart(2,'0')).join('');
    entry.signature=signature(text);
  }
  return entry;
}

export function recommend(events){
  const history=events.slice(-30).reverse().map((e,i)=>({
    ...e,vector:vector(e.words),weight:(e.kind==='read'?0.85:1)*Math.pow(.62,i)
  }));
  const asked=new Set(history.map(e=>e.seen));
  const ranked=[];
  for(const item of bank){
    if(asked.has(item.title))continue;
    let score=0,best=0,reason='館藏精選';
    for(const e of history){
      const similar=cosine(e.vector,item.vector);
      const same=e.source===item.source;
      const gain=e.weight*((same ? .68 : 0)+1.1*similar);
      score+=gain;
      if(gain>best && (same||similar>.18)){
        best=gain;
        reason=same?(e.kind==='read'?'因為你讀過':'因為你搜過')+' · '+e.source:'相關主題 · '+e.source;
      }
    }
    if(history.length&&!best)reason='探索其他主題';
    ranked.push({...item,score,reason});
  }
  ranked.sort((a,b)=>b.score-a.score);
  // One cover per source first. Reserve only one extra slot for a follow-up.
  const unique=[...new Set(ranked.map(q=>q.source))].map(s=>ranked.find(q=>q.source===s));
  const follow=ranked.find(q=>q.source===unique[0]?.source&&q!==unique[0]&&q.score>0);
  if(follow)unique.splice(Math.min(2,unique.length),0,follow);
  return unique;
}

const key='ir:interests:v1';
export function historyForBrowser(){
  try{
    const history=JSON.parse(localStorage.getItem(key)||'[]');
    if(Array.isArray(history))return history.filter(e=>e&&names.includes(e.source)&&
      ['read','query'].includes(e.kind)&&Array.isArray(e.words)).slice(-30);
  }catch{}
  return null;
}
export function remember(entry){
  if(!entry)return;
  const history=historyForBrowser();
  if(!history)return;
  try{localStorage.setItem(key,JSON.stringify([...history.slice(-29),entry]));}catch{
    document.querySelector('#pending')?.append(' 此瀏覽器無法儲存探索紀錄。');
  }
}
export const cacheKey='ir:explore:terra:v1';
export function clearInterests(){localStorage.removeItem(key);localStorage.removeItem(cacheKey)}
export function subscribe(refresh){
  window.addEventListener('storage',e=>{if(e.key===key||e.key===null)refresh()});
  window.addEventListener('pageshow',e=>{if(e.persisted)refresh()});
}

// Compare unordered token fingerprints locally. A signature never leaves this browser.
function signature(text){
  const ids=tokens(text).map(s=>{
    let n=0;
    for(const c of s)n=(n*31+c.charCodeAt(0))>>>0;
    return n;
  });
  return [...new Set(ids)].sort((a,b)=>a-b).slice(0,40);
}
function similar(a,b){
  const overlap=a.filter(n=>b.includes(n)).length;
  return overlap>0 && overlap/(a.length+b.length-overlap)>=.65;
}
export function newQuestions(items,history,previous=[]){
  const known=[...bank.map(q=>signature(q.question)),...history.map(e=>e.signature).filter(Array.isArray),...previous];
  const latest=history.findLast(e=>e.kind==='query');
  const focus=latest?.source;
  const recent=history.slice(-6).reverse();
  const score=item=>recent.reduce((sum,e,index)=>{
    const rank=(e.pages||[]).indexOf(item.page);
    const overlap=cosine(vector(e.words),vector(tokens(item.question+' '+item.quote)));
    const same=sources[e.source]?.[0]===item.domain;
    const relevance=(rank<0?0:3/(rank+1))+(same?1:0)+overlap;
    return sum+Math.pow(.62,index)*relevance;
  },0);
  const picked=[];
  for(const item of [...items].sort((a,b)=>score(b)-score(a))){
    const source=names.find(name=>sources[name][0]===item.domain);
    const sig=signature(item.question);
    if(!source||!item.href.startsWith('/documents/'+item.page+'?')||known.some(s=>similar(s,sig))||[...bank,...picked].some(x=>x.title===item.title))continue;
    const proof=signature(item.quote);
    if(known.some(s=>similar(s,proof))||picked.filter(x=>x.source===source).length>=2)continue;
    known.push(sig,proof);
    const reason=source!==focus?'Terra 跨域':item.origin==='related'?'Terra 延伸':'Terra 新題';
    picked.push({...item,source,sig,proof,terms:item.question,reason});
  }
  return picked;
}
