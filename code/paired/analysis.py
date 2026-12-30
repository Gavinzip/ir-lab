"""Offline selector and generation checks. No inference for unobserved prompts."""
import json
from collections import Counter
from .experiment import DIR, POLICIES, ROOT, load, audit, cases, manifest, prepare, library
from .selector import choose, classify
from study.evidence import retrieve
from study.agent import assemble
from study.journal import request_hash
from .experiment import MODEL

def selection():
    report={}
    for policy in POLICIES:
        counts=Counter()
        rows=[]
        for item in cases():
            chosen,signals=choose(item['question'],library(),policy)
            target=item['target']
            got=classify(chosen) if chosen else 'none'
            counts['selected']+=bool(chosen)
            counts['applicable']+=bool(chosen and target==got)
            counts['missed']+=target!='none' and got!=target
            counts['wrong']+=bool(chosen and target!=got)
            counts['exact']+=got==target
            rows.append(dict(id=item['id'],target=target,got=got,signals=signals))
        report[policy]=dict(counts=dict(counts),rows=rows)
    return report

def official_replay():
    # Only the original A01 may be used with the held-out set.
    original=library()[:1]
    rows=[]
    for path in sorted((ROOT/'runs/official').glob('H0?.json')):
        r=load(path)
        choice,_=choose(r['question'],original,'context')
        a,b=(r['answers'][m] for m in ['M2','M3'])
        assert (choose(r['question'],original,'legacy')[0] if r['docs'] else None)==b['lesson']
        assert a['documents']==b['documents'] and a['skill']==b['skill']
        for method,answer,lessons in [('M2',a,[]),('M3',b,original)]:
            system,payload,_=assemble(r['id'],r['question'],method,r['docs'],lessons)
            assert request_hash(MODEL,system,payload)==answer['request']
        rows.append(dict(id=r['id'],same_input=a['request']==b['request'],
                         input_delta=b['usage']['input']-a['usage']['input'],
                         output_delta=b['usage']['output']-a['usage']['output'],original=bool(b['lesson']),context=bool(choice),
                         same_text=a['text']==b['text'],extra=b['usage']['total']-a['usage']['total'],
                         applicable=r['evaluation']['scores']['M3']['relevant']))
    return rows

def historical_coverage():
    """Exploratory only. These sets have no gold labels for this strategy pair."""
    from study.dataset import questions
    result={}
    for split in ('dev','independent'):
        rows=questions(split)
        counts={policy:[] for policy in POLICIES}
        for row in rows:
            q=row['question']
            if not retrieve(q,'v1'):
                continue
            for policy in POLICIES:
                lesson,cues=choose(q,library(),policy)
                if lesson:
                    counts[policy].append(dict(id=row['id'],source=lesson['source'],signals=cues))
        result[split]=dict(total=len(rows),hits=counts)
    return result

def scores():
    assert manifest()==load(DIR/'locked.json')
    out=dict(selection=selection(),held=official_replay(),exploratory=historical_coverage())
    observed=audit(True)
    out['observed']=len(observed)
    if len(observed)!=72 or not (DIR/'grades.json').exists():
        return out
    grades=load(DIR/'grades.json')
    assert set(grades)=={r['key'] for r in observed}
    answers={r['key']:r for r in observed}
    stats={}
    for policy in POLICIES:
        c=Counter()
        for item in cases():
            q=item['id']
            pair=[]
            for rep in (1,2):
                key=f'{q}_{rep}_{policy}'
                r=answers[key]
                g=grades[key]
                assert g['note'].strip() and g['correct'] in (0,1)
                if item['answer']=='拒答':
                    assert g['grounded'] is None and g['correct']==int(r['status']=='abstain')
                else:
                    assert g['grounded'] in (0,1)
                    assert not g['grounded'] or (g['correct'] and r['status']=='valid')
                    pair.append(g['grounded'])
                    ref=f'{q}_{rep}_off'
                    delta=g['grounded']-grades[ref]['grounded']
                    c[('tie','up','down')[delta]]+=1
                    if delta and r['request']==answers[ref]['request']: c['same_input_change']+=1
                c['correct']+=g['correct']
                c['grounded']+=g['grounded'] or 0
                c['abstain']+=r['status']=='abstain'
                c['tokens']+=sum(a['usage']['total'] for a in r['attempts'] if a['usage'])
                c['nanousd']+=sum(a['nanousd'] for a in r['attempts'])
                c['attempts']+=len(r['attempts'])
            c['both']+=pair==[1,1]
        stats[policy]={k:c[k] for k in ('correct','grounded','both','abstain','tokens','nanousd','up','tie','down','same_input_change','attempts')}
    out['answers']=stats
    return out

if __name__=='__main__':
    assert __debug__
    print(json.dumps(scores(),ensure_ascii=False,indent=2))
