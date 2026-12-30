"""Compare paired traces or inspect a frozen V5 retrieval decision. No API access."""
import argparse,re
from functools import lru_cache
from .trial import load,verify,DIR,STEPS,digest,empty,inputs
from .report import csvtext
from .bank import family


def at(n):
    states=load(DIR/'checkpoints.json')
    state=states[str(n)]
    if n==0:
        assert state==empty()
    else:
        assert digest(state)==load(DIR/f'stage{n}.json')['signature']
    return state


def cards():
    stages=[load(DIR/f'stage{n}.json') for n in STEPS[1:]]
    entries=[]
    for n,s in zip(STEPS[1:],stages):
        for typ,group in [('answer',s['proposals']),('retrieval',s['search'])]:
            for key,g in group.items():
                d=g.get('changes',{})
                changed=d.get('different_input',[])
                entries.append(dict(after=n,type=typ,family=key,status=g.get('action',g.get('status')),
                    proposal=g.get('lesson',g.get('candidate','')),reason=g.get('reason',''),source=' '.join(g.get('sources',[])),
                    before=g.get('previous',''),tested=len(changed),test_ids=' '.join(changed),
                    improved=' '.join(d.get('gain',[])),regressed=' '.join(d.get('loss',[])),
                    lost_correct=' '.join(d.get('wrong',[])),gained_correct=' '.join(d.get('recovered',[])),
                    active=s['state']['bank'].get(key,{}).get('id','') if typ=='answer' else s['state']['policy'][key]))
    return csvtext(entries)


@lru_cache(maxsize=1)
def dataset():
    return {r['key']:r for r in load(DIR/'episodes.json')}


def pair(tag,q,turn):
    rows=dataset()
    return [rows[f'{tag}_{q}_{turn}_{a}'] for a in 'ABCD']


def pair_stats():
    rows=[]
    for split,stages,prefix in [('curve',STEPS,'U'),('final',[100],'Y')]:
        for n in stages:
            for i in range(1,13):
                q=f'{prefix}{i:02d}'
                for t in (1,2):
                    a,b,c,d=pair(split+str(n),q,t)
                    for left,right in [(a,b),(a,c),(a,d),(c,d),(b,d)]:
                        changed=left['request']!=right['request']
                        diff='' if left['grounded'] is None else right['grounded']-left['grounded']
                        rows.append(dict(after=n,question=q,turn=t,contrast=left['arm']+right['arm'],
                                     changed=int(changed),delta_grounded=diff,delta_correct=right['correct']-left['correct'],
                                     memory=right['memory'],policy=right['policy'],before=left['key'],after_key=right['key']))
    return csvtext(rows)


def main():
    args=argparse.ArgumentParser()
    args.add_argument('--stage',type=int,choices=STEPS,default=100)
    args.add_argument('--turn',type=int,choices=[1,2],default=1)
    mode=args.add_mutually_exclusive_group(required=True)
    mode.add_argument('--gate',help='Gxx validation case, previous and proposed versions')
    args.add_argument('--kind',choices=['answer','retrieval'],default='retrieval')
    args.add_argument('--evidence',action='store_true')
    mode.add_argument('--question')
    mode.add_argument('--pair')
    mode.add_argument('--write',action='store_true')
    mode.add_argument('--check',action='store_true')
    opt=args.parse_args()
    verify()
    state=at(opt.stage)
    if opt.question:
        q=opt.question
        docs,_,_,meta=inputs(dict(question=q,id='Inspect'),'D',state)
        print('D',opt.stage,meta)
        print(state['bank'].get(family(q),{}).get('lesson','No lesson'))
        for d in docs:
            print(d['id'],d['title'],d['excerpt'])
    elif opt.gate or opt.pair:
        if opt.gate:
            keys=[f'gate{opt.stage}_{opt.kind}_{k}_{opt.gate}' for k in ['prev','new']]
            if not all(k in dataset() for k in keys):
                args.error('No paired validation for that stage, kind and question')
            group=[dataset()[k] for k in keys]
        else:
            if not re.fullmatch(r'[UY](0[1-9]|1[0-2])',opt.pair):
                args.error('Use U01 to U12 or Y01 to Y12')
            if opt.pair.startswith('Y') and opt.stage!=100:
                args.error('Y only at stage 100')
            tag=('final' if opt.pair.startswith('Y') else 'curve')+str(opt.stage)
            group=pair(tag,opt.pair,opt.turn)
        print(group[0]['question'])
        for r in group:
            print(r['key'],r['memory'],r['policy'],r['correct'],r['grounded'],r['cause'])
            print(r['answer'],r['note'])
            if opt.evidence:
                for doc in load(DIR/'sources.json')[r['evidence']]:
                    print(doc['id'],doc['title'],doc['excerpt'])
    else:
        for name,data in [('decisions.csv',cards()),('contrasts.csv',pair_stats())]:
            p=DIR/name
            if opt.write and not p.exists():
                p.write_text(data)
            assert p.read_bytes()==data.encode()


if __name__=='__main__':
    main()
