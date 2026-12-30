"""Auditable intent cues on the original question. First applicable rule wins."""
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
GENERAL = "evidence-based-answering"
COMPARE = "evidence-based-comparison"
RULES = {
    "explicit": r"\b(?:compar(?:e[sd]?|ing|ison[s]?)|contrast(?:s|ed|ing)?|differences?|differ(?:s|ed|ing)?|versus|vs|distinguish(?:es|ing)?|similarities)\b|比較|差異|不同",
    "paired": r"\b(?:how|what) (?:do|does|are|is|did|were)\b.*\b(?:and|or)\b.*\b(?:each|different|alike|similar|respectively)\b",
    "transition": r"\b(?:changes?|changed|varies|vary)\s+(?:between|from)\b|\bbefore and after\b",
    "alternatives": r"\b(?:which|how)\b.*\b(?:faster|slower|more|less|larger|smaller)\b.*\b(?:or|than)\b",
}


def route(question, docs):
    if not docs:
        return None, "no_documents", ""
    for rule, pattern in RULES.items():
        hit = re.search(pattern, question, re.I)
        if hit:
            return COMPARE, rule, hit.group()
    return GENERAL, "default", ""


def instructions(skill):
    if skill is None:
        return ""
    if skill not in (GENERAL, COMPARE):
        raise ValueError("Unknown skill")
    return (HERE / "skills" / skill / "SKILL.md").read_text(encoding="utf8")
