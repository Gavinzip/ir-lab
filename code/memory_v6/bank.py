"""Only these offline routines see targets. Decision code accepts a question and previous feedback."""
import random,re,search
from memory_v5.bank import ROOT,load,MODEL,STEPS,prior,questions,datasets as v5,coverage
DIR=ROOT/'memory_v6'
def past():
    return sum(prior().values(),[])+sum(v5().values(),[])+sum((questions(s) for s in ('adapt','held','dev','independent')),[])
def datasets():
    sets={k:[] for k in ('train','diagnostic','curve','final')}
    docs=search.load_index()['docs']
    def add(i,q,refs):
        labels=[]
        for term in refs:
            if term=='-':continue
            d,t=term.split(':',1)
            assert t and t in ' '.join(docs[int(d)]['text'].split()),(i,d,t)
            labels.append(['D'+d,t])
        sets[dict(E='train',K='diagnostic',R='curve',S='final')[i[0]]].append(
            dict(id=i,question=q,anchors=labels,reference=' / '.join(t for _,t in labels) or '拒答'))
    units=[s.split('|') for s in (DIR/'topics.txt').read_text().splitlines()]
    assert len(units)==45
    for j,(d,q,t) in enumerate(units):
        b,r,u=units[(j+13)%45]
        add(f'E{j+1:02}',f'What does the Wireshark guide say about {q}?',[d+':'+t])
        add(f'E{j+46}',f'In Wireshark, explain both {q} and {r}. Give separate details for each.',[d+':'+t,b+':'+u])
        if j%4==0 and j<40:
            add('E'+str(91+j//4),f'How many participants asked about {q} at the university workshop last Tuesday?',[])
    random.Random(115136).shuffle(sets['train'])
    for line in (DIR/'challenges.txt').read_text().splitlines():
        i,q,*a=line.split('|')
        add(i,q,a)
    allrows=sum(sets.values(),[])
    norm=lambda x:re.sub(r'\W','',x['question'].lower())
    assert len(set(map(norm,allrows)))==len(set(r['id'] for r in allrows))==136
    assert not set(map(norm,allrows))&set(map(norm,past()))
    assert [len(s) for s in sets.values()]==[100,12,12,12]
    assert [sum(not r['anchors'] for r in s) for s in sets.values()]==[10,2,2,2]
    return sets
