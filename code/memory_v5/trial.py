"""Five frozen checkpoints. U and Y are inaccessible to the training loop."""
from pathlib import Path
from hashlib import sha256

import json
import sys
from copy import deepcopy
from study.memory import atomic
from study.provider import PRICES
from memory_v3.trial import digest,load,BASE
from .bank import DIR,MODEL,STEPS,FROZEN,datasets,FAMILIES
from memory_v4.learning import proposal,compare
from .retrieval import evidence_policy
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
    files=[*Path(__file__).parent.glob('*.py'),DIR/'PLAN.md',DIR/'challenges.txt',DIR/'units.txt',
           *sorted((BASE/'code/memory_v4').glob('*.py')),BASE/'code/study/skill_router.py',
           BASE/'code/retrieval_trial/methods.py',BASE/'code/memory_v3/selectors.py',
           BASE/'code/study/agent.py',BASE/'code/study/provider.py',BASE/'code/study/context.md',
           *sorted((BASE/'code/study/skills').glob('*/SKILL.md'))]
    obj=dict(files={str(p.relative_to(BASE)):sha256(p.read_bytes()).hexdigest() for p in sorted(files)
                    if p.stem not in ('report','test_v4','test_v5','audit')},splits=digest(sets),
             order=[r['id'] for r in sets['train']],model=MODEL,prices=list(PRICES[MODEL]),fixed=digest(FROZEN))
    if create and ((DIR/'calls').exists() or (DIR/'locked.json').exists()):
        raise ValueError('Already started')
    commit('locked.json',obj,create)
    return sets


def empty():
    return dict(bank={},policy={k:'original' for k in FAMILIES})


def decide(changes):
    if changes['loss'] or changes['wrong']:
        return 'rollback'
    if len(changes['different_input'])>=6 and changes['gain']:
        return 'promote'
    return 'keep'


def gate(runner,n,items,left,right,arm,tag):
    jobs=[]
    for i,x in enumerate(items):
        pair=[(f'gate{n}_{tag}_{k}_'+x['id'],x,arm,s) for k,s in [('prev',left),('new',right)]]
        if inputs(x,arm,left)[-1]['request']==inputs(x,arm,right)[-1]['request']:
            continue
        jobs.extend(pair if i%2 else pair[::-1])
    rows=runner.batch(jobs)
    return [[r for r in rows if '_'+k+'_' in r['key']] for k in ('prev','new')]


def learn(runner,train,validation,live):
    state=empty()
    result={0:deepcopy(state)}
    history=[]
    tried=set()
    for start,n in zip(STEPS,STEPS[1:]):
        jobs=[('learn_'+x['id'],x,'D',state) for x in train[start:n]]
        if not start:
            history.extend(runner.batch(jobs[:1]))
            jobs=jobs[1:]
            print('Representative answer and grade checked',flush=True)
        history.extend(runner.batch(jobs))
        plan=deepcopy(state)
        proposals={}
        for f in FAMILIES:
            v=proposal(f,history,state['bank'].get(f,{}),runner.call,n)
            proposals[f]=v
            if v['status']=='candidate':
                plan['bank'][f]=v
        old,new=gate(runner,n,validation,state,plan,'D','answer')
        for f,v in proposals.items():
            if v['status']!='candidate':
                continue
            change=compare(*[[r for r in part if r['family']==f] for part in (old,new)])
            action=decide(change)
            if action =='promote':
                state['bank'][f]=deepcopy(v)
            v.update(action=action,changes=change)
        policy,trace=evidence_policy(train[:n],state['policy'])
        for f,k in policy.items():
            identity=(f,state['policy'][f],k,state['bank'].get(f,{}).get('id'))
            trace[f]['candidate']=k
            if identity in tried:
                trace[f]['reason']='already tested'
                policy[f]=state['policy'][f]
            elif k!=state['policy'][f]:
                tried.add(identity)
        alternative=dict(bank=state['bank'],policy=policy)
        l,r=gate(runner,n,validation,state,alternative,'D','retrieval')
        for f in policy:
            change=compare(*[[z for z in part if (z['family'] or 'other')==f] for part in (l,r)])
            action=decide(change)
            trace[f].update(proposed=policy[f],previous=state['policy'][f],action=action,changes=change)
            if action =='promote':
                state['policy'][f]=policy[f]
        result[n]=deepcopy(state)
        commit(f'stage{n}.json',dict(experience=history[start:n],proposals=proposals,search=trace,
                                  state=state,signature=digest(state)),live)
        print('Frozen',n,len(state['bank']),state['policy'],len(runner.call.ids),flush=True)
    return result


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
    states=learn(runner,data['train'],data['gate'],live)
    commit('checkpoints.json',{str(k):v for k,v in states.items()},live)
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
