"""Read-only joins between recorded evidence and the indexed source text."""
from functools import lru_cache
import re
from flask import abort, render_template, request, url_for
import search
from atlas import LABELS, answers
from memory_v6.bank import DIR, load
from memory_v6.router import STEPS
from memory_v3.trial import digest

TOKEN = re.compile(r"[a-z0-9]+")
STOP = set("the and with for that are this from into its what how have does which can use".split())


def words(text):
    return {w for w in TOKEN.findall(text.lower()) if len(w)>2} - STOP


def locate(body, excerpt, claim):
    """Rank verbatim spans only. Ellipses can join distant parts of the document."""
    focus = words(claim)
    spans = []
    for block in re.split(r"\s*…\s*|\.{3,}", excerpt):
        offset = body.find(block) if block else -1
        for m in re.finditer(r".+?(?:[.!?](?=\s)|$)",block,re.S):
            line = m.group().strip()
            if len(line)<10:
                continue
            start = offset + m.start() + len(m.group())-len(m.group().lstrip()) if offset>=0 else body.find(line)
            if start<0 or (offset<0 and body.count(line)>1):
                continue
            match = words(line) & focus
            if match:
                spans.append((sum(1+min(10,len(w))/10 for w in match),start,len(line)))
    chosen=[]
    for _,s,n in sorted(spans,key=lambda row:(-row[0],row[1])):
        if not any(s<a+b and a<s+n for a,b in chosen):
            chosen.append((s,n))
        if len(chosen)==6:
            break
    return chosen


def source_link(doc, claim, *, exact=False):
    ident = int(doc['id'][1:])
    original = search.load_index()['docs'][ident]
    text = original['text']
    snippet = doc['excerpt']
    spans = []
    if exact and snippet and snippet in text:
        spans = [(text.index(snippet),len(snippet))]
    elif not exact and doc.get('url') == original['url']:
        spans = locate(text,snippet,claim)
    return url_for('document',doc_id=ident,find=encode(spans),_anchor='passage' if spans else None)


def encode(spans):
    return ','.join(f'{i}-{n}' for i,n in spans) or None


def highlights(text, spec):
    if not spec:
        return []
    if not re.fullmatch(r'\d{1,8}-\d{1,6}(?:,\d{1,8}-\d{1,6}){0,5}',spec):
        abort(400)
    spans=[]
    for token in spec.split(','):
        i,n=map(int,token.split('-'))
        if n<1 or i+n>len(text) or any(i<b and a<i+n for a,b,_ in spans):
            abort(400)
        spans.append((i,i+n,len(spans)+1))
    return sorted(spans)


@lru_cache(maxsize=1)
def sources():
    return load(DIR/'sources.json')


@lru_cache(maxsize=1)
def anchors():
    out={}
    for line in (DIR/'challenges.txt').read_text().splitlines():
        case,question,*targets=line.split('|')
        if case.startswith('R'):
            out[case]=[dict(id='D'+t.split(':',1)[0],excerpt=t.split(':',1)[1]) for t in targets if t!='-']
    return out


def view(case,stage,turn):
    row=answers()[f'curve{stage}_{case}_{turn}_D']
    docs=sources()[row['evidence']]
    if digest(docs)!=row['evidence']:
        abort(500)
    flags=[any(d['id']==a['id'] and a['excerpt'] in d['excerpt'] for d in docs) for a in anchors()[case]]
    return dict(row=row,docs=docs,flags=flags,stage=stage,arm=row['decision']['arm'])


def growth():
    case=request.args.get('case','R01')
    stage=request.args.get('stage','100')
    turn=request.args.get('round','1')
    if case not in anchors() or stage not in {str(n) for n in STEPS if n} or turn not in ('1','2'):
        abort(400)
    turn,stage=int(turn),int(stage)
    before,after=view(case,0,turn),view(case,stage,turn)
    changes={k:answers()[f'curve{stage}_{k}_{turn}_D']['correct']-
               answers()[f'curve0_{k}_{turn}_D']['correct'] for k in anchors()}
    return render_template('growth.html',case=case,turn=turn,stage=stage,steps=STEPS[1:],
        before=before,after=after,labels=LABELS,targets=anchors()[case],changes=changes)
