import assert from 'node:assert/strict';
import {signal,recommend} from '../../code/static/interests.js';
import {questions} from '../../code/static/questions.js';
const kali=signal('query','Kali Docs WSL');
const packet=signal('query','Wireshark packet diagram');
const status=signal('query','Wireshark statusbar');
for(const events of [[kali,packet],[packet,kali],[status],[packet]]){
  const deck=recommend(events);
  console.log(events.map(x=>x.source),deck[0].title);
  assert.equal(deck[0].source,events.at(-1).source);
  assert.equal(new Set(deck.map(q=>q.source)).size,7);
}
assert.notEqual(recommend([packet])[0].title,recommend([status])[0].title);
for(const q of questions){
  const e=signal('query',q.question);
  assert.equal(e.source,q.source);
  assert.equal(signal('query',q.terms).source,q.source);
  assert.equal(e.seen,q.title);
  assert(!recommend([e]).some(x=>x.title===q.title));
}
console.log('PASS order, similarity, diversity and exact repeat exclusion');
