"""Rebuild auditable pairs and comparisons after blinded grading, without network access."""
import csv
import json
import sys
from collections import Counter
from itertools import combinations
from statistics import mean
from .score import blind_id, tally
from .trial import audit, cases, load, DIR, FROZEN, ARMS


def compare(rows, grades, bank, tasks):
    facts = {item['id']: item for item in tasks}
    groups = {m['id']: m['family'] for m in bank}
    lookup = {(r['q'], r['turn'], r['arm']): r for r in rows}
    assert len(lookup) == 72
    for q in facts:
        for turn in (1, 2):
            base = lookup[q, turn, 'off']
            for arm in ARMS:
                r = lookup[q, turn, arm]
                user = json.loads(r['user'])
                lesson = user.pop('lesson', None)
                assert user == json.loads(base['user']) and base['system'] == r['system']
                assert base['skill'] == r['skill'] and r['docs'] == base['docs']
                assert lesson == next((m['lesson'] for m in bank if m['id'] == r['memory']), None)
                g = grades[blind_id(r)]
                yield dict(question=q, round=turn, arm=arm, id=blind_id(r), skill=r['skill'],
                           expected=facts[q]['target'], chosen=groups.get(r['memory'], 'none'),
                           memory=r['memory'], same_as_off=int(r['request']==base['request']),
                           request_sha256=r['request'], status=r['status'], cited=' '.join(r['refs']),
                           correct=g['correct'], grounded=g['grounded'], note=g['note'],
                           input_tokens=r['result']['usage']['input'], total_tokens=r['result']['usage']['total'],
                           nanousd=sum(e['nanousd'] for e in r['result']['attempts']))


def contrast(left, right, answers):
    assert len(left)==len(right)==24
    counts = Counter()
    cases_by_delta = {}
    for a,b in zip(left, right):
        assert (a['question'],a['round'])==(b['question'],b['round'])
        equal = a['request_sha256']==b['request_sha256']
        label = 'same' if equal else 'different'
        counts[label]+=1
        if answers[a['id']] != answers[b['id']]:
            counts[label+'_wording_changed']+=1
        for metric in ('correct','grounded'):
            if a[metric] is None:
                assert b[metric] is None
                continue
            change = ['loss','tie','win'][b[metric]-a[metric]+1]
            counts[label+'_'+metric+'_'+change]+=1
            if change!='tie':
                cases_by_delta.setdefault(metric+'_'+change,[]).append(a['question']+'_'+str(a['round']))
    return dict(counts=dict(counts),changed_scores=cases_by_delta)


def main():
    rows, receipts = audit()
    items, bank, grades = cases(), load(FROZEN)['bank'], load(DIR/'grades.json')
    summary = tally(rows, receipts, grades, items, bank)
    assert summary == load(DIR/'summary.json')
    pairs = list(compare(rows, grades, bank, items))
    assert len(pairs)==len({r['id'] for r in pairs})==72
    if sys.argv[1:]==['--csv']:
        out=csv.DictWriter(sys.stdout,fieldnames=list(pairs[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(pairs)
        return
    groups = {a:[r for r in pairs if r['arm']==a] for a in ARMS}
    texts = {blind_id(row):row['result']['text'] for row in rows}
    comparisons = {b+'_vs_'+a:contrast(groups[a],groups[b],texts) for a,b in combinations(ARMS,2)}
    selections={}
    for arm, block in groups.items():
        assert all((x['memory'],x['request_sha256'])==(y['memory'],y['request_sha256'])
                   for x,y in zip(block[::2],block[1::2]))
        selected = [r for r in block[::2] if r['memory']]
        eligible = [r for r in block[::2] if r['expected']!='none']
        selections[arm]=dict(selected=len(selected),target=len(eligible),
            applicable=sum(r['chosen']==r['expected'] for r in selected),
            all_match=sum(r['chosen']==r['expected'] for r in block[::2]),
            answer_ms=round(mean(r['result']['ms'] for r in rows if r['arm']==arm)),
            by_turn=[dict(turn=i,correct=sum(r['correct'] for r in block if r['round']==i),
                    grounded=sum(r['grounded'] or 0 for r in block if r['round']==i)) for i in (1,2)])
    events=[e for rec in receipts+[r['result'] for r in rows] for e in rec['attempts']]
    print(json.dumps(dict(selections=selections,comparisons=comparisons,
        attempts=len(events),success=sum(e['status']=='ok' for e in events),
        nanousd=sum(e['nanousd'] for e in events),total_tokens=sum((e['usage'] or {}).get('total',0) for e in events)),
        ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
