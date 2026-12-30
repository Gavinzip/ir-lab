"""Five frozen checkpoints. R and S are inaccessible to the training loop."""
from pathlib import Path
from hashlib import sha256

import json
import sys
from copy import deepcopy
from study.memory import atomic
from study.provider import PRICES
from memory_v3.trial import digest,load,BASE
from .bank import DIR,MODEL,STEPS,datasets
from .router import signature,ARMS,predict
from .protocol import inputs,Journal,Runner


def commit(name,obj,live):
    p=DIR/name
    if live and not p.exists():
        atomic(p,obj)
    if load(p)!=obj:
        raise ValueError('Unexpected change '+name)


def verify(create=False):
    if not __debug__:
        raise RuntimeError('Assertions required')
    sets=datasets()
    files=[*Path(__file__).parent.glob('*.py'),DIR/'PLAN.md',DIR/'challenges.txt',DIR/'topics.txt',*sorted((BASE/'code/memory_v5').glob('*.py')),
           *sorted((BASE/'code/memory_v4').glob('*.py')),BASE/'code/study/skill_router.py',
           BASE/'code/retrieval_trial/methods.py',BASE/'code/memory_v3/selectors.py',
           BASE/'code/study/agent.py',BASE/'code/study/provider.py',BASE/'code/study/context.md',
           *sorted((BASE/'code/study/skills').glob('*/SKILL.md'))]
    obj=dict(files={str(p.relative_to(BASE)):sha256(p.read_bytes()).hexdigest() for p in sorted(files)
                    if p.stem not in ('report','test_v4','test_v5','audit')},splits=digest(sets),
             order=[r['id'] for r in sets['train']],model=MODEL,prices=list(PRICES[MODEL]),methods=ARMS)
    if create and ((DIR/'calls').exists() or (DIR/'locked.json').exists()):
        raise ValueError('Already started')
    commit('locked.json',obj,create)
    return sets


def fixed_jobs(tag,items):
    jobs=[]
    for j,r in enumerate(items):
        order='ABC'[j%3:]+'ABC'[:j%3]
        jobs.extend((tag+'_'+r['id']+'_'+arm,r,arm,[]) for arm in order)
    return jobs


def learn(runner,train,live):
    states={0:[]}
    for start,n in zip(STEPS,STEPS[1:]):
        bank=deepcopy(states[start])
        jobs=fixed_jobs('learn',train[start:n])
        rows=[]
        if start==0:
            rows=runner.batch(jobs[:3])
            jobs=jobs[3:]
            print('First training triple verified',flush=True)
        rows=rows+runner.batch(jobs)
        for i,item in enumerate(train[start:n]):
            three=rows[i*3:i*3+3]
            assert {r['id'] for r in three}=={item['id']} and {r['arm'] for r in three}==set(ARMS)
            bank.append(dict(id=item['id'],features=signature(item['question']),
                outcome={r['arm']:r['correct'] if r['grounded'] is None else r['grounded'] for r in three}))
        states[n]=bank
        commit(f'stage{n}.json',dict(signature=digest(bank),new=bank[start:]),live)
        print('Frozen',n,len(runner.call.ids),flush=True)
    return states


def evaluate(runner,states,items,n,split):
    state=states[n]
    before=digest(state)
    for turn in (1,2):
        jobs=[]
        for j,item in enumerate(items):
            i=(j+STEPS.index(n))%4
            order='ABCD'[i:]+'ABCD'[:i]
            for arm in (order if turn==1 else order[::-1]):
                key=f'{split}{n}_{item["id"]}_{turn}_{arm}'
                jobs.append((key,item,arm,state))
        runner.batch(jobs)
        assert digest(state)==before
        print('Scored',split,n,turn,len(runner.call.ids),flush=True)


def run(provider=None):
    live=bool(provider)
    data=verify()
    runner=Runner(Journal(provider))
    states=learn(runner,data['train'],live)
    commit('checkpoints.json',{str(k):v for k,v in states.items()},live)
    runner.batch(fixed_jobs('diagnostic',data['diagnostic']))
    for n in STEPS:
        evaluate(runner,states,data['curve'],n,'curve')
    evaluate(runner,states,data['final'],100,'final')
    commit('episodes.json',runner.rows,live)
    commit('sources.json',runner.docs,live)
    commit('requests.json',runner.call.ids,live)
    assert {p.name for p in (DIR/'calls').glob('*.json')}==set(runner.call.ids)|{'resolved-model.json'}
    return runner


if __name__=='__main__':
    if sys.argv[1:]==['--lock']:
        verify(True)
    elif not sys.argv[1:]:
        run()
    else:
        raise ValueError('Use --lock once or no options to replay')
