import json
import sys
from qa.skill_router import route as legacy
from .dataset import questions
from .evidence import retrieve
from .skill_router import route, GENERAL, COMPARE


def evaluate(pilot):
    rows = []
    for item in questions("dev"):
        if pilot and item["id"] not in {"B18","B03","B38"}:
            continue
        q = item["question"]
        docs = retrieve(q,"v1")
        expected = {"general": GENERAL, "comparison": COMPARE, "none": None}[item["route"]]
        skill, rule, matched = route(q,docs)
        rows.append(dict(id=item["id"], expected=expected, original=legacy(q,docs),
                         actual=skill, rule=rule, matched=matched))
    return dict(n=len(rows), before=sum(r["original"]==r["expected"] for r in rows),
                after=sum(r["actual"]==r["expected"] for r in rows), records=rows)


if __name__ == "__main__":
    print(json.dumps(evaluate("--pilot" in sys.argv), indent=2))
