"""Evidence and input audit. Source membership is not a grade."""
import csv
import sys
from .fresh import check, experiment, MODEL, request_hash


def write(stream):
    plans = check()
    items = {r['id']:r for r in experiment()[0]}
    writer = csv.writer(stream,lineterminator='\n')
    writer.writerow(['order','case','round','method','question','skill','lesson_source','documents',
                     'words','reference_documents_in_top5','evidence','input_sha256'])
    for i,(key,docs,system,user,info) in enumerate(plans,1):
        q,t,m = key.split('_')
        ds = {d['id']:d['excerpt'] for d in docs}
        gold = items[q]['sources']
        hit = None if gold=='-' else int(set(gold.split()) <= ds.keys())
        writer.writerow([i,q,t,m,items[q]['question'],info['skill'],info['source'],
                         ' '.join(ds),sum(len(v.split()) for v in ds.values()),hit,
                         '\n'.join(k+' '+v for k,v in ds.items()),request_hash(MODEL,system,user)])


if __name__=='__main__':
    write(sys.stdout)
