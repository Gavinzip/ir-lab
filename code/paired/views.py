"""Read-only joins for actual answers and pre-generation selector diagnostics."""
from flask import abort, request, render_template
from study.evidence import retrieve
from .experiment import BASE, ROOT, DIR, POLICIES, cases, load, prepare, library
from .selector import classify

LABELS={'M1':'直接回答','M2':'檢索與技能','M3':'再加記憶',
        'off':'不帶記憶','legacy':'原本選法','context':'情境篩選'}
TYPES={'none':'不取用','state':'編輯與生效','scope':'範圍與內容'}

def trace(source):
    if source=='state':
        r=load(ROOT/'runs/official/A01.json')
        return dict(id=r['id'],title='正式 A01',question=r['question'],answer=r['answers']['M3']['text'],
                    score=r['evaluation']['scores']['M3']['correct'],feedback=r['evaluation']['feedback'],
                    update=r['update'],lesson=library()[0],next='H03',other='scope',
                    note='H03 比較統計報表，沒有編輯欄。原本選法仍讀入這條提醒，兩份檢索回答逐字相同。')
    if source=='scope':
        r=load(BASE/'release-review/live-gpt/learn.json')
        next_row=load(BASE/'release-review/live-gpt/reuse.json')
        return dict(id=r['id'],title='第二輪練習',question=r['question'],answer=r['result']['text'],
                    score=r['score'],feedback=r['feedback'],update=r['update'],lesson=library()[1],
                    next=next_row['id'],other='state',note='顯示過濾器和封包圖分別引用 D403、D280。這次成功重用，未設無記憶對照。',reuse=next_row['result']['text'])
    abort(404)

def compare():
    available={r['id']:r for r in cases()}
    official={p.stem:load(p) for p in sorted((ROOT/'runs/official').glob('[AH]0?.json'))}
    key=request.args.get('q','A01')
    turn=request.args.get('round','1')
    if key not in available and key not in official or turn not in ('1','2'):
        abort(404)
    report=load(DIR/'summary.json')
    cols=[]
    if key in official:
        turn='1'
        r=official[key]
        question,docs=r['question'],r['docs']
        for method,a in r['answers'].items():
            source=a['lesson']
            cols.append(dict(label=LABELS[method],answer=a,score=r['evaluation']['scores'][method],
                kind=classify(source) if source else 'none',signals=a.get('memory_cues',[]),source=source and source['source']))
        default='state'
        reason=r['evaluation']['feedback']
    else:
        row=available[key]
        question=row['question']
        docs=retrieve(question,'v1')
        grades=load(DIR/'grades.json') if report.get('answers') else {}
        for policy in POLICIES:
            uid=f'{key}_{turn}_{policy}'
            info=prepare(row,docs,policy)[2]
            answer=load(DIR/'calls'/(uid+'-M3.json'))['result'] if uid in grades else None
            cols.append(dict(label=LABELS[policy],answer=answer,score=grades.get(uid),**info))
        default=next((c['kind'] for c in reversed(cols) if c['source']),'state')
        reason='預先標記的策略：'+TYPES[row['target']]+'。參考答案：'+row['answer']
    selected=request.args.get('source',default)
    return render_template('paired.html',key=key,turn=turn,trace=trace(selected),selected=selected,
        question=question,docs=docs,cols=cols,official=official,available=available,types=TYPES,
        reason=reason,report=report)
