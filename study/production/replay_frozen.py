"""Run the original assertions with the exact course-period web module."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def link_file(src, dst):
    try:
        return os.link(src, dst)
    except OSError:
        return shutil.copy2(src, dst)


root = Path(__file__).resolve().parents[2]
source = root / "study/production/frozen/web.py"
manifest = json.loads((root / "study/runs/official/protocol.json").read_bytes())
if hashlib.sha256(source.read_bytes()).hexdigest() != manifest["files"]["code/study/web.py"]:
    raise SystemExit("Incorrect course web snapshot")
# resolve() in dataset.py derives the data root from the local code path.
# Keep the large read-only datasets shared. Never swap files in the running app.
with tempfile.TemporaryDirectory(prefix=".ir-replay-", dir=root) as temp:
    work = Path(temp)
    for name in ("data", "study", "final", "release-review", "requirements.txt"):
        if (root/name).is_dir():
            shutil.copytree(root / name, work / name, copy_function=link_file, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            link_file(root / name, work / name)
    shutil.copytree(root / "code", work / "code",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "explore.py"))
    shutil.copyfile(source, work / "code/study/web.py")
    env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "IR_MODEL", "IR_USD_LIMIT")}
    command = ["zsh", "study/production/check.sh", "--snapshot"]
    if len(sys.argv) == 2:
        sheet = Path(sys.argv[1]).resolve(strict=True)
        env["PYTHONPATH"] = "code"
        command = [sys.executable, "-B", "-m", "study.reconcile", str(sheet),
                   "--run", "study/runs/official"]
    elif len(sys.argv) != 1:
        raise SystemExit("Usage: replay_frozen.py [official-review-copy.csv]")
    result = subprocess.run(command, cwd=work, env=env)
    raise SystemExit(result.returncode)
