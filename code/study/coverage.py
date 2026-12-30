"""Recompute per-item evidence availability without model calls."""
import argparse
import json
from .dataset import questions
from .evidence import retrieve


def measure(items, modes):
    summary = {}
    rows = {}
    for mode in modes:
        covered, found, total, words = [], 0, 0, 0
        for item in items:
            qid = item["id"]
            docs = retrieve(item["question"], mode)
            excerpts = {d["id"]: d["excerpt"].casefold() for d in docs}
            assert all(len(e.split()) <= 150 and len(e) <= 1500 for e in excerpts.values())
            evidence = rows.setdefault(qid, {"ids": list(excerpts)})
            assert evidence["ids"] == list(excerpts)
            words += sum(len(e.split()) for e in excerpts.values())
            targets = set(i for i, _ in item["anchors"])
            found += len(targets.intersection(excerpts))
            total += len(targets)
            missing = [p for i, p in item["anchors"] if p.casefold() not in excerpts.get(i, "")]
            evidence[mode] = missing if targets else None
            if targets and not missing:
                covered.append(qid)
        if mode == modes[0]:
            baseline = set(covered)
        summary[mode] = dict(source_hits=found, sources=total, all_anchors=len(covered),
                             answerable=sum(r["answerable"] for r in items), words=words,
                             gains=sorted(set(covered)-baseline), losses=sorted(baseline-set(covered)))
    return dict(summary=summary, items=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--lead", action="store_true")
    args = parser.parse_args()
    dataset = questions("dev")
    if args.pilot:
        dataset = [r for r in dataset if r["id"] in {"B01","B02","B03","B38"}]
    print(json.dumps(measure(dataset, ["v1","lead","split","diverse"] if args.lead else ["v1", "weighted", "phrase", "compact"]), ensure_ascii=False, indent=2))
