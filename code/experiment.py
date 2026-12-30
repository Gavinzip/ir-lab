"""Sequential, supervised evaluation. The CLI never overwrites an existing run."""
import argparse
import hashlib
import json
from pathlib import Path

from qa import memory
from qa.engine import answer, retrieve
from qa.local import SETTINGS

ROOT = memory.ROOT


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n", encoding="utf8")


def verify():
    for line in (ROOT/"protocol.sha256").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if hashlib.sha256((ROOT.parent/name).read_bytes()).hexdigest() != digest:
            raise ValueError("Protocol changed: "+name)


def grade(item, results):
    print(item["reference"])
    for row in results:
        print(row["method"], row["validation"], row["text"])
    while True:
        scores = input("Correct M1 M2 M3 + grounded M2 M3 (e.g. 01111 or 111--): ").strip()
        if len(scores)!=5 or not set(scores[:3]) <= set("01"):
            continue
        if not item["answerable"] and scores[3:] == "--":
            break
        if item["answerable"] and set(scores[3:]) <= set("01") and all(
            scores[i+2]=="0" or (scores[i]=="1" and results[i]["validation"]=="valid") for i in (1,2)):
            break
    for i, row in enumerate(results):
        row["correct"] = int(scores[i])
        row["grounded"] = int(scores[i+2]) if i and item["answerable"] else None
    return input("Evidence review / M3 feedback: ").strip()


def run(out):
    verify()
    out.mkdir(parents=True, exist_ok=False)
    save(out/"memory.json", [])
    save(out/"settings.json", SETTINGS)
    for phase in ("adapt","held"):
        verify()
        if phase == "held":
            frozen = (out/"memory.json").read_bytes()
            (out/"frozen.sha256").write_text(hashlib.sha256(frozen).hexdigest()+"\n")
        for item in json.loads((ROOT/"dataset"/(phase+".json")).read_text()):
            qid, q = item["id"], item["question"]
            print(qid, q, flush=True)
            docs = retrieve(q)
            rows = memory.load(out/"memory.json")
            results = [answer(qid,q,"M1"), answer(qid,q,"M2",docs), answer(qid,q,"M3",docs,rows)]
            record = dict(id=qid, phase=phase, answers=results)
            path = out/(qid+".json")
            save(path, record)
            print("Review excerpts with python code/experiment.py --show",qid)
            feedback = record["review"] = grade(item, results)
            save(path, record)
            if phase == "adapt":
                proposal = memory.reflect(item, results[2]["text"], results[2]["correct"], feedback, rows)
                print(proposal)
                reason = memory.merge(rows, qid, proposal["text"], lambda obj:
                    input("Reusable, safe, nonduplicate, no facts? Type yes to approve: ")=="yes")
                action = "ADD" if reason == "added" else "SKIP"
                print(action, reason)
                if action=="ADD":
                    save(out/"memory.json", rows)
                record["update"] = dict(**proposal, action=action, reason=reason)
                save(path, record)
            elif (out/"memory.json").read_bytes() != frozen:
                raise RuntimeError("Frozen memory changed")
    verify()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--run", type=Path)
    args.add_argument("--show")
    cfg = parser.parse_args()
    if cfg.show:
        for name in ("adapt","held"):
            for item in json.loads((ROOT/"dataset"/(name+".json")).read_text()):
                if item["id"]==cfg.show:
                    for doc in retrieve(item["question"]):
                        print(doc["id"],doc["title"],doc["excerpt"])
    else:
        run(cfg.run)
