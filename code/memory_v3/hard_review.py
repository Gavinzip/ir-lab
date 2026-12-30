"""Additional offline diagnostics for the complete-evidence challenge."""
from collections import Counter
from itertools import combinations
import csv
import json
import sys
from retrieval_trial.fresh import novelty
from . import hard as h
from .paired_review import compare, contrast


def coverage():
    items=h.cases()
    anchors=h.load(h.DIR/'anchors.json')
    sources=h.load(h.DIR/'evidence.json')
    h.complete(items,sources,anchors)
    out=[]
    for item in items:
        q=item['id']
        for d, phrases in anchors[q].items():
            i=next(i for i,row in enumerate(sources[q]) if row['id']==d)
            rec=sources[q][i]
            for phrase in phrases:
                pos=rec['excerpt'].index(phrase)
                out.append(dict(question=q,kind='distractor' if item['answer']=='拒答' else 'required',
                     document=d,rank=i+1,url=rec['url'],start=pos,end_exclusive=pos+len(phrase),phrase=phrase))
    return out


def stats(rows):
    bank=h.load(h.v3.FROZEN)['bank']
    grades=h.load(h.DIR/'grades.json')
    items=h.cases()
    groups=h.tally(rows,[],grades,items,bank)
    assert groups==h.load(h.DIR/'summary.json')
    pairs=list(compare(rows,grades,bank,items))
    answers={h.blind_id(r):r['result']['text'] for r in rows}
    assert len(pairs)==len(answers)==len(grades)==72
    by_arm={a:[r for r in pairs if r['arm']==a] for a in h.v3.ARMS}
    measures={}
    for a,block in by_arm.items():
        first=block[::2]
        assert len(first)==12 and all(x['request_sha256']==y['request_sha256'] for x,y in zip(first,block[1::2]))
        active=[r for r in first if r['memory']]
        measures[a]=dict(
            used=len(active),appropriate=sum(r['chosen']==r['expected'] for r in active),
            with_skips=sum(r['chosen']==r['expected'] for r in first),
            missed=[r['question'] for r in first if r['chosen']!=r['expected']],
            by_round=[dict(correct=sum(r['correct'] for r in block if r['round']==t),
                    grounded=sum(r['grounded'] or 0 for r in block if r['round']==t)) for t in (1,2)])
    contrasts={b+'_vs_'+a:contrast(by_arm[a],by_arm[b],answers) for a,b in combinations(h.v3.ARMS,2)}
    events=[e for r in rows for e in r['result']['attempts']]
    metrics=dict(arms=measures,contrasts=contrasts,attempts=len(events),
        successful=sum(e['status']=='ok' for e in events),tokens=sum((e['usage'] or {}).get('total',0) for e in events),
        nanousd=sum(e['nanousd'] for e in events),unique_requests=len({r['request'] for r in rows}),
        documents=Counter(sum(bool(d['url']) for d in r['docs']) for r in rows if r['arm']=='off' and r['turn']==1))
    return pairs,metrics


def write_csv(data):
    w=csv.DictWriter(sys.stdout,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(data)


if __name__=='__main__':
    if sys.argv[1:]==['--coverage']:
        write_csv(coverage())
    elif sys.argv[1:]==['--novelty']:
        print(json.dumps(novelty(h.cases()),indent=2))
    else:
        data,metrics=stats(h.audit())
        if sys.argv[1:]==['--csv']:
            write_csv(data)
        else:
            print(json.dumps(metrics,ensure_ascii=False,indent=2))
