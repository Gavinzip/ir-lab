"""Evaluation-only reader. Never place annotations into an answering prompt."""
import csv
from pathlib import Path
import search

ROOT = Path(__file__).resolve().parents[2] / "study"


def questions(split):
    docs = search.load_index()["docs"]
    with (ROOT / "data" / (split + ".tsv")).open(encoding="utf8") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    if len(rows) != {"dev": 40, "independent": 24, "adapt": 4, "held": 4}[split]:
        raise ValueError("Unexpected question count")
    if any(r.get("route") not in {"general","comparison","none"} for r in rows):
        raise ValueError("Route label missing")
    assert len({r["id"] for r in rows}) == len({r["question"].casefold() for r in rows}) == len(rows)
    for r in rows:
        anchors = []
        if r["anchors"] != "-":
            for part in r["anchors"].split("|"):
                number, phrase = part.split(":", 1)
                i = int(number)
                assert phrase and phrase.casefold() in docs[i]["text"].casefold(), (r["id"], phrase)
                anchors.append((f"D{i:03d}", phrase))
        assert bool(anchors) == (r["kind"] != "missing") and r["reference"]
        r.update(anchors=anchors, answerable=bool(anchors))
    return rows
