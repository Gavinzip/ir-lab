"""Independent post-selection check. These targets never enter methods or model input."""
import json
from .run import ARMS, sources, verify

# Diagnostic exact substrings for required facts, not automatic answer grading.
FACTS={
    'P01':[('D217','Change the current display filter but won’t apply it'),('D398','Immediately replace or append')],
    'P02':[('D384','Marked packets Only marked packets'),('D389','Packet summary line Export or print each summary line')],
    'P03':[('D438','find it later'),('D443','pretend that they not exist')],
    'P04':[('D259','syntax check'),('D259','Enter/Return key')],
    'P05':[('D384','Selected packet Only the selected packet'),('D389','Packet details Export or print the contents')],
    'P06':[('D259','Bookmarks Manage or select saved filters'),('D259','Recent Select from a list of recently applied filters')],
    'P07':[('D259','Enter/Return key'),('D259','as soon as you press them')],
    'P08':[('D168','filter which packets are displayed'),('D274','shows the data of the current packet')],
    'P09':[('D438','Marked packet information is not stored'),('D438','lost when the capture file is closed')],
    'P11':[('D217','Change the current display filter but won’t apply it'),
           ('D217','Prepare as Filter Change the current display filter but won’t apply it. Depending on the chosen menu item, the current display filter string will be replaced or appended')]
}


def diagnostic():
    verify()
    counts={}
    for arm in ARMS:
        miss={}
        words=0
        for q,variants in sources().items():
            docs=variants[arm]
            texts={d['id']:d['excerpt'] for d in docs}
            words+=sum(len(t.split()) for t in texts.values())
            for doc,phrase in FACTS.get(q,[]):
                if phrase not in texts.get(doc,''):
                    miss.setdefault(q,[]).append((doc,phrase))
        counts[arm]=dict(covered=len(FACTS)-len(miss),total=len(FACTS),missing=miss,words=words)
    return counts


if __name__=='__main__':
    print(json.dumps(diagnostic(),ensure_ascii=False,indent=2))
