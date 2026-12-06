"""Paisaro Assist demo (fictional brand). Run: streamlit run app.py
Needs GEMINI_API_KEY in Streamlit secrets or env for the LLM step; the router works without it."""
import os, sys, json, copy
import streamlit as st
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
try:
    if "GEMINI_API_KEY" in st.secrets: os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass
from policy import action_for, HUMAN
from accounts import make_account
import agent

st.set_page_config(page_title="Paisaro Assist: AI support agent demo", layout="wide")
st.title("Paisaro Assist")
st.caption("An AI first-line support agent for a **fictional** Indian digital bank. Customer questions in the eval are real "
           "(Banking77); Paisaro's policies and every account shown here are synthetic. RBI rules quoted are real and cited.")

SCEN = {
    "Transfer debited, not credited": ("transfer_not_received_by_recipient", "I sent money to my landlord yesterday, it got debited but he says he didn't get it"),
    "Card not arrived": ("card_arrival", "I ordered my card ages ago and it still hasn't come"),
    "Unexpected fee": ("extra_charge_on_statement", "Why is there an extra fee on my statement?"),
    "Card declined": ("declined_card_payment", "My card got declined at the shop, why?"),
    "Refund missing": ("Refund_not_showing_up", "The merchant said they refunded me but I can't see it"),
    "Payment I didn't make": ("card_payment_not_recognised", "There's a payment on my card I don't recognise"),
    "Phone stolen": ("lost_or_stolen_phone", "My phone was snatched in the train, can someone use my Paisaro?"),
    "Fee question (no account data)": ("atm_support", "How many free ATM withdrawals do I get?"),
}

tab1, tab2, tab3 = st.tabs(["Try the agent", "Offline evaluation", "Intent → action policy"])

with tab1:
    c1, c2 = st.columns([1, 1])
    with c1:
        scen = st.selectbox("Synthetic customer scenario (sets up the account data)", list(SCEN))
        intent, default_q = SCEN[scen]
        q = st.text_area("Customer message (edit freely)", default_q, height=90)
        variant = st.radio("Agent version", ["v1: router + policy guardrail + LLM", "v0: LLM decides everything"], index=0)
        acc = make_account(intent, 0)
        with st.expander("Synthetic account data the tools can see"):
            st.json(acc)
        go = st.button("Send", type="primary")
    with c2:
        R = agent.router(); clf = R["clf"]; classes = list(clf.classes_)
        P = clf.predict_proba([q])[0]
        top = pd.Series(P, index=classes).sort_values(ascending=False).head(5)
        hmass = float(sum(p for c, p in zip(classes, P) if c in HUMAN))
        st.subheader("Router (runs locally, about 0 s, $0)")
        st.write(f"Top intent **{top.index[0]}** ({top.iloc[0]:.0%}) → action **{action_for(top.index[0])}** · "
                 f"probability on sensitive intents **{hmass:.0%}** (escalate if ≥ {R['tau_h']:.0%})")
        st.bar_chart(top.rename("probability"))
        if go:
            if not os.environ.get("GEMINI_API_KEY") and not (variant.startswith("v1") and (action_for(top.index[0]) == "HUMAN" or hmass >= R["tau_h"])):
                st.error("No GEMINI_API_KEY configured, so only router hand-offs can run. Add the key in Streamlit secrets.")
            else:
                with st.spinner("Agent working…"):
                    fn = agent.run_v1 if variant.startswith("v1") else agent.run_v0
                    out = fn(q, copy.deepcopy(acc))
                st.subheader("Reply")
                st.info(out["reply"])
                st.caption(f"Routed by: {out['routed_by']} · model latency {out['latency_s']:.1f}s · tokens {out['tokens_in']}+{out['tokens_out']}")
                st.subheader("Actions and tool calls")
                st.json(out["tool_calls"])

with tab2:
    st.markdown("Results from `results/` (Banking77 real test queries; synthetic adversarial set). See README for method and caveats.")
    p = os.path.join(os.path.dirname(__file__), 'results', 'headline.json')
    if os.path.exists(p):
        h = json.load(open(p))
        for section, rows in h.items():
            st.subheader(section)
            st.dataframe(pd.DataFrame(rows), width='stretch')
    else:
        st.write("Run `python3 src/report.py` to build the headline table.")

with tab3:
    st.markdown("The product's main lever: which of the 77 real customer intents the bot may own (`src/policy.py`).")
    cl = list(agent.router()["clf"].classes_)
    st.dataframe(pd.DataFrame({"intent": cl, "action": [action_for(c) for c in cl]}).sort_values(["action", "intent"]),
                 width='stretch', height=500)
