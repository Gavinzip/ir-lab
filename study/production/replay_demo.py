"""Verify V22 browser observations against the frozen index and sanitized billing rows."""
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from study.agent import assemble, validate_answer
from study.memory import Store, proposal
from study.evidence import retrieve
from study.provider import PRICES

ROOT = Path(__file__).resolve().parents[1]


def record(name):
    return json.loads((ROOT / "records" / (name + ".json")).read_text())


def check():
    demo, first, second = (record("v22-" + key) for key in ("demo", "learn", "reuse"))
    ledger = demo["ledger"]
    official = Store(ROOT / "runs" / "official").read()
    assert demo["phase"] == "demo" and demo["reviewer"] == "AI"
    # The pre/post command included two empty local lock files. ZIPs omit both.
    base = ROOT / "runs" / "official"
    paths = {p.relative_to(ROOT.parent).as_posix(): sha256(p.read_bytes()).hexdigest()
             for p in base.rglob("*") if p.is_file()}
    for lock in (".lock", ".runlock"):
        paths.setdefault("study/runs/official/" + lock, sha256(b"").hexdigest())
    lines = sorted(f"{digest}  {path}\n" for path, digest in paths.items())
    digest = sha256("".join(lines).encode()).hexdigest()
    assert demo["official_digest_before"] == digest == demo["official_digest_after"]
    assert [row["method"] for row in ledger] == ["M2", "M3", "M3", "update", "M3"]
    for row in ledger:
        u = row["usage"]
        a, b, c = PRICES[row["model"]]
        assert row["status"] == "ok" and row["model"] == "gpt-6.3-astra"
        assert u["input"] + u["output"] == u["total"]
        assert (u["input"]-u["cached"])*a + u["cached"]*b + u["output"]*c == row["nanousd"]
    for obs, bill in zip(demo["observed"], ledger[:2], strict=True):
        q = obs["question"]
        docs = retrieve(q, "v1")
        rows = official if bill["method"] == "M3" else []
        info = assemble("Qdemo", q, bill["method"], docs, rows)[2]
        assert (info["lesson"] or {}).get("source") == obs["lesson_source"]
        assert validate_answer(obs["text"], docs, bill["method"])[0] == "valid"
    candidate, reason = proposal(first["update"]["text"], [], first["id"],
                                 first["question"], first["result"]["text"])
    assert reason == "candidate" and first["decision"] == ["ADD", candidate["id"]]
    assert first["stored_memory"] == second["stored_memory"] == [candidate]
    assert candidate["source"] != official[0]["source"] and first["id"] != second["id"]
    for item, rows in [(first, []), (second, [candidate])]:
        result = item["result"]
        docs = retrieve(item["question"], "v1")
        assert docs == item["docs"] and result["documents"] == [d["id"] for d in docs]
        metadata = assemble(item["id"], item["question"], "M3", docs, rows)[2]
        assert all(result[key] == value for key, value in metadata.items())
        assert validate_answer(result["text"], docs, "M3") == ("valid", result["cited"])
    assert first["result"]["lesson"] is None and second["result"]["lesson"] == candidate
    for row, bill in zip([first["result"], first["update"], second["result"]], ledger[2:], strict=True):
        assert all(row[key] == bill[key] for key in ("model", "usage", "nanousd"))
    total = record("results")["total"]
    usd = sum(row["nanousd"] for row in ledger) / Decimal(10**9)
    times = [datetime.fromisoformat(r["start"]) for r in ledger]
    assert times == sorted(times)
    print("demo", len(ledger), sum(row["usage"]["total"] for row in ledger), usd)
    print("with research", total["success"]+len(ledger), Decimal(str(total["usd"])) + usd)
    print("ledger interval ms", round((times[-1]-times[0]).total_seconds()*1000)+ledger[-1]["ledger_ms"])
    print("browser segments ms", sum(demo["browser_segments_ms"]))


if __name__ == "__main__":
    check()
