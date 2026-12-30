"""One append history per logical experiment call. No prompts, keys or error bodies."""
import hashlib
import json
from .memory import atomic
from .provider import Unavailable


def request_hash(model, system, user):
    return hashlib.sha256(json.dumps([model,system,user],ensure_ascii=False).encode()).hexdigest()


class RecordedClient:
    def __init__(self,folder,client):
        self.root=folder/"calls"
        self.root.mkdir(exist_ok=True)
        self.inner=client
        self.model=client.model

    def checked(self,result):
        # Retain the paid response before halting on version drift, even after a restart.
        path=self.root/"resolved-model.json"
        if not path.exists():
            atomic(path,{"model":result["model"]})
        if json.loads(path.read_text())["model"]!=result["model"]:
            raise Unavailable("Model version changed within run")
        return result

    def complete(self,system,user,qid,mode):
        path=self.root/f"{qid}-{mode}.json"
        key=request_hash(self.model,system,user)
        log=json.loads(path.read_text()) if path.exists() else dict(request=key,attempts=[])
        if key!=log["request"]:
            raise ValueError("Refusing to resume with changed input")
        if "result" in log:
            return self.checked(log["result"])
        if log.get("running"):
            raise Unavailable("Unresolved previous call. Check billing before another request.")
        log["running"]=True
        atomic(path,log)
        try:
            result=self.inner.complete(system,user,qid,mode)
        except Unavailable as exc:
            log["attempts"].extend(exc.attempts)
            log["running"]=False
            atomic(path,log)
            raise
        result["ms"]+=sum(a["ms"] for a in log["attempts"])
        result["attempts"]=log["attempts"]+result["attempts"]
        result["request"]=key
        atomic(path,dict(request=key,result=result))
        return self.checked(result)
