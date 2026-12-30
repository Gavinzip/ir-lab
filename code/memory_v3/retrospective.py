"""Audit of historical answers. No new model calls or copied scores in the T study."""
from collections import Counter
import csv
import json
import sys
from paired.experiment import cases, DIR as PRIOR
from .archive import replay, archived_bank
from .trial import load


def report():
    data=replay()
    items={q['id']:q for q in cases()}
    bank={m['source']:m for m in archived_bank()}
    grades=load(PRIOR/'grades.json')
    by_memory={k:Counter() for k in bank}
    baseline=Counter()
    detail=[]
    for pair in data['details']:
        a,b=pair['control'],pair['treated']
        if not b:
            continue
        source=pair['source']
        target=items[pair['q']]['target']
        correct_choice=target==('state' if bank[source]['family']=='effects' else 'scope')
        row={'question':pair['q'],'round':pair['turn'],'source':source,'matched':correct_choice,
             'without':a,'with':b}
        for key,prefix,counts in [(a,'off',baseline),(b,'on',by_memory[source])]:
            rec=load(PRIOR/'calls'/f'{key}-M3.json')['result']
            stats={'correct':grades[key]['correct'],'grounded':grades[key]['grounded'],
                   'input':rec['usage']['input'],'total':rec['usage']['total'],'nanousd':rec['nanousd']}
            counts['n']+=1
            counts.update(stats)
            row.update({prefix+'_'+k:v for k,v in stats.items()})
        for k in ['correct','grounded']:
            by_memory[source][k+'_'+['loss','tie','win'][pair[k]+1]]+=1
        detail.append(row)
    return dict(control=dict(baseline),memory={k:dict(v) for k,v in by_memory.items()},pairs=detail)


if __name__=='__main__':
    detail=report()
    if sys.argv[1:]==['--csv']:
        writer=csv.DictWriter(sys.stdout,fieldnames=list(detail['pairs'][0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(detail['pairs'])
    else:
        print(json.dumps(detail,ensure_ascii=False,indent=2))
