"""Build source-verified practice, validation and two sealed evaluation sets."""
import random,re,search
from collections import Counter
from memory_v4.bank import ROOT,MODEL,STEPS,read,datasets as prior,questions,load
from memory_v4.learning import family as v4family
from memory_v4.bank import coverage
DIR=ROOT/'memory_v5'
FROZEN=load(ROOT/'memory_v4/checkpoints.json')['100']
FAMILIES=('action','conditional','comparison')
def family(q):
    return 'conditional' if q.startswith('If ') else 'comparison' if q.startswith('Compare ') else 'action'

def datasets():
    sets={k:[] for k in ('train','gate','curve','final')}
    docs=search.load_index()['docs']
    def add(i,q,refs):
        anchors=[]
        for term in refs:
            if term=='-':continue
            n,p=term.split(':',1)
            t=' '.join(docs[int(n)]['text'].split())
            if not p or p not in t:
                raise ValueError((i,n,p))
            anchors.append(['D'+n,p])
        d=dict(id=i,question=q,anchors=anchors,reference=' / '.join(p for _,p in anchors) or '拒答')
        sets[dict(L='train',G='gate',U='curve',Y='final')[i[0]]].append(d)
    units=[s.split('|') for s in (DIR/'units.txt').read_text().splitlines()]
    assert len(units)==50
    def ref(u):return [u[0]+':'+u[2],u[0]+':'+u[3]]
    def name(u):return u[1]+' → '+u[2]
    for j,u in enumerate(units):
        add(f'L{j+1:02}',f'What is the main function of {name(u)} in Wireshark?',ref(u))
    for j in range(10):
        u,v=units[j],units[j+21]
        add(f'L{j+51}',f'If I select {name(u)} rather than {name(v)} in Wireshark, what would each do?',ref(u)+ref(v))
    for j in range(30):
        u,v=units[j+10],units[(j+27)%50]
        add(f'L{j+61}',f'Compare the main tasks of {name(u)} and {name(v)} in Wireshark.',ref(u)+ref(v))
    for j,u in enumerate(units[::5]):
        add(f'L{91+j}',f'How many times did our class use {name(u)} in Wireshark in the last lab?', ['-'])
    # Vary task phrasing independently of the document ID.
    for r in sets['train'][30:50]:
        r['question']='If I select '+r['question'].split('function of ')[1][:-1]+', what does that command do?'
    random.Random(115135).shuffle(sets['train'])
    for s in (DIR/'challenges.txt').read_text().splitlines():
        i,q,*targets=s.split('|')
        add(i,q,targets)
    flat=sum(sets.values(),[])
    norm=lambda s:re.sub(r'\W','',s.casefold())
    assert list(map(len,sets.values()))==[100,24,12,12]
    assert len(set(d['id'] for d in flat))==len(set(norm(d['question']) for d in flat))==148
    old=sum(prior().values(),[])+questions('adapt')+questions('held')+questions('dev')+questions('independent')
    assert not {norm(d['question']) for d in flat}&{norm(d['question']) for d in old}
    assert Counter(family(x['question']) for x in sets['gate'])==dict.fromkeys(FAMILIES,8)
    assert [sum(not r['anchors'] for r in rows) for rows in sets.values()]==[10,3,2,2]
    return sets
