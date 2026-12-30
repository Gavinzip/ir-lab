import {readFileSync} from 'node:fs';
import {questions} from '../../code/static/questions.js';
import {newQuestions} from '../../code/static/interests.js';
import assert from 'node:assert/strict';
for(const name of ['questions','questions-mobile']){
 const data=JSON.parse(readFileSync(new URL('./capture/'+name+'.json',import.meta.url)));
 assert.equal(data.at(-1)[1],'verified');
 let past=[];
 for(const [t,event] of data){
  if(!event?.generation)continue;
  const {items,model}=event.generation;
  const focus=event.events.findLast(x=>x.kind==='query');
  focus.source=items.find(x=>x.page===focus.pages[0])?.domain==='nmap.org'?'Nmap':'Wireshark';
  assert.equal(model,'gpt-6.1-terra');
  const shown=newQuestions(items,event.events,past);
  assert(shown.length>0)
  for(const item of shown){
    assert(!questions.some(q=>q.title===item.title||q.question===item.question));
    assert(item.rank>=1&&item.rank<=5);
    console.log(t,item.reason,item.page,item.title);
  }
  const next=newQuestions(items,event.events,[...past,...shown.flatMap(q=>[q.sig,q.proof])]);
  assert(!next.some(n=>shown.some(q=>n.title===q.title||n.question===q.question)));
  past.push(...shown.flatMap(q=>[q.sig,q.proof]));
 }
}
