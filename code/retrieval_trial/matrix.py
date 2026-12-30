"""Audit trail for each locked input. There are no model fields in this file."""
import csv
import sys
from .checks import FACTS
from .run import MODEL, cases, request_hash, schedule, verify


def export(stream):
    verify()
    questions={r['id']:r['question'] for r in cases()}
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['order','case','round','method','question','skill','lesson_source','documents',
                     'words','anchor_coverage','missing_anchors','evidence','input_sha256'])
    for order,(key,docs,system,user,info) in enumerate(schedule(),1):
        q,turn,method=key.split('_')
        excerpts={d['id']:d['excerpt'] for d in docs}
        missing=[doc+' '+phrase for doc,phrase in FACTS.get(q,[]) if phrase not in excerpts.get(doc,'')]
        complete=int(not missing) if q in FACTS else None
        writer.writerow([order,q,turn,method,questions[q],info['skill'],info['source'],
                         ' '.join(excerpts),sum(len(v.split()) for v in excerpts.values()),
                         complete,'\n'.join(missing),'\n'.join(k+' '+t for k,t in excerpts.items()),
                         request_hash(MODEL,system,user)])


if __name__=='__main__':
    export(sys.stdout)
