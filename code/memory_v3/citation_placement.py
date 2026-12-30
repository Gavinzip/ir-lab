"""Post-hoc English sentence diagnostic only. Does not alter any registered grade."""
import csv
from pathlib import Path
import re
import statistics
import sys
from .hard import DIR


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def eligible(folder):
    rows=read(folder/'review'/'A1125525.csv')
    return {r['id']:r['response'] for r in rows if r['reference']!='拒答'}


def compare():
    answers=eligible(DIR)
    result=[]
    for r in read(DIR/'pairs.csv'):
        if r['id'] not in answers:
            continue
        text=answers[r['id']]
        spans=re.split(r'(?<=[.!?])\s+(?=[A-Z“])',text.strip())
        missing=[part for part in spans if not re.search(r'\[D[0-9]{3}\]',part)]
        result.append(dict(question=r['question'],turn=r['round'],arm=r['arm'],id=r['id'],
             same_as_off=r['same_as_off'],words=len(text.split()),sentences=len(spans),
             each_has_id=int(not missing),missing=len(missing),needs_review=' | '.join(missing)))
    assert len(result)==60 and len(set(r['id'] for r in result))==60
    return result


if __name__=='__main__':
    rows=compare()
    if sys.argv[1:]==['--csv']:
        w=csv.DictWriter(sys.stdout,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    else:
        for folder in [DIR.parent/'memory_v3',DIR]:
            lengths=[len(s.split()) for s in eligible(folder).values()]
            print(folder.name,len(lengths),min(lengths),statistics.median(lengths),max(lengths))
        for arm in ('off','keyword','hybrid'):
            data=[r for r in rows if r['arm']==arm]
            print(arm,len(data),sum(r['each_has_id'] for r in data),sum(r['sentences'] for r in data),
                sum(r['missing'] for r in data),[(r['question'],r['turn']) for r in data if r['missing']])
