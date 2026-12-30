"""Direct OpenAI Responses over TLS. No callbacks, redirects, SDK retries or proxy."""
import fcntl
import http.client
import json
import os
import re
import time
import uuid
from decimal import Decimal
from pathlib import Path

# nanodollars per token, standard short context, 2026-12-26
PRICES={"gpt-6-luna":(100,10,500), "gpt-6.1-terra":(1000,50,5000),
        "gpt-6.2-sol":(2000,100,10000),"gpt-6.3-astra":(8000,400,40000)}
MAX_OUT=1024
LIMIT=30_000_000_000
HOST="api.openai.com"


class Unavailable(RuntimeError):
    def __init__(self,message,attempts=()):
        super().__init__(message)
        self.attempts=list(attempts)


class Ledger:
    """Reserve before each attempt. A crash retains its reservation."""
    def __init__(self, path, limit):
        self.path=Path(path)
        self.limit=min(limit,LIMIT)
        if self.limit<=0:
            raise ValueError("Positive budget required")

    def append(self,event):
        self.path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        with self.path.open("a+",encoding="utf8") as f:
            fcntl.flock(f,fcntl.LOCK_EX)
            f.seek(0)
            balance=sum(json.loads(line)["delta"] for line in f)
            if event["stage"]=="reserve" and balance+event["delta"]>self.limit:
                raise Unavailable("Budget exhausted")
            f.write(json.dumps(event,sort_keys=True)+"\n")
            f.flush()
            os.fsync(f.fileno())

    def reserve(self,model,qid,mode,amount):
        token=uuid.uuid4().hex
        self.append(dict(stage="reserve",id=token,model=model,qid=qid,mode=mode,
                         time=time.time(),delta=amount))
        return token


def unpack(data,model):
    actual=data.get("model","")
    if not re.fullmatch(re.escape(model)+r"(?:-\d{4}-\d\d-\d\d)?",actual):
        raise Unavailable("Model mismatch")
    u=data.get("usage") or {}
    inp,out,total=u.get("input_tokens"),u.get("output_tokens"),u.get("total_tokens")
    cached=(u.get("input_tokens_details") or {}).get("cached_tokens",0)
    reason=(u.get("output_tokens_details") or {}).get("reasoning_tokens",0)
    if (any(type(x) is not int or x<0 for x in (inp,out,total,cached,reason))
            or total!=inp+out or cached>inp or reason>out):
        raise Unavailable("Invalid usage")
    a,b,c=PRICES[model]
    amount=(inp-cached)*a+cached*b+out*c
    text="\n".join(part["text"] for m in data.get("output",[]) if m.get("type")=="message"
                   for part in m.get("content",[]) if part.get("type")=="output_text").strip()
    return dict(model=actual,text=text,finished=data.get("status")=="completed",
                usage=dict(input=inp,output=out,total=total,cached=cached,reasoning=reason),
                nanousd=amount)


class OpenAI:
    def __init__(self, model, ledger, key=None, label="study"):
        if model not in PRICES or not re.fullmatch("[a-zA-Z0-9_-]{1,32}",label):
            raise ValueError("Unauthorized configuration")
        self.model=model
        self.ledger=ledger
        self.label=label
        self._key=key or os.environ.get("OPENAI_API_KEY")
        if not self._key:
            raise Unavailable("Missing OpenAI project key")

    @classmethod
    def project(cls, model, label="study", key=None):
        # One shared budget even when an unpacked copy is tested.
        path=Path.home()/".local"/"state"/"nuk-ir-1151"/"ledger.jsonl"
        budget=Decimal(os.environ.get("IR_USD_LIMIT","0"))
        return cls(model,Ledger(path,int(budget*10**9)),key,label)

    def _request(self, path, body=None):
        connection=http.client.HTTPSConnection(HOST,timeout=75)
        try:
            connection.request("GET" if body is None else "POST",path,body,
                               {"Authorization":"Bearer "+self._key,"Content-Type":"application/json"})
            response=connection.getresponse()
            status=response.status
            data=response.read()
            return status,json.loads(data) if status==200 else {}
        finally:
            connection.close()

    def access(self):
        status,obj=self._request("/v1/models/"+self.model)
        return dict(status=status,listed=status==200 and obj.get("id")==self.model)

    def complete(self,system,user,qid,mode):
        if not re.fullmatch("[A-Za-z0-9_-]{1,48}",qid) or mode not in {"M1","M2","M3","E1","E2","E3","E4","update"}:
            raise ValueError("Invalid accounting labels")
        payload=dict(model=self.model,instructions=system,input=user,store=False,tools=[],
                     reasoning={"effort":"low"},max_output_tokens=MAX_OUT,service_tier="default")
        body=json.dumps(payload,ensure_ascii=False).encode()
        if len(body)>32000:
            raise ValueError("Input exceeds project limit")
        a,_,c=PRICES[self.model]
        reserve=(len(body)+2048)*a+MAX_OUT*c
        attempts=[]
        start=time.monotonic()
        for attempt in range(2):
            try:
                token=self.ledger.reserve(self.model,qid,mode,reserve)
            except Unavailable as exc:
                raise Unavailable(str(exc),attempts) from exc
            t=time.monotonic()
            cost=reserve
            status="uncertain"
            retry=False
            result=None
            usage=None
            try:
                http_status,data=self._request("/v1/responses",body)
                status=f"http_{http_status}"
                if http_status==200:
                    result=unpack(data,self.model)
                    cost=result["nanousd"]
                    usage=result["usage"]
                    if not result["text"] or not result["finished"]:
                        status="empty_or_incomplete"
                        result=None
                    else:
                        status="ok"
                elif http_status in (400,401,403,404,429):
                    cost=0
                    retry=http_status==429
                else:
                    retry=http_status in (500,502,503,504)
            except (OSError, ValueError, KeyError, TypeError, AttributeError, http.client.HTTPException, Unavailable):
                status="transport_or_data_error"
            event=dict(id=token,stage="settle",label=self.label,status=status,usage=usage,
                       held=cost if usage is None and cost else 0,delta=cost-reserve,
                       nanousd=cost if usage is not None else 0,
                       ms=round((time.monotonic()-t)*1000))
            self.ledger.append(event)
            attempts.append(event)
            if result:
                return dict(**result,ms=round((time.monotonic()-start)*1000),attempts=attempts)
            if not retry or attempt:
                raise Unavailable(status,attempts)
            time.sleep(2)


class Local:
    """Explicit non-official reference run. Never selected on OpenAI errors."""
    def complete(self,system,user,qid,mode):
        from qa.local import complete,MODEL
        t=time.monotonic()
        r=complete(system,user)
        u=r["usage"]
        if r["finish"]!="stop" or not r["text"]:
            raise Unavailable("Incomplete local answer")
        return dict(model=MODEL,text=r["text"],finished=True,ms=round((time.monotonic()-t)*1000),
                    usage=dict(input=u["prompt_tokens"],output=u["completion_tokens"],
                               total=u["total_tokens"],cached=None,reasoning=None),
                    nanousd=0,attempts=[])
