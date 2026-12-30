"""Development-only candidate comparison, no access to the paired answer labels."""
import json,sys
from study.dataset import questions
from .methods import retrieve,RANKS,SPANS


def evaluate(split='dev',pilot=False):
    data=[r for r in questions(split) if r['answerable']]
    if pilot:
        data=data[:2]
    rows={}
    for rank in RANKS:
        for span in SPANS:
            covered=[]
            count=0
            for row in data:
                docs=retrieve(row['question'],rank,span)
                texts={d['id']:d['excerpt'].casefold() for d in docs}
                count+=len({i for i,s in row['anchors'] if i in texts})
                if all(s.casefold() in texts.get(i,'') for i,s in row['anchors']):
                    covered.append(row['id'])
            if not rows:
                base=set(covered)
            rows[rank+'_'+span]=dict(docs=count,covered=len(covered),total=len(data),
                    gains=sorted(set(covered)-base),losses=sorted(base-set(covered)))
    return rows

if __name__=='__main__':
    print(json.dumps(evaluate('independent' if '--independent' in sys.argv else 'dev',
                              '--pilot' in sys.argv),ensure_ascii=False,indent=2))
