"""Independent partitions and evaluation-only source anchors."""
import csv
import random
import re
from study.dataset import ROOT,questions
from memory_v3.trial import load
from retrieval_trial.checks import FACTS
from retrieval_trial.fresh_diagnostics import MARKS

DIR=ROOT/'memory_v4'
MODEL='gpt-6.1-terra'
STEPS=(0,10,25,50,100)
V3=load(ROOT/'memory_v3/frozen.json')['bank']


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def datasets():
    sets={k:[] for k in ('train','gate','curve','final')}
    def add(r,refs,split='train'):
        sets[split].append(dict(id=r['id'],question=r['question'],reference=r.get('answer',r.get('reference')),
                                anchors=[list(x) for x in refs]))
    for r in questions('dev')+questions('independent'):
        if r['id'] not in 'B01 B08 B11 B13 B29 B30 B33 B34 B38 I08'.split():
            add(r,r['anchors'])
    marks=load(ROOT/'memory_hard/anchors.json')
    for part in ('paired','memory_v3','memory_hard','fresh'):
        for r in read(ROOT/part/'cases.tsv'):
            i=r['id']
            if i[0]=='P':
                refs=FACTS.get(i,[])
            elif r['sources']=='-':
                refs=[]
            elif i[0]=='C':
                refs=[(k,p) for k,v in marks[i].items() for p in v]
            elif i[0]=='N':
                refs=[('*',p) for p in MARKS[i]]
            else:
                refs=[(d,'') for d in r['sources'].split()]
            add(r,refs,'gate' if i[0]=='N' else 'train')
    for r in read(DIR/'new.tsv'):
        refs=[]
        if r['anchors']!='-':
            for term in r['anchors'].split('|'):
                k,p=term.split(':',1)
                refs.append(('D'+k.zfill(3),p))
        add(r,refs,dict(X='train',W='curve',Z='final')[r['id'][0]])
    random.Random(115134).shuffle(sets['train'])
    flat=sum(sets.values(),[])
    assert list(map(len,sets.values()))==[100,12,12,12]
    assert len({x['id'] for x in flat})==len({re.sub(r'\W','',x['question'].lower()) for x in flat})==136
    return sets


def coverage(item,docs):
    if not item['anchors']:
        return None
    missing=[]
    for k,p in item['anchors']:
        choices=[d for d in docs if d['id']==k or k=='*']
        if not choices:
            missing.append('document')
        elif not any(p.casefold() in d['excerpt'].casefold() for d in choices):
            missing.append('span')
    return 'document' if 'document' in missing else 'span' if missing else 'complete'
