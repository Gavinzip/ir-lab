"""Post hoc only. Reuse original judgments. Never overwrite the locked V6 scores."""
from collections import Counter
import json,re
from pathlib import Path
from study.agent import validate_answer
from memory_v6.bank import DIR,load
from memory_v6.report import csvtext


def validate_literal(text,docs):
    # Ignore only a single bracket glyph quoted exactly as in a supplied, cited passage.
    ids=set(re.findall(r"\[(D[0-9]{3})\]",text))
    def replace(m):
        if any(d['id'] in ids and m.group() in d['excerpt'] for d in docs):
            return 'glyph'
        return m.group()
    return validate_answer(re.sub('“[\\[\\]]”',replace,text),docs,'M3')


def audit():
    docs=[dict(id='D398',excerpt='a dim “]”')]
    assert validate_literal('A dim “]” [D398]',docs)[0]=='valid'
    for text in ('A dim “]”','A dim “]” [D999]','A dim ] [D398]','A dim “]” [D398] [x]','“[” [D398]','“]” D999 [D398]'):
        assert validate_literal(text,docs)[0]=='invalid'
    rows=load(DIR/'episodes.json')
    sources=load(DIR/'sources.json')
    counts=Counter()
    changed=[]
    for r in rows:
        status,ids=validate_literal(r['answer'],sources[r['evidence']])
        extra=0
        if r['status']!=status:
            assert r['status']=='invalid' and status=='valid' and r['id']=='S02'
            g=json.loads(load(DIR/'calls'/(r['judge']+'-update.json'))['result']['text'])
            assert g['correct'] and g['supported'] and r['correct'] and r['grounded']==0
            extra=1
            changed.append(dict(key=r['key'],before=0,sensitivity=1,citation=' '.join(ids),judge=r['judge']))
        if r['key'].startswith('final100'):
            counts[r['arm']]+=(r['grounded'] or 0)+extra
    assert len(changed)==8 and [counts[k] for k in 'ABCD']==[18,20,18,18]
    return csvtext(changed)


if __name__=='__main__':print(audit(),end='')
