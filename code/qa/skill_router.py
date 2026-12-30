import re
from pathlib import Path

HERE = Path(__file__).parent
COMPARE = re.compile(r"\b(compare|comparing|comparison|contrast|differences?|differ|versus|vs)\b|比較|差異|不同", re.I)


def route(question, documents):
    if not documents:
        return None
    return "evidence-based-" + ("comparison" if COMPARE.search(question) else "answering")


def instructions(skill):
    if skill is None:
        return ""
    return (HERE / "skills" / skill / "SKILL.md").read_text(encoding="utf8")
