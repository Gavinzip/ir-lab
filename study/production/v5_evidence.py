"""Post-run diagnostics for localization, paired gains and possible grader disagreements."""
import sys, json, re, csv
from collections import Counter
from memory_v5.trial import DIR,verify,load,STEPS,digest
from memory_v5.report import csvtext
from memory_v5.bank import family,prior,questions
from memory_v5.retrieval import terms

def punctuation():
    from memory_v4.learning import screen
    data=[]
    history={}
    for n in STEPS[1:]:
        s=load(DIR/f'stage{n}.json')
        history.update({r['id']:r for r in s['experience']})
        for f,g in s['proposals'].items():
            if g['status']!='invalid_form':continue
            text=g['lesson']
            modified=re.sub(r"(?<=[A-Za-z])['’](?=s\b)",'',text)
            examples=[history[k] for k in g['sources']]
            assert screen(text,examples)=='invalid_form'
            data.append(dict(stage=n,family=f,original=text,screen_after_removing_apostrophe=screen(modified,examples)))
    return data


def build():
    splits=verify()
    rows=load(DIR/'episodes.json')
    db=load(DIR/'sources.json')
    byid={r['key']:r for r in rows}
    old=sum(prior().values(),[])+sum((questions(p) for p in ['adapt','held','dev','independent']),[])
    old={r['id']:r['question'] for r in old}
    manifest=[]
    for kind,items in splits.items():
        for item in items:
            q=set(terms(item['question']))
            def sim(k):
                v=set(terms(old[k]))
                return len(q&v)/len(q|v)
            best=max(old,key=sim)
            manifest.append(dict(split=kind,id=item['id'],family=family(item['question']),
                        question=item['question'],targets=json.dumps(item['anchors'],ensure_ascii=False),
                        closest_id=best,closest_question=old[best],token_jaccard=round(sim(best),4)))
    items={i['id']:i for group in splits.values() for i in group}
    index=[]
    for k,r in byid.items():
        docs=db[r['evidence']]
        assert digest(docs)==r['evidence']
        anchors=items[r['id']]['anchors']
        missing=[]
        for d,t in anchors:
            fragment=next((row['excerpt'] for row in docs if row['id']==d),'')
            if t.casefold() not in fragment.casefold():
                missing.append(d+' '+t)
        assert (not missing)==(r['coverage'] in ['complete',None])
        flags=[]
        if anchors:
            if r['grounded'] and missing:flags.append('alternate_text')
            if not missing and r['status']=='abstain':flags.append('inspect_context')
            if r['status']!='abstain' and not r['grounded']:flags.append('inspect_grade')
        if not anchors and not r['correct']:flags.append('unsupported_answer')
        code=digest([k,r['answer'],r['request']])[:16]
        index.append(dict(code=code,key=k,id=r['id'],status=r['status'],grounded=r['grounded'],
                          target_count=len(anchors),matched=len(anchors)-len(missing),
                          missing=' / '.join(missing),review=' '.join(flags)))
    outcomes=[]
    for tag,part in [(f'curve{n}','curve') for n in STEPS]+[('final100','final')]:
        for x in splits[part]:
            a=x['id']
            scores={}
            for arm in 'ABCD':
                pair=[byid[f'{tag}_{a}_{t}_{arm}'] for t in [1,2]]
                assert pair[0]['request']==pair[1]['request']
                scores[arm]=pair[0]['request'],sum(r['grounded'] or 0 for r in pair),sum(r['correct'] for r in pair)
            for left in 'ABC':
                p,v,c=scores[left]
                q,w,g=scores['D']
                outcomes.append(dict(stage=tag,comparison=left+'D',id=a,answerable=int(bool(x['anchors'])),
                              changed_input=int(q!=p),left=v,right=w,delta_grounded=w-v,delta_correct=g-c))
    return {'punctuation.csv':punctuation(),'questions.csv':manifest,'evidence_check.csv':index,'by_question.csv':outcomes}

if __name__=='__main__':
    for name,rows in build().items():
        text=csvtext(rows)
        target=DIR/name
        if sys.argv[1:]==['--write'] and not target.exists():
            target.write_text(text)
        assert target.read_bytes()==text.encode()
        print(name,len(rows))
        if name=='evidence_check.csv':
            print('Advisory flags only',dict(Counter(r['review'] for r in rows)))
