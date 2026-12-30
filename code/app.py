"""One product surface: a grounded answer or ranked documents from the same index."""
import secrets
from urllib.parse import urlencode
from flask import Flask, request, render_template, abort, url_for, redirect

import search
import reading
from snippets import highlight
from study import web
from lab_views import cited_segments, lesson_text

app = Flask(__name__)
app.secret_key = secrets.token_bytes(32)
app.config.update(SESSION_COOKIE_SAMESITE="Strict", SESSION_COOKIE_HTTPONLY=True,
                  MAX_CONTENT_LENGTH=16384, TRUSTED_HOSTS=["127.0.0.1","localhost","::1"])
app.register_blueprint(web.qa)
app.add_template_filter(cited_segments)
app.add_template_filter(lesson_text)
app.jinja_env.globals.update(source_link=reading.source_link, index_size=lambda: search.load_index()["N"])
@app.after_request
def page_policy(response):
    if request.endpoint != "static":
        response.cache_control.no_store = True
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
    return response


@app.get("/")
def home():
    if 'q' not in request.args and request.args.get('mode')!='baseline':
        web.protect()
        return web.landing()
    web.protect()
    q=request.args.get('q','').strip()
    if len(q)>512:
        return render_template("finder.html",keyword=True,q=q[:512],error="請輸入 512 字以內的關鍵字。"),400
    data=search.search(q)
    docs=search.load_index()['docs']
    for h in data["results"]:
        i=h["doc_id"]
        h["id"]=f"D{i:03d}"
        h["excerpt"]=h["snippet"]
        h["snippet_html"]=highlight(h["snippet"],set(data["terms"]))
        h["href"]=url_for('document',doc_id=i,back=urlencode(dict(q=q)),
                           find=reading.encode(reading.locate(docs[i]['text'],h['snippet'],q)))
    return render_template("finder.html",q=q,keyword=True,hits=data["results"])


@app.get("/documents/<int:doc_id>")
def document(doc_id):
    index=search.load_index()
    if doc_id>=index["N"] or request.args.get("collection","course")!="course":
        abort(404)
    doc=index["docs"][doc_id]
    params=request.args.get("back")
    return render_template("document.html",doc=doc,doc_id=doc_id,num_indexed=index["N"],
                           back=url_for("home")+("?"+params if params else ""),
                           spans=reading.highlights(doc["text"],request.args.get("find")))


@app.get("/evaluation")
def evaluation():
    web.protect()
    return web.landing(checks=True)


@app.get("/growth")
@app.get("/v6")
@app.get("/ask/skills")
@app.get("/ask/results/compare")
def retired():
    return redirect(url_for('home'),303)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
