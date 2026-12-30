"""Offline only. Link blinded reviews, immutable checkpoint decisions and paired outcomes."""
from collections import Counter,defaultdict
import csv
import io
import json
import sys
from .trial import datasets,load,DIR,STEPS,commit,digest,verify


from memory_v4.report import csvtext,compare,totals

def build():
    data=verify()
    items={x['id']:x for x in sum(data.values(),[])}
    observations=load(DIR/'episodes.json')
    docs=load(DIR/'sources.json')
    requests=load(DIR/'requests.json')
    payments={}
    expenses=defaultdict(Counter)
    events=[]
    for file,fp in requests.items():
        rec=load(DIR/'calls'/file)
        assert rec['request']==fp
        group=file.split('_')[0].rstrip('0123456789')
        stats=Counter(calls=1)
        for attempt in rec['result']['attempts']:
            events.append(attempt)
            stats.update(attempts=1,failures=int(attempt['status']!='ok'),nanousd=attempt['nanousd'])
            stats.update(attempt['usage'] or {})
        payments[file]=stats
        expenses[group].update(stats)
    assert len(events)==len({e['id'] for e in events})
    cost=sum(expenses.values(),Counter())
    for k in ('calls','attempts','failures','nanousd','total'):
        cost[k]=sum(s[k] for s in expenses.values())
    partitions=defaultdict(list)
    blind=[]
    matrix=[]
    for r in observations:
        k=r['key']
        p=payments[k+'-M3.json']
        code=digest([k,r['answer'],r['request']])[:16]
        i=items[r['id']]
        source=docs[r['evidence']]
        blind.append(dict(code=code,question=i['question'],reference=i['reference'],response=r['answer'],
            evidence='\n'.join(d['id']+' '+d['title']+' '+d['url']+' '+d['excerpt'] for d in source if d['excerpt']),
            human_correct='',human_grounded='',reviewer='',human_note=''))
        test=k.startswith(('curve','final'))
        part=k.split('_')[0]
        t=k.split('_')[2] if test else ''
        m=dict(code=code,key=k,id=r['id'],arm=r['arm'],round=t,policy=r['policy'],family=r['family'],
               selected=(r['decision'] or r)['arm'],memory=r['memory'],coverage=r['coverage'],status=r['status'],correct=r['correct'],grounded=r['grounded'],
               refusal_ok=int(r['grounded'] is None and r['correct']),cause=r['cause'],note=r['note'],
               cited=' '.join(r['cited']),request=r['request'],judge=r['judge'],tokens=p['total'],nanousd=p['nanousd'])
        matrix.append(m)
        if test:
            partitions[part,r['arm']].append(m)
    assert len(blind)==len({x['code'] for x in blind})==cost['calls']-expenses['judge']['calls']
    results={}
    for tag in ['curve'+str(n) for n in STEPS]+['final100']:
        by={a:partitions[tag,a] for a in 'ABCD'}
        for i in range(24):
            assert len({by[a][i]['id'] for a in by})==1
        results[tag]=dict(arms={k:totals(v) for k,v in by.items()},
                 changes={a+b:compare(by[a],by[b]) for a,b in ['AB','AC','AD','CD','BD']})
    gaps=[results['curve'+str(n)]['arms']['D']['grounded']-results['curve'+str(n)]['arms']['A']['grounded'] for n in STEPS]
    passed=all(results[s]['changes']['AD']['passes'] for s in ['curve100','final100']) and gaps[-1]>gaps[0]
    static=all(results[s]['changes']['CD']['passes'] for s in ['curve100','final100'])
    causal=all(any(q+'_1' in m['wins'] and q+'_2' in m['wins'] and all(q+'_'+t not in m['changed_score_same_input'] for t in '12') for q in m['repeated']) for m in (results[s]['changes'][c] for s in ['curve100','final100'] for c in ['AD','CD']))
    summary=dict(beats_static=static,learning_supported=causal and static and passed,cost=dict(cost),expenses={k:dict(v) for k,v in expenses.items()},results=results,gaps=gaps,
                 nondecreasing=gaps==sorted(gaps),stable=passed,observations=len(blind))
    return summary,events,csvtext(matrix),csvtext(sorted(blind,key=lambda r:r['code']))


if __name__=='__main__':
    write=sys.argv[1:]==['--write']
    s,events,matrix,blind=build()
    if write:
        from study.budget import PATH,breakdown
        paid=[json.loads(l) for l in PATH.read_text().splitlines()]
        paid=[e for e in paid if e['stage']=='settle' and e.get('label')=='curve_v6']
        assert len(paid)==len(events) and {e['id']:e for e in paid}=={e['id']:e for e in events}
        b=breakdown()
        print(sum(v['calls'] for v in b.pop('groups').values()),b)
        (DIR/'review').mkdir(exist_ok=True)
    commit('summary.json',s,write)
    for k,t in [('pairs.csv',matrix),('review/A1125525.csv',blind)]:
        p=DIR/k
        if write and not p.exists():
            p.write_text(t)
        assert p.read_bytes()==t.encode()
    print('VERIFIED',s['cost'],s['observations'],s['gaps'],s['stable'])
