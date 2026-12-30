import hashlib
import json
import re
from urllib.parse import urlsplit

import search
from preprocess import tokenize
from . import memory, skill_router
from .local import complete

ABSTAIN = "Insufficient evidence."
COMMON = ('Answer in English, in at most 80 words of plain text, without a preamble. '
          'If unable to answer, return exactly "Insufficient evidence."')
SNAPSHOT = "f455264f04f5512863299f84b73e76f33004449ffc2f87c36512a4ff38020094"


def validate(q):
    if not isinstance(q, str) or not q.strip() or len(q) > 512 or not q.isprintable():
        raise ValueError("請輸入 1 至 512 個可列印字元。")


def excerpt(text, q):
    words = text.split()
    terms = set(tokenize(q))
    # Deterministic, overlapping contiguous windows; ties favor the earliest passage.
    starts = range(0, max(1, len(words)-149), 40)
    spans = [" ".join(words[i:i+150]) for i in starts]
    spans.append(" ".join(words[-150:]))
    return max(spans, key=lambda s: len(terms.intersection(tokenize(s))))[:1500]


def retrieve(q):
    validate(q)
    index = search.load_index()
    if index["collection_sha256"] != SNAPSHOT:
        raise RuntimeError("Wrong corpus")
    docs = []
    for hit in search.search(q, top_k=5, model="tfidf")["results"]:
        key = hit["doc_id"]
        row = index["docs"][key]
        link = urlsplit(row["url"])
        if link.scheme not in {"http","https"} or not link.hostname or link.username is not None:
            raise ValueError("Unsafe source")
        docs.append(dict(id=f"D{key:03d}", title=row["title"], url=row["url"],
                         excerpt=excerpt(row["text"], q)))
    return docs


def citations(text, docs):
    ids = re.findall(r"\[(D[0-9]{3})\]", text)
    remaining = re.sub(r"\[D[0-9]{3}\]", "", text)
    if text == ABSTAIN:
        return "abstain", []
    if (not ids or set(ids) - {d["id"] for d in docs}
            or re.search(r"[\[\]]|\bD\d+|https?://", remaining, re.I)):
        return "invalid", []
    return "valid", list(dict.fromkeys(ids))


def answer(qid, q, method, docs=(), rows=()):
    validate(q)
    if method not in ("M1","M2","M3") or len(docs)>5 or (method=="M1" and docs) or (method!="M3" and rows):
        raise ValueError("Invalid configuration")
    skill = skill_router.route(q, docs)
    lesson = memory.select(q, rows) if method=="M3" and docs else None
    system, user = COMMON, q
    if method != "M1":
        system += "\n" + (skill_router.HERE / "context.md").read_text().format(qid=qid)
        system += "\n" + skill_router.instructions(skill)
        payload = dict(question=q, documents=docs)
        if lesson:
            payload["lesson"] = lesson["lesson"]
        user = json.dumps(payload, ensure_ascii=False)
    result = complete(system, user)
    check, ids = citations(result["text"], docs) if method!="M1" else ("direct", [])
    if result["finish"]!="stop" or not 0 < len(result["text"].split()) <= 80:
        check, ids = "invalid", []
    return dict(**result, method=method, qid=qid, skill=skill, memory=lesson and lesson["id"],
                documents=[d["id"] for d in docs], validation=check, cited=ids,
                evidence_sha256=hashlib.sha256(json.dumps(docs).encode()).hexdigest())
