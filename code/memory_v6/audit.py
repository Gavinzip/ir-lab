"""Recompute route decisions from earlier feedback only. Never calls a model."""
import argparse
import json
from collections import Counter
from .bank import DIR,STEPS,load
from .trial import verify
from .router import predict,snapshot,ARMS,excerpts
from .report import csvtext


def score(row):
    return row['correct'] if row['grounded'] is None else row['grounded']


def tables():
    data=verify()
    rows={r['key']:r for r in load(DIR/'episodes.json')}
    assert len(rows)==912
    decisions=[]
    stages=[]
    for n in STEPS:
        state=snapshot(n)
        assert [r['id'] for r in state]==[i['id'] for i in data['train'][:n]]
        wins=Counter()
        for r in state:
            for a,v in r['outcome'].items():
                assert v==score(rows['learn_'+r['id']+'_'+a])
                wins[a]+=v
        best=max('CBA',key=wins.get) if n else 'A'
        for split,tag in [('diagnostic','diagnostic'),('curve','curve'+str(n)),('final','final100')]:
            if split=='final' and n!=100:continue
            uses=Counter()
            counts=Counter()
            for i in data[split]:
                item=i['id']
                route=predict(i['question'],state)
                arm=route['arm']
                uses[arm]+=1
                for turn in ([''] if split=='diagnostic' else ['1','2']):
                    key='_'.join(filter(None,[tag,item,turn]))
                    fixed={a:rows[key+'_'+a] for a in ARMS}
                    outcome={a:score(r) for a,r in fixed.items()}
                    selected=fixed[arm]
                    d=rows[key+'_D'] if turn else selected
                    if turn:
                        assert d['decision']==route and d['request']==selected['request'] and d['evidence']==selected['evidence']
                    measures=dict(**outcome,global_score=outcome[best],lookup=score(selected),
                                  upper=max(outcome.values()),disagree=int(score(selected)!=score(d)),D=score(d))
                    counts.update(measures)
                    decisions.append(dict(step=n,split=split,item=item,turn=turn,chosen=arm,
                        neighbors=' '.join(r['id'] for r in route['neighbors']),
                        **{'rank_'+a:v for a,v in route['scores'].items()},**measures))
            stages.append(dict(step=n,split=split,global_arm=best,**{'train_'+a:wins[a] for a in ARMS},
                               **{'use_'+a:uses[a] for a in ARMS},**counts))
    return {'routes.csv':csvtext(decisions),'strategies.csv':csvtext(stages)}


def main():
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument('--write',action='store_true')
    g.add_argument('--check',action='store_true')
    g.add_argument('--question')
    g.add_argument('--pair')
    p.add_argument('--stage',type=int,choices=STEPS,default=100)
    p.add_argument('--turn',choices=[1,2],type=int,default=1)
    p.add_argument('--evidence',action='store_true')
    a=p.parse_args()
    if a.question or a.pair:
        if a.pair:
            tag=('curve' if a.pair.startswith('R') else 'final')+str(a.stage)
            key=f'{tag}_{a.pair}_{a.turn}_'
            rows=[r for r in load(DIR/'episodes.json') if r['key'].startswith(key)]
            if len(rows)!=4:p.error('R01–12 at any stage or S01–12 at 100')
            for r in sorted(rows,key=lambda r:r['arm']):
                print(r['arm'],r['policy'],r['answer'],r['note'])
            q=rows[0]['question']
        else:q=a.question
        result=predict(q,snapshot(a.stage))
        print(q,json.dumps(result,ensure_ascii=False,indent=2))
        if a.evidence:
            for arm,policy in ARMS.items():
                print(arm,json.dumps(excerpts(q,policy),ensure_ascii=False))
        return
    for name,content in tables().items():
        path=DIR/name
        if a.write and not path.exists():path.write_text(content)
        assert path.read_bytes()==content.encode()
        print(name,len(content.splitlines())-1)


if __name__=='__main__':main()
