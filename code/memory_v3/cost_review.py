"""Offline, model-blind grade reconciliation and same-question cost comparisons."""
import csv
import json
import re
import sys
from collections import Counter
from . import cost_trial as trial
from .paired_review import contrast
from .score import blind_id

DIR=trial.DIR
load=trial.load
TRAIN=load(trial.h.v3.DIR/'summary.json')['training']['nanousd']


def detail(rows,grades):
    items={x['id']:x for x in trial.h.cases()}
    assert len(grades)==len(rows)==192 and set(grades)=={blind_id(r) for r in rows}
    by_text={}
    for r in sorted(rows,key=lambda r:(r['family'],r['arm'],r['q'],r['turn'])):
        b=blind_id(r)
        g=grades[b]
        c,h=g['correct'],g['grounded']
        item=items[r['q']]
        ans=r['result']
        text=ans['text']
        assert c in (0,1) and g['note'].strip()
        assert by_text.setdefault((r['q'],text),(c,h))==(c,h)
        if item['answer']=='拒答':
            assert h is None and c==int(r['status']=='abstain')
        else:
            assert h in (0,1) and (not h or (c and r['status']=='valid'))
            assert not c or r['status']!='abstain'
        spans=re.split(r'(?<=[.!?])\s+(?=[A-Z“])',text.strip())
        direct=int(r['status']=='valid' and all(re.search(r'\[D[0-9]{3}\]',s) for s in spans))
        fees=sum(e['nanousd'] for e in ans['attempts'])
        a,_,o=trial.PRICES[r['model']]
        normal=sum((e['usage'] or {}).get('input',0)*a+(e['usage'] or {}).get('output',0)*o for e in ans['attempts'])
        u=Counter()
        for e in ans['attempts']:
            u.update(e['usage'] or {})
        yield dict(model=r['family'],arm=r['arm'],question=r['q'],round=r['turn'],id=b,
            request_sha256=r['request'],memory=r['memory'],skill=r['skill'],status=r['status'],
            cited=' '.join(r['refs']),correct=c,grounded=h,each_id=direct if h is not None else None,
            note=g['note'],tokens=u['total'],input=u['input'],cached=u['cached'],output=u['output'],
            reasoning=u['reasoning'],nanousd=fees,no_cache_nanousd=normal,ms=ans['ms'])


def totals(block):
    scored=[r for r in block if r['grounded'] is not None]
    return dict(correct=sum(r['correct'] for r in block),grounded=sum(r['grounded'] for r in scored),
        refusal_ok=sum(r['correct'] for r in block if r['grounded'] is None),
        refused_answerable=sum(r['status']=='abstain' for r in scored),
        invalid=sum(r['status']=='invalid' for r in block),each_id=sum(r['each_id'] for r in scored))


def measure(block):
    assert len(block)==24
    o=totals(block)
    o['rounds']=[totals([r for r in block if r['round']==t]) for t in (1,2)]
    for k in ('input','cached','output','reasoning','tokens','nanousd','no_cache_nanousd'):
        o[k]=sum(r[k] for r in block)
    o['added']=sum(bool(r['memory']) for r in block)
    o['first_24_usd']=(o['nanousd']+(TRAIN if block[0]['arm']=='hybrid' else 0))/1e9
    o['usd_per_1000']=round(o['nanousd']/24/1e6,8)
    o['usd_per_grounded']=round(sum(r['nanousd'] for r in block if r['grounded'] is not None)
                                  /1e9/o['grounded'],10) if o['grounded'] else None
    return o


def report(rows,grades):
    pairs=list(detail(rows,grades))
    texts={blind_id(r):r['result']['text'] for r in rows}
    arms={m+'_'+a:[r for r in pairs if r['model']==m and r['arm']==a] for m in trial.MODELS for a in trial.ARMS}
    results={k:measure(v) for k,v in arms.items()}
    ref=results['astra_off']
    comparisons={}
    for m in trial.MODELS:
        off,on=arms[m+'_off'],arms[m+'_hybrid']
        within=contrast(off,on,texts)
        wins=within['changed_scores'].get('grounded_win',[])
        repeats=[q['id'] for q in trial.h.cases() if all(q['id']+'_'+str(t) in wins for t in (1,2))]
        def meets(x):
            return all(x[k]>=ref[k] for k in ('correct','grounded','refusal_ok'))
        a,b=results[m+'_off'],results[m+'_hybrid']
        stable=(not meets(a) and meets(b) and bool(repeats) and
                all(y['grounded']>x['grounded'] and y['correct']>=x['correct'] and y['refusal_ok']>=x['refusal_ok']
                    for x,y in zip(a['rounds'],b['rounds'])))
        comparisons[m]=dict(on_vs_off=within,on_vs_astra_off=contrast(arms['astra_off'],on,texts),
            off_reached=meets(a),on_reached=meets(b),repeated_grounded_wins=repeats,stable_catchup=stable,
            savings_percent=round(100*(1-b['nanousd']/ref['nanousd']),3),
            no_cache_savings_percent=round(100*(1-b['no_cache_nanousd']/ref['no_cache_nanousd']),3))
    events=[e for r in rows for e in r['result']['attempts']]
    return pairs,dict(models=trial.MODELS,setup_nanousd=TRAIN,arms=results,comparisons=comparisons,
        attempts=len(events),successful=sum(e['status']=='ok' for e in events),
        tokens=sum(r['tokens'] for r in pairs),nanousd=sum(r['nanousd'] for r in pairs))


if __name__=='__main__':
    pairs,stats=report(trial.audit(),load(DIR/'grades.json'))
    if sys.argv[1:]==['--csv']:
        w=csv.DictWriter(sys.stdout,fieldnames=list(pairs[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(pairs)
    else:
        print(json.dumps(stats,ensure_ascii=False,indent=2))
