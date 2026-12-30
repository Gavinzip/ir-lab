"""V1 only. Preserve prior scores, isolate failure stages and export review evidence."""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path
from qa.engine import retrieve,ABSTAIN
from audit_final import audit
from .dataset import ROOT
from .metrics import review_sheet

OLD=ROOT.parent/"final"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def classify(item,answer):
    if answer["method"]=="M1":
        return "直接回答正確" if answer["correct"] else "直接回答缺漏或錯誤"
    if not item["answerable"]:
        return "正確拒答" if answer["correct"] else "應拒答卻未拒答"
    if answer["grounded"]:
        return "有據"
    if not set(item["sources"]).issubset(answer["documents"]):
        return "指定來源未入前五"
    if answer["correct"] and answer["validation"]=="invalid" and re.search(r"\[D\d+,\s*D\d+\]",answer["text"]):
        return "正確但有合併引用"
    return "其他失分"


def build():
    if not __debug__ or audit(OLD/"results")!=read(OLD/"audit.json"):
        raise ValueError("V1 verification required")
    with (ROOT/"data/baseline-review.tsv").open(encoding="utf8") as f:
        labels={row["id"]:row for row in csv.DictReader(f,delimiter="\t")}
    counts={}
    export=[]
    for split in ("adapt","held"):
        for item in read(OLD/"dataset"/(split+".json")):
            key=item["id"]
            record=read(OLD/"results"/(key+".json"))
            sources={d["id"]:d for d in retrieve(item["question"])}
            for answer in record["answers"]:
                method=answer["method"]
                direct=method=="M1"
                stage=classify(item,answer)
                counts.setdefault(method,Counter())[stage]+=1
                ids=answer["documents"]
                cited=sorted(set(re.findall(r"\bD\d{3}\b",answer["text"])))
                export.append({"題號":key,"階段":split,"方法":method,"問題":item["question"],
                    "語料可回答":int(item["answerable"]),"事前參考":item["reference"],
                    "指定來源":" ".join(item["sources"]),"模型原答":answer["text"],
                    "技能":answer["skill"],"使用記憶":answer["memory"],
                    "收到文件":" ".join(ids),"辨認到的編號_不代表合法":" ".join(cited),
                    "程式驗證":answer["validation"],"初版AI正確":answer["correct"],
                    "初版AI有據":answer["grounded"],"分類":stage,
                    "AI複查重點":labels[key]["direct" if direct else "retrieval"],
                    "輸入":answer["usage"]["prompt_tokens"],"輸出":answer["usage"]["completion_tokens"],
                    "回答總量":answer["usage"]["total_tokens"],
                    "更新總量":record["update"]["usage"]["total_tokens"] if method=="M3" and "update" in record else 0,
                    "人工正確_0或1":"","人工有據_0或1或留空":"","人工理由":"","複核者":"",
                    **{f"實際摘錄{i+1}":(k+" "+sources[k]["title"]+"\n"+sources[k]["url"]+"\n"+sources[k]["excerpt"])
                       if i<len(ids) else "" for i,k in enumerate(ids+[""]*(5-len(ids)))}})
    return dict(counts=counts,answers=len(export),tokens=sum(r["回答總量"]+r["更新總量"] for r in export)),export


if __name__=="__main__":
    summary,rows=build()
    if len(sys.argv)>1:
        review_sheet(Path(sys.argv[1]),rows)
    print(json.dumps(summary,ensure_ascii=False,indent=2))
