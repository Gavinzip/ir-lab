"""Post hoc string checks on the supplied excerpts. No scoring or method selection."""
import json
from .fresh import check, experiment, ARMS

# Treat N07's alternate source as a valid place for the same statement.
MARKS = {
    'N01': ['Find Next Ctrl + N', 'Find Previous Ctrl + B', 'matching the settings from “Find Packet'],
    'N02': ['higher-level protocols might overwrite information', 'isn’t present in the captured data',
            'enclosed in square brackets'],
    'N03': ['detect them as a single file set', 'spread over several directories the mechanism will fail'],
    'N04': ['or F8','or F7','even if the packet list is not in focus'],
    'N05': ['Analyze → Display Filters', 'Analyze → Display Filter Macros'],
    'N06': ['is present is a unary relation','binary relations which require additional data','equality relation'],
    'N07': ['currently selected subtree','collapses the tree view of all packets in the capture list'],
    'N08': ['limits the search type to String and Regular Expression',
            'searches only the packet details of the currently selected packet'],
    'N09': ['pcapng supports comments, pcap does not'],
    'N11': ['Links are underlined and displayed in blue','double-click on a link, Wireshark will jump'],
}


def compute():
    check()
    items,_,docs,_ = experiment()
    assert set(MARKS) == {r['id'] for r in items if r['sources']!='-'}
    out = {}
    for arm in ARMS:
        hits = {q:{phrase:[d['id'] for d in docs[q][arm] if phrase in d['excerpt']]
                   for phrase in phrases} for q,phrases in MARKS.items()}
        missing = [q for q,v in hits.items() if not all(v.values())]
        out[arm] = dict(complete=len(hits)-len(missing), missing=missing, matches=hits)
    return out


if __name__=='__main__':
    print(json.dumps(compute(),ensure_ascii=False,indent=2))
