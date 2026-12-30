"""Indexed hosts and read-only, on-demand V6 replay. No credentials or writes."""
from functools import lru_cache
from urllib.parse import urlsplit, urlencode
from flask import request, render_template, abort
import search

NAMES={'www.kali.org':'Kali Linux','nmap.org':'Nmap','docs.metasploit.com':'Metasploit',
       'gtfobins.org':'GTFOBins','www.wireshark.org':'Wireshark','frida.re':'Frida','docs.mitmproxy.org':'mitmproxy'}
LABELS=dict(A='原始摘錄',B='整句摘錄',C='標題補排')

@lru_cache(maxsize=1)
def catalog():
    groups={host:[] for host in NAMES}
    for i,d in enumerate(search.load_index()['docs']):
        groups.setdefault(urlsplit(d['url']).hostname,[]).append((i,d['title'] or d['url']))
    return [(NAMES.get(h,h),docs) for h,docs in groups.items() if docs]

@lru_cache(maxsize=1)
def history():
    from memory_v6.bank import DIR,load
    return {r['id']:r['question'] for r in load(DIR/'episodes.json')}

def orbit():
    from memory_v6.router import ARMS,excerpts,predict,snapshot,STEPS
    from qa.engine import validate
    from memory_v6.bank import DIR
    if not (DIR/'episodes.json').exists():
        abort(503)
    qs=history()
    q=request.args.get('q',qs['R01']).strip()
    stage=request.args.get('n','100')
    if stage not in {str(v) for v in STEPS}:abort(400)
    n=int(stage)
    try:validate(q)
    except ValueError:
        return render_template('orbit.html',q=q[:512],error='請輸入 1 至 512 個可列印字元。',questions=qs),400
    if not (DIR/'checkpoints.json').exists():
        return render_template('orbit.html',q=q,error='尚未完成五個學習階段，請稍後再試。',questions=qs),503
    choices={k:predict(q,snapshot(k)) for k in STEPS}
    pick=choices[n]
    arm=request.args.get('arm',pick['arm'])
    if arm not in ARMS:abort(400)
    docs=[d for d in excerpts(q,ARMS[arm]) if d['excerpt']]
    item=next((k for k,v in qs.items() if q==v and k.startswith(('R','S'))),None)
    records=[]
    if item and (item.startswith('R') or n==100):
        tag='curve' if item.startswith('R') else 'final'
        for group in (['D',arm] if arm==pick['arm'] else [arm]):
            for t in (1,2):
                row=answers()[f'{tag}{n}_{item}_{t}_{group}']
                if row['policy']!=ARMS[arm]:abort(500)
                records.append(row)
    return render_template('orbit.html',item=item,records=records,q=q,choices=choices,n=n,arm=arm,pick=pick,labels=LABELS,
           questions=qs,docs=docs,back=urlencode(dict(q=q,n=n,arm=arm)))

@lru_cache(maxsize=1)
def answers():
    from memory_v6.bank import load,DIR
    return {r['key']:r for r in load(DIR/'episodes.json') if r['key'].startswith(('curve','final'))}


def preview():
    q=request.args.get('q','').strip()
    if not q or len(q)>512:abort(400)
    from reading import locate,encode
    result=search.search(q)
    docs=search.load_index()['docs']
    matches=result['results']
    return dict(hits=[h['doc_id'] for h in matches],terms=result['terms'],
                positions={h['doc_id']:encode(locate(docs[h['doc_id']]['text'],h['snippet'],q))
                           for h in matches})
