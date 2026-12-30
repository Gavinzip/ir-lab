"""Additional retrospective replay, restricted to exact archived GPT input fingerprints."""
from collections import Counter
import json
from paired.experiment import library, audit, DIR as OLD, prepare, cases
from study.evidence import retrieve
from study.journal import request_hash
from .learn import load, MODEL
from .selectors import select


def archived_bank():
    # Original lessons and keywords are unchanged. Metadata only affects the router.
    state,scope=library()
    return [dict(state,id='history_A',family='effects',skill='both',
                 apply_when='Editing input and applying a filter or resetting its state',
                 avoid_when='Selecting a range of records for a report',avoid=['survey','ratings']),
            dict(scope,id='history_B',family='output',skill='both',
                 apply_when='Which selected items are visible or included and what details appear per item',
                 avoid_when='Editing a filter in a text box',avoid=['survey','ratings'])]


def replay():
    old={r['key']:r for r in audit()}
    grades=load(OLD/'grades.json')
    counts=Counter()
    details=[]
    for item in cases():
        q=item['id']
        docs=retrieve(item['question'],'v1')
        system,raw,info=prepare(item,docs,'off')
        lesson,trace=select(item['question'],info['skill'],archived_bank(),'hybrid')
        if not lesson:
            counts['skipped_questions']+=1
            continue
        counts['selected_questions']+=1
        payload=json.loads(raw)
        payload['lesson']=lesson['lesson']
        expected=request_hash(MODEL,system,json.dumps(payload,ensure_ascii=False,separators=(',',':')))
        for t in (1,2):
            prefix=f'{q}_{t}_'
            ref=prefix+'off'
            assert old[ref]['request']==request_hash(MODEL,system,raw)!=expected
            match=next((prefix+m for m in ['context','legacy'] if old[prefix+m]['request']==expected),None)
            row=dict(q=q,turn=t,source=lesson['source'],control=ref,treated=match,request=expected,trace=trace)
            details.append(row)
            if not match:
                counts['not_observed']+=1
                continue
            counts['observed']+=1
            for k in ['correct','grounded']:
                if grades[ref][k] is not None:
                    delta=grades[match][k]-grades[ref][k]
                    row[k]=delta
                    counts[k+'_'+['loss','tie','win'][delta+1]]+=1
    return dict(counts=dict(counts),details=details)


if __name__=='__main__':
    print(json.dumps(replay(),ensure_ascii=False,indent=2))
