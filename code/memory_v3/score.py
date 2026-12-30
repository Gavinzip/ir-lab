"""Offline adjudication and paired contribution report. No model access."""
from collections import Counter
import csv
import json
import sys
from .trial import audit, cases, load, DIR, ARMS, digest, FROZEN


def blind_id(row):
    return digest([row['key'], row['result']['text']])[:12]


def sheet(rows,stream):
    table={r['id']:r for r in cases()}
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['id','question','reference','response','citation_status','excerpts','human_correct','human_grounded','human_note','reviewer'])
    for row in sorted(rows,key=blind_id):
        item=table[row['q']]
        evidence='\n'.join(d['id']+' '+d['excerpt'] for d in row['docs'] if not row['refs'] or d['id'] in row['refs'])
        writer.writerow([blind_id(row),item['question'],item['answer'],row['result']['text'],row['status'],evidence,'','','',''])


def tally(rows,receipts,grades,items,bank):
    assert len(rows)==len(grades)==len({blind_id(r) for r in rows})==72
    assert set(grades)==set(map(blind_id,rows))
    by_q={x['id']:x for x in items}
    families={m['id']:m['family'] for m in bank}
    base={(r['q'],r['turn']):r for r in rows if r['arm']=='off'}
    assert len(base)==24
    out={}
    for arm in ARMS:
        totals=Counter()
        by_memory={m:Counter() for m in [*families,'none']}
        per_case={}
        for r in rows:
            if r['arm']!=arm:
                continue
            q=r['q']
            ref=base[q,r['turn']]
            g=grades[blind_id(r)]
            c,h=g['correct'],g['grounded']
            b=grades[blind_id(ref)]
            assert c in (0,1) and g['note'].strip()
            answerable=by_q[q]['answer']!='拒答'
            if answerable:
                assert h in (0,1) and (not h or (c and r['status']=='valid'))
                assert not c or r['status']!='abstain'
            else:
                assert h is None and c==int(r['status']=='abstain')
            m=r['memory'] or 'none'
            totals['selected']+=int(bool(r['memory']))
            totals['expected_selection']+=int(families.get(m,'none')==by_q[q]['target'])
            same=r['request']==ref['request']
            diffs={'correct':c-b['correct']}
            if answerable:
                diffs['grounded']=h-b['grounded']
            for group in (totals,by_memory[m]):
                group['n']+=1
                group['answerable']+=answerable
                group['identical_input']+=same
                group['correct']+=c
                group['grounded']+=h or 0
                group['refusal']+=r['status']=='abstain'
                group['correct_refusal']+=not answerable and c
                group['invalid']+=r['status']=='invalid'
                for metric,d in diffs.items():
                    group[metric+'_'+['loss','tie','win'][d+1]]+=1
                    group[metric+'_flips_without_change']+=int(d!=0 and same)
                for event in r['result']['attempts']:
                    group['calls']+=1
                    group['nanousd']+=event['nanousd']
                    group.update(event['usage'] or {})
            per_case.setdefault(q,[]).append(dict(id=blind_id(r),memory=m,correct=c,grounded=h,delta=diffs))
        assert totals['n']==24 and totals['answerable']==20
        for metric in ('correct','grounded'):
            for val,name in ((1,'wins'),(-1,'losses')):
                totals[metric+'_two_round_'+name]=sum(all(t['delta'].get(metric)==val for t in pair)
                                                      for pair in per_case.values())
        out[arm]=dict(totals=dict(totals),by_memory={k:dict(v) for k,v in by_memory.items()},cases=per_case)
    events=[e for r in receipts for e in r['attempts']]
    return dict(training=dict(calls=len(events),tokens=sum((e['usage'] or {}).get('total',0) for e in events),
                              nanousd=sum(e['nanousd'] for e in events)),arms=out)


if __name__=='__main__':
    rows,receipts=audit()
    if sys.argv[1:]==['--sheet']:
        sheet(rows,sys.stdout)
    else:
        stats=tally(rows,receipts,load(DIR/'grades.json'),cases(),load(FROZEN)['bank'])
        print(json.dumps(stats,ensure_ascii=False,indent=2))
