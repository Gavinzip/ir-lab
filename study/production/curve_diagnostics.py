"""Retrospective source coverage, no effect on model inputs or decisions."""
from memory_v4.bank import DIR,STEPS,coverage
from memory_v4.trial import verify,load,inputs
from memory_v4.report import csvtext
from memory_v4.retrieval import excerpts,POLICIES
import sys


def compute():
    info=verify()
    states=load(DIR/'checkpoints.json')
    out=[]
    for split in ['curve','final']:
        for item in info[split]:
            if not item['anchors']:
                continue
            choices={p:coverage(item,excerpts(item['question'],p)) for p in POLICIES}
            docs,_,_,meta=inputs(item,'D',states['100'])
            matches=[p for p,v in choices.items() if v=='complete']
            out.append(dict(question=item['id'],family=meta['family'],selected=meta['policy'],
                        observed=coverage(item,docs),possible=int(bool(matches)),**choices))
    return out


if __name__=='__main__':
    rows=compute()
    p=DIR/'posthoc.csv'
    buf=csvtext(rows)
    if sys.argv[1:]==['--write'] and not p.exists():
        p.write_text(buf)
    assert p.read_bytes()==buf.encode()
    for s in ['W','Z']:
        subset=[r for r in rows if r['question'].startswith(s)]
        print(s,sum(r['possible'] for r in subset),[r['question'] for r in subset if r['possible'] and r['observed']!='complete'])
