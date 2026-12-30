"""Read-only paired scoring and source diagnostics. No generation."""
from collections import Counter
from statistics import median
import csv,json,sys
from paired.review import missing_evidence
from .run import DIR,ARMS,cases,load,audit,sources,verify


def coverage():
    verify()
    anchors=missing_evidence()
    result={}
    for q,ref in anchors.items():
        result[q]={}
        for arm,docs in sources()[q].items():
            rank=next((n for n,d in enumerate(docs,1) if d['id']==ref['doc']),None)
            present=bool(rank and ref['phrase'] in docs[rank-1]['excerpt'])
            result[q][arm]=dict(rank=rank,complete=present)
    return result


def summarize(rows,grades,items=None):
    lookup={r['key']:r for r in rows}
    assert len(lookup)==len(rows)==96 and set(lookup)==set(grades)
    events=[a for r in rows for a in r['attempts']]
    assert len(events)==len({a['id'] for a in events})
    out={}
    for arm in ARMS:
        totals=Counter()
        times=[]
        questions={}
        for item in (cases() if items is None else items):
            q=item['id']
            answerable=item['answer']!='拒答'
            outcomes=[]
            for turn in (1,2):
                key=f'{q}_{turn}_{arm}'
                ref=f'{q}_{turn}_base'
                row=lookup[key]
                g=grades[key]
                c,h=g['correct'],g['grounded']
                assert g['note'].strip() and c in (0,1)
                if answerable:
                    assert h in (0,1) and (not h or (c and row['status']=='valid'))
                    assert not c or row['status']!='abstain'
                    delta=h-grades[ref]['grounded']
                    totals[{-1:'down',0:'tie',1:'up'}[delta]]+=1
                    totals['grounded']+=h
                    totals['same_input_delta']+=int(delta!=0 and row['request']==lookup[ref]['request'])
                else:
                    assert h is None and c==int(row['status']=='abstain')
                    totals['right_refusal']+=c
                totals['correct']+=c
                totals['invalid']+=row['status']=='invalid'
                totals['abstain']+=row['status']=='abstain'
                totals['same_input']+=row['request']==lookup[ref]['request']
                times.append(row['ms'])
                for event in row['attempts']:
                    totals['attempts']+=1
                    totals['nanousd']+=event['nanousd']
                    totals.update(event['usage'] or {})
                outcomes.append(h if answerable else c)
            totals['both_grounded']+=answerable and outcomes==[1,1]
            questions[q]=outcomes
        out[arm]=dict(metrics={k:totals[k] for k in ('correct','grounded','both_grounded','right_refusal',
           'abstain','invalid','up','tie','down','same_input','same_input_delta','attempts','input','cached',
           'output','total','nanousd')},median_ms=median(times),outcomes=questions)
    return out


def export(rows,grades,items=None):
    data={q['id']:q for q in (cases() if items is None else items)}
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['case','round','method','question','expected','response','status','documents',
                     'evidence','correct','grounded','ai_note','tokens','usd','ms','request',
                     'human_correct','human_grounded','human_note','reviewer'])
    for r in sorted(rows,key=lambda x:x['key']):
        q,rep,arm=r['key'].split('_')
        g=grades[r['key']]
        evidence='\n'.join(d['id']+' '+d['excerpt'] for d in r['docs'] if d['id'] in r['refs'] or not r['refs'])
        writer.writerow([q,rep,arm,data[q]['question'],data[q]['answer'],r['text'],r['status'],
                ' '.join(d['id'] for d in r['docs']),evidence,g['correct'],g['grounded'],g['note'],
                r['usage']['total'],f"{r['nanousd']/1e9:.9f}",r['ms'],r['request'],'','','',''])


if __name__=='__main__':
    if sys.argv[1:]==['--coverage']:
        print(json.dumps(coverage(),ensure_ascii=False,indent=2))
    else:
        rows=audit()
        grades=load(DIR/'grades.json')
        stats=summarize(rows,grades)
        if sys.argv[1:]==['--csv']:
            export(rows,grades)
        else:
            print(json.dumps(stats,ensure_ascii=False,indent=2))
