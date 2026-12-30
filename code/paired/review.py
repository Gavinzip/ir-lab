"""Post-run diagnostics only. Never imported by the generator or selector."""
import csv
import json
import sys
from collections import Counter
from itertools import combinations
from statistics import median

import search
from .experiment import DIR, POLICIES, audit, cases, load, retrieve


def missing_evidence():
    # Post-hoc source checks for the four failures. No added evidence goes to GPT.
    targets = {
        'P05': (384, 'Selected packet Only the selected packet.'),
        'P06': (259, 'Recent Select from a list of recently applied filters.'),
        'P07': (259, 'Filter buttons are handy shortcuts that apply a display filter as soon as you press them.'),
        'P11': (217, 'Prepare as Filter Change the current display filter but won’t apply it.'),
    }
    out = {}
    for row in cases():
        if row['id'] not in targets:
            continue
        idx, fact = targets[row['id']]
        q = row['question']
        full = ' '.join(search.load_index()['docs'][idx]['text'].split())
        pos = full.index(fact)
        rank = [r['doc_id'] for r in search.search(q, top_k=980, model='tfidf')['results']].index(idx)+1
        docs = retrieve(q,'v1')
        assert all(fact not in r['excerpt'] for r in docs)
        excerpt = next((r['excerpt'] for r in docs if r['id']==f'D{idx:03d}'), None)
        assert (rank<=5)==bool(excerpt)
        span = None
        if excerpt:
            first = len(full[:full.index(excerpt)].split())+1
            span = [first, first+len(excerpt.split())-1]
        out[row['id']] = dict(doc=f'D{idx:03d}', rank=rank, excerpt=span,
                              phrase=fact, phrase_start=len(full[:pos].split())+1)
    return out


def details(log, grades):
    answers = {r['key']:r for r in log}
    totals, contrasts = {}, {}
    ids = [a['id'] for r in log for a in r['attempts']]
    assert len(ids)==len(set(ids))
    for method in POLICIES:
        rows = [r for r in log if r['key'].endswith('_'+method)]
        count = Counter()
        for r in rows:
            for a in r['attempts']:
                count.update(a['usage'] or {})
        scores = [grades[r['key']] for r in rows]
        totals[method] = dict(tokens=dict(count),median_ms=median(r['ms'] for r in rows),
            invalid=sum(r['status']=='invalid' for r in rows),
            correct_rejections=sum(g['correct'] for g in scores if g['grounded'] is None),
            unchanged=sum(answers[q['id']+'_1_'+method]['text']==answers[q['id']+'_2_'+method]['text'] for q in cases()))
    for a,b in combinations(POLICIES,2):
        count = Counter()
        for q in cases():
            for turn in (1,2):
                x,y = (answers[f"{q['id']}_{turn}_{m}"] for m in (a,b))
                label = 'same' if x['request']==y['request'] else 'different'
                count[label+'_input'] += 1
                count[label+'_input_changed_text'] += x['text'] != y['text']
                count[label+'_input_changed_correct'] += grades[x['key']]['correct'] != grades[y['key']]['correct']
                count[label+'_input_changed_grounded'] += grades[x['key']]['grounded'] != grades[y['key']]['grounded']
        contrasts[a+'_'+b] = dict(count)
    return dict(total_attempts=len(ids),methods=totals,pairs=contrasts,failures=missing_evidence())


def sheet(log, grades):
    items = {q['id']:q for q in cases()}
    writer = csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow(['case','question','expected','policy','round','strategy_source','answer','validation',
                     'evidence','correct','grounded','ai_note','tokens','usd','ms','request','human_correct',
                     'human_grounded','human_note','reviewer'])
    for r in sorted(log,key=lambda x:x['key']):
        q,rep,method=r['key'].split('_')
        item=items[q]
        g=grades[r['key']]
        docs=retrieve(item['question'],'v1')
        evidence='\n'.join(d['id']+' '+d['excerpt'] for d in docs if d['id'] in r['cited'] or not r['cited'])
        writer.writerow([q,item['question'],item['answer'],method,rep,r['info']['source'],r['text'],r['status'],
                         evidence,g['correct'],g['grounded'],g['note'],r['usage']['total'],f"{r['nanousd']/1e9:.9f}",
                         r['ms'],r['request'],'','','',''])


if __name__=='__main__':
    assert __debug__
    rows=audit()
    marks=load(DIR/'grades.json')
    if sys.argv[1:]==['--csv']:
        sheet(rows,marks)
    else:
        print(json.dumps(details(rows,marks),indent=2,ensure_ascii=False))
