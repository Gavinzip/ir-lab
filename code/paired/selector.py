"""Only the question and frozen strategy texts participate in selection."""
import re
from study.matching import matches

# A strategy must name both dimensions. Unknown strategies are never inferred.
DIMENSIONS = {
    "state": (r"active state", r"editable input"),
    "scope": (r"items are included", r"each item contains"),
}
FACETS = {
    "state": (r"edit\w*|input|prepar\w*|typing|string|reset\w*|clear\w*",
              r"active|appl\w*|activat\w*|effect|immediate\w*|enabl\w*"),
    "scope": (r"select\w*|range|marked|visible|restrict\w*|subset|includ\w*",
              r"summary|details?|contents?|format|bytes|diagram|presentation|columns?"),
}

def classify(row):
    for kind, patterns in DIMENSIONS.items():
        if all(re.search(p,row['lesson'],re.I) for p in patterns):
            return kind
    return 'other'

def choose(question, rows, policy):
    if policy=='off':
        return None, []
    if policy=='legacy':
        cues,row=matches(question,rows,'task')
        return row,cues
    if policy!='context':
        raise ValueError('Unknown selector')
    pool=[]
    for row in rows:
        facets=FACETS.get(classify(row))
        if not facets:
            continue
        hits=[set(re.findall(r'\b(?:'+p+r')\b',question.lower())) for p in facets]
        if all(hits):
            pool.append((row,sorted(set.union(*hits))))
    # Conflicting contexts do not select a lesson.
    return pool[0] if len(pool)==1 else (None,[])
