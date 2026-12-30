"""Offline checks for the captured run only. Does not access credentials or send requests."""
from pathlib import Path
import json,re
from study.agent import assemble,validate_answer
from study.evidence import retrieve
from study.memory import proposal,select
from study.provider import PRICES
from hashlib import sha256
from decimal import Decimal
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
if not __debug__:
    raise SystemExit("Assertions required")


def record(name):
    return json.loads((HERE/(name+'.json')).read_text())
# The captured digest covers two empty runtime locks, omitted in the portable archive.
base=Path("study/runs/official")
paths={p.as_posix():sha256(p.read_bytes()).hexdigest() for p in base.rglob("*") if p.is_file()}
for lock in (".lock",".runlock"):
    paths.setdefault((base/lock).as_posix(),sha256(b"").hexdigest())
digest=sha256("".join(sorted(f"{v}  {k}\n" for k,v in paths.items())).encode()).hexdigest()
assert digest==record("baseline")["official"]
a,b=record('learn'),record('reuse')
ledger=record('usage')
assert [c['method'] for c in ledger]==['M2','M3','update','M3']
for c in ledger:
    u=c['usage']
    assert c['status']=='ok' and c['model']=='gpt-6.3-astra'
    x,y,z=PRICES[c['model']]
    assert u['input']+u['output']==u['total']
    assert (u['input']-u['cached'])*x+u['cached']*y+u['output']*z==c['nanousd']
for item,c in [(a,ledger[1]),(b,ledger[3])]:
    r=item['result']
    assert c['qid']==item['id'] and c['usage']==r['usage']
    assert retrieve(item['question'],'v1')==item['docs']
    assert validate_answer(r['text'],item['docs'],'M3')==('valid',r['cited'])
    assert r['text'] in (HERE/('04-practice.txt' if item==a else '10-reuse.txt')).read_text()
assert ledger[2]['qid']==a['id'] and ledger[2]['usage']==a['update']['usage']
lesson,reason=proposal(a['update']['text'],[],a['id'],a['question'],a['result']['text'])
assert reason=='candidate' and a['decision']==['ADD','L1'] and not a['result']['lesson']
assert a['id']!=b['id'] and a['question']!=b['question']
assert a['memory']==b['memory']==[lesson] and b['result']['lesson']==lesson
assert lesson['source']==a['id'] and 'compare' in b['result']['memory_cues']
_,user,info=assemble(b['id'],b['question'],'M3',b['docs'],b['memory'])
assert json.loads(user)['lesson']==lesson['lesson'] and info['lesson']==lesson
general=(HERE/'01-general.txt').read_text()
q='Who converted the Wireshark guide from DocBook/XML to AsciiDoc?'
assert 'Gerald Combs' in general and '[D029]' in general
assert any(d['id']=='D029' and 'Gerald Combs' in d['excerpt'] for d in retrieve(q,'v1'))
assert q in (HERE/'09-control.txt').read_text() and select(q,[lesson]) is None
assert '未命中' in (HERE/'09-control.txt').read_text()
assert all((HERE/f).exists() for f in re.findall(r'\]\(([^)]+)\)',(HERE/'INDEX.md').read_text()) if not f.startswith('http'))
assert digest==a['official']==b['official']
assert len([row for row in record("network") if row["method"]=="POST"])==6
assert all(200<=row["status"]<400 for row in record("network"))
research=json.loads((ROOT/'study/records/results.json').read_text(),parse_float=Decimal)['total']
prior=json.loads((ROOT/'study/records/v22-demo.json').read_text())['ledger']
base_cost=int(research['usd']*10**9)+sum(row['nanousd'] for row in prior)
assert base_cost==record('baseline')['nanousd']
total_calls=research['success']+len(prior)+len(ledger)
amount=sum(row['nanousd'] for row in ledger)
tokens=sum(row['usage']['total'] for row in ledger)
assert (total_calls,tokens,amount,base_cost+amount)==(877,5357,49288000,3494974220)
print("GPT practice verified",len(ledger),"calls",tokens,"tokens",amount/1e9,"USD")
print("With research and both demos",total_calls,"calls",(base_cost+amount)/1e9,"USD")
