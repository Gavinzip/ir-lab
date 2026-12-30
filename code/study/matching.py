"""One optional lesson by keyword overlap. No identifiers or topic-specific rules."""
import re
from .skill_router import COMPARE, route


def matches(question, rows, variant):
    terms = set(re.findall(r"[a-z]+", question.lower()))
    if variant not in ("literal", "comparison", "task"):
        raise ValueError("Unknown matcher")
    if variant != "literal" and route(question, True)[0] == COMPARE:
        terms.add("compare")
    if variant == "task":
        quantity = re.search(r"\bhow (many|much|often|long|large|far)\b",question,re.I)
        if quantity:
            terms.add("number")
        if not terms.intersection({"number","count","time","date","amount","size","duration","year","months"}):
            terms.discard("exact")
    pool=[(len(common),-i,sorted(common),row) for i,row in enumerate(rows)
          if (common:=terms.intersection(row["keywords"]))]
    if not pool:
        return [],None
    _,_,matched,row=max(pool)
    return matched,row
