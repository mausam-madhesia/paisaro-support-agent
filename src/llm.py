import re
import os, json, time, urllib.request, urllib.error
def _env():
    p=os.path.join(os.path.dirname(__file__),'..','.env')
    if os.path.exists(p):
        for l in open(p):
            if '=' in l: k,v=l.split('=',1); os.environ.setdefault(k.strip(), v.strip())
_env()
UA={"User-Agent":"Mozilla/5.0 paisaro-agent/0.1","Content-Type":"application/json"}
def _post(url, body, headers, tries=6):
    for i in range(tries):
        req=urllib.request.Request(url, json.dumps(body).encode(), {**UA, **headers})
        try: return json.loads(urllib.request.urlopen(req, timeout=45).read())
        except urllib.error.HTTPError as e:
            msg=e.read()[:1200].decode(errors='ignore')
            if e.code in (429,500,502,503,504):
                print("retry", e.code, (re.search(r"metric: [^,]*, limit: \d+", msg) or re.search(r".{0,60}", msg)).group(0), flush=True)
                time.sleep(min(60, 5*2**i)); continue
            raise RuntimeError(f"{e.code} {msg}")
        except Exception as e:
            print("neterr", type(e).__name__, str(e)[:120], flush=True)
            time.sleep(3*(i+1))
    raise RuntimeError("retries exhausted")
GKEY=lambda: os.environ["GEMINI_API_KEY"]
GBASE="https://generativelanguage.googleapis.com/v1beta/models/"
def embed(texts, model="gemini-embedding-001", task="CLASSIFICATION", dim=768):
    body={"requests":[{"model":"models/"+model,"content":{"parts":[{"text":t}]},
           "taskType":task,"outputDimensionality":dim} for t in texts]}
    r=_post(f"{GBASE}{model}:batchEmbedContents?key={GKEY()}", body, {})
    return [e["values"] for e in r["embeddings"]]
_LAST=[0.0]
MIN_GAP=float(os.environ.get("GEMINI_MIN_GAP","4.3"))
def gemini(contents, model="gemini-3.5-flash-lite", system=None, tools=None, json_mode=False, temperature=0):
    body={"contents":contents,"generationConfig":{"temperature":temperature}}
    if system: body["systemInstruction"]={"parts":[{"text":system}]}
    if tools: body["tools"]=[{"functionDeclarations":tools}]
    if json_mode: body["generationConfig"]["responseMimeType"]="application/json"
    w=MIN_GAP-(time.time()-_LAST[0])
    if w>0: time.sleep(w)
    _LAST[0]=time.time()
    t=time.time(); r=_post(f"{GBASE}{model}:generateContent?key={GKEY()}", body, {})
    r["_latency"]=time.time()-t; return r
def groq(messages, model="openai/gpt-oss-120b", json_mode=True, temperature=0):
    body={"model":model,"messages":messages,"temperature":temperature,"reasoning_effort":"low"}
    if json_mode: body["response_format"]={"type":"json_object"}
    r=_post("https://api.groq.com/openai/v1/chat/completions", body, {"Authorization":"Bearer "+os.environ["GROQ_API_KEY"]})
    return r
