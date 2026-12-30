"""Read-only presentation helpers for the course UI. Generation and scoring stay frozen."""
import json
import re
import search
from flask import request, render_template
from study.dataset import ROOT
from study.evidence import retrieve
from qa.web import EXAMPLES as EXAMPLES_LIVE
from study.skill_router import GENERAL, COMPARE, instructions, route

RUN = ROOT / "runs" / "official"


def records():
    return [json.loads(p.read_text()) for p in sorted(RUN.glob("[AH]0[1-4].json"))]


def skills():
    q = request.args.get("q", "").strip()
    docs, error = [], None
    if q:
        try:
            docs = retrieve(q, "v1")
        except ValueError:
            error = "請輸入 1 到 512 個可列印字元。"
    return render_template("skills.html", q=q, docs=docs, selected=route(q,docs),
                           examples=EXAMPLES_LIVE, error=error,
                           guides=[(n,instructions(n)) for n in (GENERAL,COMPARE)])


def install(app):
    from paired.views import compare
    app.add_url_rule("/ask/results/compare", "compare", compare)
    app.add_template_filter(lesson_text)
    app.add_template_filter(cited_segments)
    app.add_url_rule("/ask/skills", "skills", skills)
    app.jinja_env.globals.update(
        study_records=records,
        index_size=lambda: search.load_index()["N"],
        study_metrics=lambda: json.loads((ROOT/"records"/"results.json").read_text()))


def lesson_text(text):
    try:
        return json.loads(text)["lesson"]
    except (TypeError, ValueError, KeyError):
        return text


def cited_segments(text, documents):
    """Only link references present in the recorded retrieval. Jinja escapes all text."""
    known = {d["id"] for d in documents}
    for part in re.split(r"(\[D[0-9]+\])", text):
        ident = part[1:-1]
        yield part, ident if part.startswith("[") and ident in known else None
