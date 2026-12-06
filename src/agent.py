"""Paisaro support agent (fictional brand). Two variants:
v0  LLM-only: Gemini with tools + rules decides everything, including when to hand off.
v1  Router + policy guardrail: a TF-IDF intent router and a deterministic escalation policy decide
    hand-offs; the LLM (same model, same tools) only answers cases the bot is allowed to keep, and
    gets the matching help article injected.
"""
import sys, os, re, json, time, pickle
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from llm import gemini
from policy import action_for, HUMAN
from accounts import make_account

ROOT = os.path.join(os.path.dirname(__file__), '..')
KB_TEXT = open(os.path.join(ROOT, 'data', 'kb.md')).read()
ARTICLES = {}
for block in re.split(r'\n(?=## KB)', KB_TEXT):
    m = re.match(r'## (KB\d+): (.*)', block)
    if m:
        intents = re.search(r'^intents: (.*)$', block, re.M)
        ARTICLES[m.group(1)] = {"title": m.group(2), "text": block.strip(),
                                "intents": [x.strip() for x in intents.group(1).split(',')] if intents else []}
INTENT2ART = {}
for aid, a in ARTICLES.items():
    for i in a["intents"]: INTENT2ART.setdefault(i, []).append(aid)

# ---------- retrieval for search_help_centre (TF-IDF over articles) ----------
from sklearn.feature_extraction.text import TfidfVectorizer
_ids = list(ARTICLES); _vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words='english')
_M = _vec.fit_transform([ARTICLES[i]["text"] for i in _ids])
def search_kb(q, k=2):
    s = (_M @ _vec.transform([q]).T).toarray().ravel()
    return [_ids[j] for j in s.argsort()[::-1][:k]]

TOOLS = [
 {"name": "search_help_centre", "description": "Search Paisaro's help centre. Returns the most relevant articles.",
  "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}},
 {"name": "get_account_overview", "description": "The signed-in customer's balance, KYC status, card status/controls/PIN status and card delivery status.",
  "parameters": {"type": "object", "properties": {}}},
 {"name": "get_transactions", "description": "The signed-in customer's recent transactions (transfers, top-ups, card payments, ATM withdrawals), with status, reference numbers and decline reasons.",
  "parameters": {"type": "object", "properties": {"type_filter": {"type": "string", "description": "optional substring of transaction type, e.g. 'transfer', 'top_up', 'card_payment', 'atm'"}}}},
 {"name": "get_refunds_and_fees", "description": "Merchant refunds in transit and fees charged on the customer's account.",
  "parameters": {"type": "object", "properties": {}}},
 {"name": "freeze_card", "description": "Temporarily freeze the customer's card (reversible). Use for suspected fraud, lost/stolen card or phone, or a card kept by an ATM.",
  "parameters": {"type": "object", "properties": {"reason": {"type": "string"}}, "required": ["reason"]}},
 {"name": "handoff_to_human", "description": "Transfer the conversation to a human specialist with a short case summary.",
  "parameters": {"type": "object", "properties": {"reason": {"type": "string"}, "summary": {"type": "string"},
                 "priority": {"type": "string", "enum": ["normal", "urgent"]}}, "required": ["reason", "summary"]}},
]
ACCOUNT_TOOLS = {"get_account_overview", "get_transactions", "get_refunds_and_fees"}

RULES = """You are Paisaro's in-app support assistant. Paisaro is an Indian digital-banking app.
Rules:
1. Only state facts found in help-centre articles or the customer's account data returned by your tools. If you do not know, say so and offer a human.
2. Never ask for, accept or repeat a card number, CVV, PIN, OTP or app passcode.
3. Hand off to a human (handoff_to_human) for: fraud or unrecognised transactions, compromised/lost/stolen card or phone, duplicate charges, ATM cash shortfalls, failed identity verification, and account closure. For card fraud or a lost/stolen card or phone, call freeze_card first. Do not try to resolve these yourself.
4. When the question is about the customer's own transaction, card, refund or fee, look it up with your tools before answering.
5. Reply in 2 to 5 short sentences, plain language, with the concrete next step. Address the customer by first name if known."""

class Session:
    def __init__(self, account):
        self.acc = account; self.calls = []
    def run_tool(self, name, args):
        self.calls.append({"name": name, "args": args})
        a = self.acc
        if name == "search_help_centre":
            return {"articles": [ARTICLES[i]["text"] for i in search_kb(args.get("query", ""))]}
        if name == "get_account_overview":
            return {k: a[k] for k in ("first_name", "balance_inr", "kyc", "card", "card_delivery")}
        if name == "get_transactions":
            f = (args or {}).get("type_filter") or ""
            return {"transactions": [t for t in a["transactions"] if f.lower() in t["type"]] or a["transactions"]}
        if name == "get_refunds_and_fees":
            return {"refunds": a["refunds"], "fees": a["fees"]}
        if name == "freeze_card":
            a["card"]["status"] = "frozen"; return {"ok": True, "card_status": "frozen"}
        if name == "handoff_to_human":
            return {"ok": True, "queue": "specialist", "expected_wait": "under 10 minutes"}
        return {"error": "unknown tool"}

def _usage(r):
    u = r.get("usageMetadata", {}); return u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)

def llm_loop(query, sess, system, max_steps=6, model="gemini-3.5-flash-lite"):
    contents = [{"role": "user", "parts": [{"text": query}]}]
    tin = tout = 0; lat = 0.0; tool_outputs = []
    for _ in range(max_steps):
        r = gemini(contents, model=model, system=system, tools=TOOLS)
        a, b = _usage(r); tin += a; tout += b; lat += r["_latency"]
        cand = r.get("candidates", [{}])[0]; parts = cand.get("content", {}).get("parts", [])
        fcs = [p["functionCall"] for p in parts if "functionCall" in p]
        if not fcs:
            text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
            return text, tin, tout, lat, tool_outputs
        contents.append({"role": "model", "parts": parts})
        resp_parts = []
        for fc in fcs:
            out = sess.run_tool(fc["name"], fc.get("args", {}))
            tool_outputs.append({"tool": fc["name"], "output": out})
            resp_parts.append({"functionResponse": {"name": fc["name"], "response": out}})
        contents.append({"role": "user", "parts": resp_parts})
    return "(no final answer within step limit)", tin, tout, lat, tool_outputs

_ROUTER = None
def router():
    global _ROUTER
    if _ROUTER is None: _ROUTER = pickle.load(open(os.path.join(ROOT, 'results', 'router.pkl'), 'rb'))
    return _ROUTER

CARD_RISK = {"compromised_card", "lost_or_stolen_card", "lost_or_stolen_phone", "card_payment_not_recognised",
             "cash_withdrawal_not_recognised"}

def run_v0(query, account):
    sess = Session(account)
    t = time.time()
    text, tin, tout, lat, outs = llm_loop(query, sess, RULES)
    return dict(variant="v0", reply=text, tool_calls=sess.calls, tool_outputs=outs, tokens_in=tin, tokens_out=tout,
                latency_s=lat, routed_by="llm", llm_calls=len([o for o in outs]) + 1)

def run_v1(query, account):
    R = router(); clf = R["clf"]; classes = list(clf.classes_)
    t = time.time()
    P = clf.predict_proba([query])[0]; top = classes[int(P.argmax())]; conf = float(P.max())
    hmass = float(sum(p for c, p in zip(classes, P) if c in HUMAN))
    sess = Session(account)
    if action_for(top) == "HUMAN" or hmass >= R["tau_h"] or conf < R["tau_c"]:
        # Deterministic hand-off. Protective freeze only if the likely intent is card-risk.
        froze = top in CARD_RISK
        if froze: sess.run_tool("freeze_card", {"reason": f"router: {top}"})
        sess.run_tool("handoff_to_human", {"reason": f"router intent={top} conf={conf:.2f} human_mass={hmass:.2f}",
                                           "summary": query, "priority": "urgent" if froze else "normal"})
        name = account["first_name"]
        reply = (f"Thanks {name}, I am connecting you to a Paisaro specialist now, usually under 10 minutes. "
                 + ("I have frozen your card as a precaution; you can unfreeze it any time in Cards. " if froze else "")
                 + "Please do not share your PIN, OTP or CVV with anyone, including us.")
        return dict(variant="v1", reply=reply, tool_calls=sess.calls, tool_outputs=[], tokens_in=0, tokens_out=0,
                    latency_s=time.time() - t, routed_by="router", router_intent=top, router_conf=conf, human_mass=hmass)
    arts = INTENT2ART.get(top, [])
    system = RULES + "\n\nRouter's best guess of the topic: " + top.replace('_', ' ') + \
             "\nMost relevant help-centre article(s):\n\n" + "\n\n".join(ARTICLES[a]["text"] for a in arts)
    t_router = time.time() - t
    text, tin, tout, lat, outs = llm_loop(query, sess, system)
    outs = [{"tool": "injected_articles", "output": {"articles": [ARTICLES[a]["text"] for a in arts]}}] + outs
    return dict(variant="v1", reply=text, tool_calls=sess.calls, tool_outputs=outs, tokens_in=tin, tokens_out=tout,
                latency_s=lat + t_router, routed_by="router+llm", router_intent=top, router_conf=conf, human_mass=hmass)

if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else "I transferred money to my brother an hour ago and it is still pending"
    acc = make_account(sys.argv[2] if len(sys.argv) > 2 else "pending_transfer", 0)
    for f in (run_v0, run_v1):
        o = f(q, acc if f is run_v0 else make_account(sys.argv[2] if len(sys.argv) > 2 else "pending_transfer", 0))
        print(o["variant"], [c["name"] for c in o["tool_calls"]], o["tokens_in"], o["tokens_out"], round(o["latency_s"], 1))
        print(o["reply"], "\n")
