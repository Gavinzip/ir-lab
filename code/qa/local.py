"""One non-streaming call to a loopback-only, preloaded model. No proxy, tools or retries."""
import http.client
import json

MODEL = "google/gemma-4-26b-a4b-qat"
SETTINGS = dict(model=MODEL, temperature=0, max_tokens=2048, reasoning_effort="none", stream=False)


def complete(system, user):
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    conn = http.client.HTTPConnection("127.0.0.1", 12345, timeout=90)
    try:
        conn.request("POST", "/v1/chat/completions", json.dumps(dict(SETTINGS, messages=messages)),
                     {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"LM Studio HTTP {response.status}")
        data = json.loads(response.read())
    finally:
        conn.close()
    choice = data["choices"][0]
    usage = {k: data["usage"][k] for k in ("prompt_tokens", "completion_tokens", "total_tokens")}
    if data["model"] != MODEL or any(type(n) is not int or n < 0 for n in usage.values()):
        raise RuntimeError("Unexpected model or usage")
    return dict(text=choice["message"]["content"].strip(), usage=usage, finish=choice["finish_reason"])
