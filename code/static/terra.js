import {cacheKey,historyForBrowser,newQuestions} from './interests.js';

export function revisionOf(events){
  return events?.findLast(e=>e.kind==='query')?.revision;
}
function cached(){
  try{return JSON.parse(localStorage.getItem(cacheKey)||'null')}catch{return null}
}
function current(revision){
  return revisionOf(historyForBrowser())===revision;
}
export async function generate(panel,events){
  const revision=revisionOf(events);
  const previous=cached();
  if(previous?.revision===revision)return {...previous,reused:true};
  if(!current(revision))return null;
  // Send only controlled vocabulary and document numbers to the local service.
  // It selects and verifies the actual public passages before calling OpenAI.
  const activity=events.filter(e=>e.pages?.length).slice(-6).map(({kind,words,pages})=>({kind,words,pages}));
  let data;
  try{
    const response=await fetch(panel.dataset.endpoint,{
      method:'POST',body:new URLSearchParams({revision,csrf:panel.dataset.csrf,events:JSON.stringify(activity)})
    });
    if(!response.ok)throw Error('recommend');
    data=await response.json();
  }catch{return {items:[],status:'network'}}
  if(!current(revision))return null;
  const past=previous?.past||[];
  // Anchor every new deck in recent retrieved evidence. A cross-source
  // question can complement that anchor but cannot be the only recommendation.
  const candidates=newQuestions(data.items,events,past);
  const focus=events.findLast(e=>e.kind==='query');
  const primary=candidates.find(x=>x.origin==='history'&&x.source===focus.source&&
    (focus?.pages?.includes(x.page)||events.slice(events.indexOf(focus)).some(e=>e.pages?.includes(x.page))));
  const items=primary?[primary,...candidates.filter(x=>x!==primary)]:[];
  const saved={...data,items,revision,past:[...past,...items.flatMap(x=>[x.sig,x.proof])].slice(-60)};
  try{localStorage.setItem(cacheKey,JSON.stringify(saved))}catch{saved.storageError=true}
  return saved;
}
export function suggested(panel,events){
  const revision=revisionOf(events);
  if(!revision)return Promise.resolve(null);
  const run=()=>generate(panel,events);
  // Share a single charge across tabs, including reloads during generation.
  return navigator.locks?navigator.locks.request('ir-terra-'+revision,run):run();
}
