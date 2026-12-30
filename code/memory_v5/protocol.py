"""Only recorded Terra responses. Validation and evaluation share a blind grading protocol."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import json
import re
from threading import Lock
from study.agent import assemble,validate_answer
from study.journal import request_hash,RecordedClient
from study.memory import atomic
from study.provider import PRICES
from memory_v4.protocol import JUDGE,grade,inputs as frozen_input
from memory_v3.trial import load,digest
from .bank import MODEL,DIR,coverage,FROZEN,family
from memory_v4.learning import diagnose
from .retrieval import excerpts


class Journal:
    def __init__(self,provider=None):
        self.client=RecordedClient(DIR,provider) if provider else None
        self.ids={}
        self.lock=Lock()
        self.version=None

    def __call__(self,key,mode,system,user):
        fp=request_hash(MODEL,system,user)
        file=DIR/'calls'/(key+'-'+mode+'.json')
        with self.lock:
            if file.name in self.ids:
                raise ValueError('duplicate request name '+key)
            self.ids[file.name]=fp
        if self.client:
            self.client.complete(system,user,key,mode)
        obj=load(file)
        v=obj['result']
        assert fp==obj['request']==v['request'] and v['finished']
        assert re.fullmatch(re.escape(MODEL)+r'(-\d{4}-\d{2}-\d{2})?',v['model'])
        with self.lock:
            self.version=self.version or load(DIR/'calls/resolved-model.json')['model']
            assert self.version==v['model']
        a,b,c=PRICES[MODEL]
        for e in v['attempts']:
            assert e['label']=='curve_v5' and not e['held']
            if e['usage']:
                u=e['usage']
                assert u['total']==u['input']+u['output']
                assert e['nanousd']==a*(u['input']-u['cached'])+b*u['cached']+c*u['output']
        assert v['attempts'][-1]['status']=='ok'
        return v


@lru_cache(maxsize=1024)
def base(qid,q,policy):
    docs=excerpts(q,policy)
    system,user,info=assemble(qid,q,'M2',docs)
    return docs,system,json.loads(user),info['skill']


def inputs(i,arm,state):
    q=i['question']
    f=family(q)
    if arm=='B':
        docs,sys,user,meta=frozen_input(i,'D',FROZEN)
        return docs,sys,user,dict(meta,family=f)
    policy={'A':'original','C':'titles','D':state['policy'][f]}[arm]
    docs,sys,request,skill=base(i['id'],q,policy)
    chosen=state['bank'].get(f) if arm=='D' else None
    data=request.copy()
    if chosen:
        data['lesson']=chosen['lesson']
    user=json.dumps(data,ensure_ascii=False,separators=(',',':'))
    return docs,sys,user,dict(skill=skill,policy=policy,family=f,memory=chosen['id'] if chosen else '',
                             request=request_hash(MODEL,sys,user))


def answer(job,call):
    key,item,arm,state=job
    docs,sys,user,meta=inputs(item,arm,state)
    res=call(key,'M3',sys,user)
    text=res['text']
    status,cited=validate_answer(text,docs,'M3')
    row=dict(key=key,id=item['id'],arm=arm,question=item['question'],answer=text,status=status,
             cited=cited,coverage=coverage(item,docs),evidence=digest(docs),**meta)
    if not item['anchors'] or status=='abstain':
        correct=int(not item['anchors'] and status=='abstain')
        row.update(correct=correct,grounded=None if not item['anchors'] else 0,
                   note='Correct refusal' if correct else 'Missing answer' if item['anchors'] else 'Required refusal',judge='')
    return row


def grade_payload(r):
    docs=excerpts(r['question'],r['policy'])
    assert digest(docs)==r['evidence']
    data=dict(question=r['question'],answer=r['answer'],documents=docs)
    return json.dumps(data,ensure_ascii=False,separators=(',',':'))


class Runner:
    def __init__(self,call):
        self.call=call
        self.grades={}
        self.items={}
        self.docs={}
        self.rows=[]

    def batch(self,jobs):
        if not jobs:
            return []
        # Resolve local index data once before dispatch. One storage location per logical answer.
        for key,item,arm,state in jobs:
            self.items[item['id']]=item
            inputs(item,arm,state)
        def parallel(fn,seq):
            if not self.call.client:
                return [fn(j,self.call) for j in seq]
            with ThreadPoolExecutor(max_workers=10) as pool:
                return list(pool.map(lambda j:fn(j,self.call),seq))
        rows=parallel(answer,jobs)
        pending={}
        for r in rows:
            self.docs[r['evidence']]=excerpts(r['question'],r['policy'])
            if 'correct' not in r:
                payload=grade_payload(r)
                r['judge']='judge_'+digest(payload)[:28]
                if r['judge'] not in self.grades:
                    pending[r['judge']]=payload
        self.grades.update(zip(pending,parallel(grade,list(pending.items())),strict=True))
        for r in rows:
            if r['judge']:
                g=self.grades[r['judge']]
                r.update(correct=int(g['correct']),grounded=int(g['correct'] and g['supported'] and r['status']=='valid'),
                         note=g['note'])
            r['cause']=diagnose(r,self.items[r['id']])
        self.rows.extend(rows)
        return rows
