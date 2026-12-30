"""Build a review archive from a strict allowlist without altering V1."""
from pathlib import Path
import hashlib
import re
import posixpath
import sys
import zipfile
root=Path(__file__).resolve().parents[2]
target=Path(sys.argv[1]).resolve()
if target.name!="A1125525.zip" or target.exists():
    raise FileExistsError("Choose a new output directory")
target.parent.mkdir(parents=True,exist_ok=True)
files={}
# One source list for the standalone team ZIP and public Git snapshot.
# Keep the frozen research evidence, plus only the two current demo recordings.
for prefix in ("README.md","AGENTS.md",".gitignore",".gitattributes","A1125525.command",
               "docs/changes","docs/references.md","docs/ITERATIONS.md","demo/README.md","demo/walkthrough.mp4","demo/rehearsal.mp4",
               "review/defense/test.cjs","review/defense/cover.png","review/defense/desktop-home.png",
               "review/defense/desktop-answer.png","review/defense/desktop-memory.png","review/defense/desktop-quote.png",
               "review/defense/desktop-checks.png","review/defense/mobile-memory.png","review/defense/live-reuse.png",
               "review/terra/verify.mjs","review/terra/check.py","review/terra/capture/questions.json",
               "review/terra/capture/questions-mobile.json","review/terra/capture/record.cjs",
               "review/terra/home.png","review/terra/interest.png","review/terra/ranking.png","review/terra/quote.png",
               "review/interests/order.mjs","review/papers/check.cjs","review/papers/colors.cjs",
               "review/terra/offline.cjs","review/v38/desktop-search.png","review/v38/desktop-path.png","review/v38/desktop-preview.png",
               "review/v38/desktop-growth.png","review/v38/desktop-highlight.png","review/v38/desktop-decline.png",
               "review/v38/mobile-highlight.png","review/v38/mobile-growth.png","review/v37/desktop-home.png","review/v37/desktop-route.png","review/v37/mobile-home.png","review/v36/desktop-home.png","review/v36/desktop-route.png","review/v36/mobile-home.png","paired-live/desktop-context.png","paired-live/desktop-cutoff.png","paired-live/desktop-p08-cite.png",
               "paired-live/mobile-repeat.png","paired-live/mobile-cutoff.png","paired-review/desktop-primary-after.png","paired-review/desktop-context.png",
               "paired-review/desktop-trace.png","paired-review/mobile-practice.png",
               "paired-review/mobile-citation.png","paired-review/mobile-wrong.png","requirements.txt","code","data/benchmarks",
               "data/gtfo-v8.6","data/index-v8.1.json.gz","data/pages.json","final/dataset","final/results",
               "final/audit.json","final/protocol.sha256","study","review/search.jpg","review/study/comparison.jpg",
               "review/study/mobile.jpg","review/study/history.jpg","review/study/gpt-results.jpg","review/study/gpt-trace.jpg",
               "review/study/practice-add.jpg","review/v23/desktop-home.png",
               "review/v23/desktop-primary-after.png","review/v23/mobile-choice.png",
               "review/v23/mobile-log.png","review/v23/desktop-results.png","review/v23/mobile-verify.png"):
    base=root/prefix
    for f in (base.rglob("*") if base.is_dir() else [base]):
        n=f.relative_to(root)
        if not f.is_file() or (len(n.parts)>1 and any(a.startswith(".") or a=="__pycache__" for a in n.parts)) or n.parts[:3]==("docs","changes","evidence"):
            continue
        if f.suffix in {".pyc",".env",".tmp",".log"} or str(n) in {
            "code/README.md","study/production/historical.py","study/production/deck.mjs","study/records/slides-validation.json",
            "code/templates/ask.html","code/templates/sphere.html","code/static/ask.js","code/launch_final.py"}:
            continue
        if f.is_symlink() or re.search(rb"sk-(?:proj-)?[a-zA-Z0-9_-]{30,}",f.read_bytes()):
            raise ValueError(n)
        files[str(n)]=f
# Only the de-identified evidence and the offline replay belong in the course package.
evidence = """
01-general.png
01-general.txt
02-cited.png
03-start.png
04-practice.png
04-practice.txt
05-feedback.png
06-proposal.png
07-decision.png
08-reopened.png
09-control.png
09-control.txt
10-reuse.png
10-reuse.txt
11-evidence.png
12-reread-mobile.png
INDEX.md
baseline.json
learn.json
network.json
replay.py
reuse.json
usage.json
""".split()
for name in evidence:
    source=root/"release-review/live-gpt"/name
    if source.is_symlink() or not source.is_file():
        raise ValueError(name)
    files[source.relative_to(root).as_posix()]=source
portable={}
# Group guidance, without developer-specific local tooling or account rules.
guide=files.pop("study/production/team-agent.md", None)
if guide:
    files["AGENTS.md"]=guide
# Midterm-only references live with the original report instead of duplicating
# the old presentation, development screenshots and machine-specific logs.
base_url="https://github.com/AnnaHung306/search_engine/"
revision="a6f3b76b85965f1785b09abac0e1af3a8fe8c17a"
for name, f in files.items():
    if name.startswith("docs/changes/") and name.endswith(".md"):
        def historical_link(m):
            url=m.group(1)
            if ":" in url or url.startswith("#"):
                return m.group(0)
            dest=posixpath.normpath(posixpath.join("docs/changes",url))
            if dest in files or any(item.startswith(dest+"/") for item in files):
                return m.group(0)
            if not dest.startswith(("report/","docs/changes/evidence/","DEVLOG.md")):
                return m.group(0)
            kind="tree" if url.endswith("/") else "blob"
            return f"]({base_url}{kind}/{revision}/{dest})"
        portable[name]=re.sub(r"\]\(([^)]*)\)",historical_link,f.read_text()).encode()

with zipfile.ZipFile(target,"x",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for name,f in sorted(files.items()):
        if name in portable:
            z.writestr(name,portable[name])
        else:
            z.write(f,name)
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None and set(z.namelist())==set(files)
    for k,v in files.items():
        b=z.read(k)
        assert b==(portable[k] if k in portable else v.read_bytes())
        assert str(Path.home()).encode()+b"/" not in b and not re.search(rb"sesskey=[a-zA-Z0-9]{5,}|sk-(?:proj-)?[a-zA-Z0-9_-]{30,}",b), k
    assert len([n for n in files if n.startswith("code/study/skills/") and n.endswith("SKILL.md")])==2
    assert len([n for n in files if n.startswith("demo/") and n.endswith(".mp4")]) == 2
    for line in z.read("final/protocol.sha256").decode().splitlines():
        sha,k=line.split("  ",1)
        assert hashlib.sha256(z.read(k)).hexdigest()==sha
print(target,len(files),target.stat().st_size,hashlib.sha256(target.read_bytes()).hexdigest())
