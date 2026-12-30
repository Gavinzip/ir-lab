import http.client
import json
from flask import Blueprint, render_template, request
from . import memory
from .engine import answer, retrieve, citations

qa = Blueprint("qa", __name__)
EXAMPLES = [
    ("一般題", "What was the original name of Wireshark and when was version 0.2.0 released?"),
    ("比較題", "Compare the Stable and Old Stable releases in the Wireshark release life cycle."),
    ("無相符文件", "zxqvnukzero?"),
]


def offline_checks():
    docs = [{"id":"D285"}]
    cases = [("Test [D285].","valid"), ("Test [D999].","invalid")]
    return [dict(sample=t, expected=e, actual=citations(t,docs)[0]) for t,e in cases]


@qa.route("/ask", methods=["GET","POST"])
def ask():
    query = request.values.get("q","")
    method = request.form.get("method","M3")
    result = lesson = error = None
    docs = []
    status = 200
    if request.method == "POST":
        try:
            if method not in ("M2","M3"):
                raise ValueError("請選擇 M2 或 M3。")
            docs = retrieve(query)
            rows = memory.load() if method=="M3" and docs else []
            result = answer("Live",query,method,docs,rows)
            lesson = next((r for r in rows if r["id"]==result["memory"]),None)
        except (json.JSONDecodeError, KeyError, OSError, RuntimeError, http.client.HTTPException):
            error, status = "問答服務未完成。請確認本機模型、索引及記憶檔已就緒，再送出問題。", 503
        except ValueError as exc:
            error, status = str(exc), 400
    return render_template("ask.html", q=query, method=method, docs=docs, result=result,
                           lesson=lesson, error=error, examples=EXAMPLES, tests=offline_checks()), status
