"""Offline gate for reviewers. Never approves an unseen or altered proposal file."""
import argparse
import json
from .trial import DIR, APPROVAL, FROZEN, GROUPS, preflight, induce, digest, atomic


def require_proposals(folder):
    # Written atomically only after all three completed requests have been checked.
    if not (folder/'proposals.json').is_file():
        raise ValueError('策略尚未完成，請等候 Review required，再開啟核讀。')
    for group in GROUPS:
        receipt=folder/'calls'/f'{group}-update.json'
        if not receipt.is_file() or 'result' not in json.loads(receipt.read_text()):
            raise ValueError('歸納紀錄尚未齊全，請先核對執行進度及帳本。')


def approve(ids,reviewer,note,expected):
    require_proposals(DIR)
    records,_=preflight()
    obj,_=induce(records)
    if APPROVAL.exists() or FROZEN.exists():
        raise ValueError('Review is already fixed')
    if digest(obj)!=expected:
        raise ValueError('Read the current proposals and check their digest')
    pool={r['id'] for r in obj['candidates']}
    if not (0<len(set(ids))==len(ids)<=3 and set(ids)<=pool and reviewer.strip() and note.strip()):
        raise ValueError('Only approve unique, validated candidates with a reviewer note')
    atomic(APPROVAL,dict(digest=expected,accept=ids,reviewer=reviewer,note=note))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--accept',nargs='+')
    parser.add_argument('--reviewer')
    parser.add_argument('--note')
    parser.add_argument('--digest')
    args=parser.parse_args()
    try:
        require_proposals(DIR)
    except ValueError as err:
        parser.exit(2, str(err)+'\n')
    if args.accept:
        approve(args.accept,args.reviewer or '',args.note or '',args.digest)
    else:
        records,_=preflight()
        proposals,_=induce(records)
        print((DIR/'proposals.json').read_text(),digest(proposals))
