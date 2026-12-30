"""Read-only, fixed-index retrieval. No question rewriting or gold labels."""
from itertools import pairwise
from urllib.parse import urlsplit

import search
from preprocess import tokenize
from qa.engine import SNAPSHOT, validate, excerpt as original


def passage(text, query, mode, idf):
    if mode == "v1":
        return original(text, query)
    if mode == "lead" or (mode in ("split", "diverse") and len(text.split()) <= 150):
        return " ".join(text.split()[:150])[:1500]
    if mode in ("split", "diverse"):
        words = text.split()
        n, width = (1, 94) if mode == "split" else (2, 46)
        windows = [(0, 55)]
        wanted = set(tokenize(query))
        for _ in range(n):
            options = []
            for start in sorted({*range(55, len(words)-width+1, 12), len(words)-width}):
                if any(start < b and start+width > a for a, b in windows):
                    continue
                terms = set(tokenize(" ".join(words[start:start+width])))
                common = wanted & terms
                options.append((sum(idf.get(t,0) for t in sorted(common)), -start, common))
            if not options:
                break
            _, pos, covered = max(options)
            windows.append((-pos, -pos+width))
            wanted -= covered
        return " … ".join(" ".join(words[a:b]) for a,b in sorted(windows))[:1500]
    size = {"weighted": 150, "compact": 100, "phrase": 150}[mode]
    tokens = tokenize(query)
    pairs = set(pairwise(tokens))
    wanted = set(tokens)
    words = text.split()
    last = max(0, len(words) - size)

    def value(start):
        section = " ".join(words[start:start+size])[:1500]
        terms = tokenize(section)
        common = sorted(wanted.intersection(terms))
        weight = sum(idf.get(t, 0) for t in common)
        proximity = len(pairs.intersection(pairwise(terms)))
        return (weight + (0 if mode == "weighted" else 2 * proximity), -start, section)

    return max(value(i) for i in [*range(0, last, 20), last])[2]


def retrieve(query, mode):
    validate(query)
    index = search.load_index()
    if index["collection_sha256"] != SNAPSHOT or index["N"] != 980:
        raise RuntimeError("Corpus mismatch")
    hits = search.search(query, top_k=5, model="tfidf")["results"]
    if len(hits) > 5:
        raise ValueError("Retrieval limit")
    documents = []
    for h in hits:
        i = h["doc_id"]
        source = index["docs"][i]
        link = urlsplit(source["url"])
        if link.scheme not in {"http", "https"} or not link.hostname or link.username is not None:
            raise ValueError("Invalid document URL")
        documents.append(dict(id=f"D{i:03d}", title=source["title"], url=source["url"],
                              excerpt=passage(source["text"], query, mode, index["idf"]),
                              score=h["score"]))
    return documents
