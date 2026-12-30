"""Separate local consolidation diagnostic. No T answers, no paid requests.
Retain authentic GPT strategy wording. Derive applicability from multiple graded episodes.
"""
from collections import Counter
from math import log
import json
import re
from .learn import GROUPS,load,episodes,history,accept
from .selectors import terms,select
from .trial import cases, DIR
from study.skill_router import route


def derive(legacy=False):
    data=episodes()
    # One archived, source-attributed tactic per group. Only profile cues are synthesized.
    originals={}
    for group,k in [('effects','A01'),('output','B02'),('conditions','A04')]:
        source=history(k)
        if k=='B02':
            source=source.parent.parent/'dev-sol'/'B02.json'
        old=load(source)
        assert old['question']==data[k]['question']
        originals[group]=json.loads(old['update']['text'])
    counts={}
    labels={}
    for g,ids in GROUPS.items():
        counts[g]=Counter()
        labels[g]=[k for k in ids if data[k]['reason']=='supported']
        for k in labels[g]:
            bag=set(terms(data[k]['question']+' '+data[k]['feedback']))
            if not legacy:
                # Metadata must contain original words, not truncated stems or reviewer prose.
                bag={w for w in re.findall('[a-z]+',data[k]['question'].lower()) if terms(w)}
            counts[g].update(w for w in sorted(bag) if re.fullmatch('[a-z]{4,22}',w))
    bank=[]
    for g,c in counts.items():
        other=sum((v for k,v in counts.items() if k!=g),Counter())
        def distinctive(a,b):
            return sorted(a,key=lambda t:(-a[t]*log(1+3/(1+b[t])), -len(t),t))
        include=distinctive(c,other)
        avoid=[w for w in distinctive(other,c) if w not in c]
        obj=originals[g]
        keywords=list(dict.fromkeys(obj['keywords']+include))[:10]
        negative=[w for w in avoid if w not in keywords][:4]
        proposed=dict(sources=labels[g],skill='both',lesson=obj['lesson'],keywords=keywords,
                      apply_when=' '.join(include[:8]),avoid_when=' '.join(negative),avoid=negative)
        row,why=accept(g,json.dumps(proposed),bank,data)
        if not row:
            raise ValueError((g,why))
        bank.append(row)
    return bank


def diagnostic(legacy=False):
    bank=derive(legacy)
    sources=load(DIR/'evidence.json')
    groups={}
    for mode in ['keyword','hybrid']:
        rows=[]
        for r in cases():
            q=r['question']
            skill=route(q,sources[r['id']])[0]
            lesson,trace=select(q,skill,bank,mode)
            got=lesson['family'] if lesson else 'none'
            rows.append(dict(q=r['id'],skill=skill,selected=got,target=r['target'],trace=trace))
        groups[mode]=dict(selected=sum(x['selected']!='none' for x in rows),
            correct_selection=sum(x['selected']==x['target'] for x in rows),rows=rows)
    return dict(bank=bank,groups=groups)


if __name__=='__main__':
    import sys
    print(json.dumps(diagnostic(sys.argv[1:]==["--legacy"]),ensure_ascii=False,indent=2))
