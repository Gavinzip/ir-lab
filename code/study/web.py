"""Local, session-isolated practice. Official artefacts are always read-only."""
import json
import os
import secrets
import time
from pathlib import Path
from flask import Blueprint,abort,render_template,request,session,redirect,url_for
from qa.web import offline_checks
from .agent import generate
from .dataset import ROOT
from .evidence import retrieve
from .skill_router import route
from .memory import Store,atomic,select,reflect_payload,proposal
from .provider import OpenAI,PRICES,Unavailable

qa=Blueprint("qa",__name__)
HOME=Path.home()/".local"/"state"/"nuk-ir-1151"/"practice"
SAMPLES={"A01":"Clear 和 Apply 有什麼不同？","A04":"Wireshark 支援哪些壓縮格式？","H03":"重用記憶後，回答有變好嗎？"}


def landing(checks=False):
    model,missing=availability()
    case=request.args.get('example')
    if case and case not in SAMPLES:
        abort(404)
    data={}
    if case:
        record=read(ROOT/'runs'/'official'/(case+'.json'))
        answer=record['answers']['M3']
        control=record['answers']['M2']
        data=dict(case=case, control=control, same=control['text']==answer['text'],
                  delta=answer['usage']['input']-control['usage']['input'],
                  learned=next((r for r in Store(ROOT/'runs'/'official').read() if r['source']==case),None),
                  q=record['question'],docs=record['docs'],result=answer,skill=answer['skill'],
                  lesson=answer.get('lesson'),example=True)
    return render_template('finder.html',model=model,missing=missing,samples=SAMPLES,
                           checks=offline_checks() if checks else [],**data)


def read(p):
    return json.loads(p.read_text(encoding="utf8"))


def state():
    if "practice" not in session:
        session["practice"]=secrets.token_hex(16)
    return HOME/session["practice"]


@qa.before_request
def protect():
    if "csrf" not in session:
        session["csrf"]=secrets.token_hex(24)
    if request.method=="POST" and not secrets.compare_digest(
        request.form.get("csrf","").encode(),session["csrf"].encode()):
        abort(400)


def availability():
    model=os.environ.get("IR_MODEL","")
    if model not in PRICES:
        return None,"尚未選定可用的 GPT 型號。"
    if not os.environ.get("OPENAI_API_KEY"):
        return model,"未載入專題金鑰。"
    try:
        if not 0<float(os.environ.get("IR_USD_LIMIT","0"))<=30:
            raise ValueError
    except ValueError:
        return model,"未設定有效的預算上限。"
    return model,None


@qa.route("/ask",methods=["GET","POST"])
@qa.route("/ask/learn",methods=["GET","POST"],endpoint="learn")
def ask():
    learning=request.endpoint=="qa.learn"
    if request.method=="GET" and not learning and not request.args.get('q'):
        return landing()
    folder=state()
    store=Store(folder)
    q=request.values.get("q","")
    method="M3" if learning else request.form.get("method","M2")
    docs=[]
    result=error=log=None
    model,missing=availability()
    status=200
    notice=None
    history=folder/"last.json"
    start=time.monotonic()
    elapsed=None
    rows=[]
    try:
        if method not in ("M2","M3"):
            raise ValueError("請選擇 M2 或 M3。")
        if learning:
            if not store.path.exists():
                store.create()
            rows=store.read()
            log=read(history) if history.exists() else None
        elif method=="M3":
            official=Store(ROOT/"runs"/"official")
            if official.seal.exists():
                rows=official.read()
            elif request.method=="POST":
                notice="未發布正式凍結記憶，本次 M3 使用空記憶。"
        if request.method=="POST":
            action=request.form.get("action","ask")
            if learning and action=="new":
                session.pop("practice",None)
                return redirect(url_for("qa.learn"),303)
            if action in ("ask","inspect"):
                docs=retrieve(q,"v1")
                elapsed=round((time.monotonic()-start)*1000,1)
                if action=="ask" and docs:
                    if missing:
                        raise Unavailable(missing)
                    qid="Q"+secrets.token_hex(5)
                    result=generate(OpenAI.project(model,"demo"),qid,q,method,docs,rows if method=="M3" else [])
                    if learning:
                        log=dict(id=qid,question=q,docs=docs,elapsed=elapsed,result=result)
                        atomic(history,log)
                        return redirect(url_for("qa.learn"),303)
            elif learning and action in ("reflect","approve","skip"):
                if not log or log["id"]!=request.form.get("id") or "decision" in log:
                    abort(409)
                if action=="reflect":
                    if "update" in log or missing:
                        abort(409)
                    score=int(request.form.get("score","-1"))
                    feedback=request.form.get("feedback","").strip()
                    if score not in (0,1) or not 0<len(feedback)<=400:
                        raise ValueError("請選擇評分並提供 1 至 400 字回饋。")
                    system,user=reflect_payload(log["question"],log["result"]["text"],score,feedback,rows)
                    log.update(score=score,feedback=feedback)
                    atomic(history,log)
                    log["update"]=OpenAI.project(model,"demo").complete(system,user,log["id"],"update")
                else:
                    if "update" not in log:
                        abort(409)
                    log["decision"]=store.apply(log["id"],log["update"]["text"],log["question"],
                                                log["result"]["text"],action=="approve")
                atomic(history,log)
                return redirect(url_for("qa.learn"),303)
            else:
                abort(400)
        if learning and log and request.method=="GET" and not q:
            q,docs,result,elapsed=log["question"],log["docs"],log["result"],log["elapsed"]
    except (OSError,KeyError,Unavailable):
        error="本次未能取得完整回答。請檢查模型、帳號與預算，再重新送出。"
        status=503
    except ValueError:
        error="輸入或資料未通過驗證。問題須為 1 至 512 個可列印字元，評分需附簡短回饋。"
        status=400
    skill,rule,signal=route(q,docs)
    lesson=result["lesson"] if result else (select(q,rows) if docs and method=="M3" else None)
    return render_template("finder.html",q=q,method=method,model=model,missing=missing,learning=learning,
        docs=docs,result=result,elapsed=elapsed,error=error,notice=notice,rule=rule,signal=signal,
        samples=SAMPLES,skill=skill,lesson=lesson,rows=rows,log=log),status


@qa.get("/ask/results")
def results():
    return landing()


@qa.post('/ask/recommend')
def recommend():
    from .explore import MODEL, generate
    import re
    if availability()!=(MODEL,None):
        return dict(status='unavailable',items=[])
    revision=request.form.get('revision','')
    if not re.fullmatch('[0-9a-f]{32}',revision):
        abort(400)
    try:
        return generate(json.loads(request.form.get('events','')),revision)
    except ValueError:
        abort(400)
