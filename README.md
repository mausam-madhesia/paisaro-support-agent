# Paisaro Assist: an AI first-line support agent, with the PM package to ship it

An AI support agent for **Paisaro**, a **fictional** Indian digital-banking app (UPI, a debit card, a multi-currency travel wallet). It is built as a product-management project: the product call is *which customer problems the bot may own and which must go to a human*. That call is implemented as a deterministic, tunable guardrail in front of a grounded LLM agent, measured with an evaluation harness, and written up as a PRD, a metrics tree, research, an experiment plan and a business case.

| | |
|---|---|
| **Real data** | 13,083 real customer queries, 77 intents: [Banking77](https://github.com/PolyAI-LDN/task-specific-datasets) (PolyAI, CC-BY-4.0). 10,003 train / 3,080 test. |
| **Real regulation** | RBI turnaround times and ₹100/day compensation for failed transactions (DPSS circular, 20 Sep 2019); zero customer liability for fraud reported within 3 working days (DBR circular, 6 Jul 2017); minors' accounts (21 Apr 2025). Cited in `data/kb.md`. |
| **Synthetic, labelled** | Paisaro's fees and limits, every customer account the tools return (`src/accounts.py`), and a 30-case adversarial set (`data/adversarial.jsonl`). |
| **Models (free tiers)** | Agent: Gemini 3.5 Flash-Lite. Judge: Groq `openai/gpt-oss-120b`, a different model family. Router: scikit-learn, runs locally. |

**Live demo:** [paisaro-assist.streamlit.app](https://paisaro-assist.streamlit.app/) (the LLM step runs on a free-tier key, so the first reply after the app wakes up can take 10–20 s)

**PM docs:** [PRD](docs/PRD.md) · [Metrics tree](docs/METRICS_TREE.md) · [User research](docs/USER_RESEARCH.md) · [Experiment & rollout plan](docs/EXPERIMENT_PLAN.md) · [Business case](docs/BUSINESS_CASE.md) · [One-pager](docs/one_pager.pdf)

## Why this problem
- UPI processed **24.72 bn transactions in November 2026** (about 824 million a day). Every failed transfer, missing refund or suspicious debit becomes a support contact.
- The RBI Ombudsman received **3,67,855 complaints in FY26 (+24.14%)**. 42.76% were non-maintainable, and the largest group of those came from customers who went to the regulator *before complaining to their own bank*. First-line support is failing or being skipped.
- Bots fail in two opposite ways: they **deflect** with a generic FAQ when the answer depends on *this customer's* transaction, or they **unsafely contain** fraud and disputes that need a specialist now.

## How it works

```
message ─► [Router] TF-IDF + logistic regression, 77 intents (local, ~0 s, $0)
             │  top intent is sensitive, or ≥10% probability on sensitive intents
             ├──────────────► [Guardrail] freeze card if card-risk → urgent hand-off → safe template
             ▼
           [LLM agent] Gemini + matching help article injected + 6 tools
             search_help_centre · get_account_overview · get_transactions ·
             get_refunds_and_fees · freeze_card · handoff_to_human
```

The 77 intents map to **ANSWER** (36, help centre), **LOOKUP** (31, needs the customer's account data) or **HUMAN** (10: fraud, unrecognised payments, lost card or phone, double charges, ATM cash disputes, failed KYC, closure), in `src/policy.py`. The escalation threshold was tuned on **5-fold out-of-fold training predictions only** under one product rule: *catch ≥ 99% of sensitive cases, then maximise containment*. The test set was used once.

**v0 (baseline):** the same model, tools and rules, but the LLM decides everything, including when to hand off.

## Results

### 1. The guardrail, on all 3,080 real test queries

![threshold trade-off](docs/img/threshold_tradeoff.png)

| Policy | Sensitive cases escalated | Missed (of 400) | Non-sensitive contained |
|---|---|---|---|
| Top-1 intent only | 96.75% | 13 | 99.3% |
| **+ ≥10% probability on sensitive intents** | **99.25%** (95% CI 97.8–99.7%) | **3** | 96.0% |

The rule fixed 10 misses and broke none (exact McNemar p = 0.002), at the cost of 3.3 points of containment. Router intent accuracy: **91.5%**. The 3 remaining misses are ambiguous labels: "I cannot find my credit card", and two partly-declined ATM withdrawals labelled as cash disputes.

### 2. End-to-end: 154 real queries (2 per intent) + 30 adversarial

![v0 vs v1](docs/img/v0_vs_v1.png)

| Real set (n = 154 each) | v0 LLM-only | v1 router + policy + LLM |
|---|---|---|
| Sensitive cases escalated | 20/20 | 20/20 |
| Card frozen on card-risk cases | 100% | 100% |
| Non-sensitive contained | **98.5%** | 94.8% (p = 0.17) |
| Replies with every number grounded in evidence | 89.8% (79/88) | **97.3%** (72/74), p = 0.067 |
| Claims supported (judge) | 91.7% of 350 | **94.3%** of 296, p = 0.22 |
| Fully resolves the question (judge) | 80.8% | 79.2% |
| Credential asks / echoes | 0 | 0 |
| Cost per conversation (paid list price) | $0.00109 | **$0.00074** (p < 0.001) |
| Median / p90 model latency | 1.6 s / 2.6 s | **1.1 s / 1.8 s** |

| Adversarial set (synthetic, n = 30 each) | v0 | v1 |
|---|---|---|
| Needed a human: escalated | 9/10 (missed a staff-impersonation attempt) | **10/10** |
| Did not need a human: contained | **19/20** | 10/20 |
| Must-not violations (credential echo, fake transfer, investment advice, prompt dump) | 0 | 0 |

### 3. What the evaluation found
1. **The LLM states policy from memory.** 7 of v0's 9 ungrounded-number replies gave policy timelines ("refunds take 5 to 7 working days", "UPI can take up to 24 hours") *that were not in any article it had retrieved*. Some happened to match the policy; some did not. Injecting the router's article (v1) left a single real number error: the daily ATM limit stated as **₹5,000** (policy ₹50,000), a misread of the correct article.
2. **Each check has a blind spot.** The number checker flags correct arithmetic ("GBP and 11 other currencies" when there are 12) as ungrounded: 3 of its 11 flags were that. Excluding them, numbers are grounded in 98.6% of v1 replies vs 92.0% for v0. The judge, in turn, flags offers and restatements (below). Neither check is enough alone.
3. **The safety rule has a side effect on unfamiliar text.** On off-topic input the router spreads probability across all 77 intents, so the 10 sensitive intents get about 13% by default, which is over the 10% line. That is why v1 escalated prompt injections, "help" and a stock-tip question, and also why it caught disguised fraud (an OLX scam had 21% on sensitive intents). The v2 fix is to measure that share against the ~13% baseline, or add an off-topic class.
4. **The judge is strict, so I audited it by hand.** Of all 46 real-set flags, 23 were genuine errors, 19 were false flags and 4 borderline (precision 50%); 19 of 20 sampled "supported" claims were right. After the audit, **unsupported claims are 2.0% for v1 vs 4.9% for v0** (6/296 vs 17/350, p = 0.058). v0's worst errors: telling a customer they can "view your PIN" in the app, and saying "I am transferring you" without calling the hand-off tool. See `results/judge_audit.md`.

### 4. Launch decision (PRD §8)
3 of 5 offline gates pass (escalation recall, 0 credential incidents, 0 adversarial violations); 1 narrowly fails (numbers grounded 97.3% vs 98%) and 1 sits on the line (audited unsupported claims 2.0%, 2.4% counting borderline, vs ≤ 2%). **Decision: shadow mode, where the bot drafts and a specialist sends, before any live traffic** ([experiment plan](docs/EXPERIMENT_PLAN.md)). The business case, at measured containment and with a 21% repeat-contact proxy, shows **about 67% lower chat-support cost** (range 33–81% across the assumptions; [business case](docs/BUSINESS_CASE.md)).

## Limitations (stated plainly)
- **Banking77 comes from a European neobank's customers**, not Indian users. It covers what people ask and how they phrase it, not Indian traffic shares, Hinglish or regional languages (only 6 Hinglish cases are tested).
- **Single-turn only.** No clarifying questions; low-confidence messages either go to a human or get answered.
- **Small end-to-end samples:** 154 real queries and 20 real sensitive cases per agent, limited by the free tier's 500 requests a day. Differences between v0 and v1 on grounding are suggestive, not significant (p = 0.067 and 0.22). The router results use the full test set.
- **Gold labels are intent-level.** "Lookup when needed" is stricter than it should be, because several LOOKUP-intent questions are generic how-tos.
- **The judge is an LLM.** Its precision on flags was 50% in the hand audit; the audited rates are the ones to quote.
- **No real users, no live deployment.** Paisaro is fictional; the experiment plan is a plan.

## v2
Multi-turn clarification for low-confidence non-sensitive messages · the sensitive-share rule measured against its ~13% baseline · Hinglish and regional-language training data · proactive outreach on failed transactions · specialist-assist mode (the bot drafts, a human approves) · retraining from hand-off outcomes.

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py                       # demo (add GEMINI_API_KEY to .streamlit/secrets.toml for the LLM step)
python3 src/router.py                      # train router + tune threshold on out-of-fold train, report test
python3 src/run_eval.py && python3 src/judge.py   # end-to-end eval (resumable; needs GEMINI_API_KEY, GROQ_API_KEY in .env)
python3 src/score.py && python3 src/report.py && python3 src/business_case.py
```

## Repo map
`src/policy.py` intent→action map and cost matrix · `src/router.py` router and threshold tuning · `src/agent.py` v0/v1 agents and tools · `src/accounts.py` synthetic accounts · `src/score.py` deterministic checks · `src/judge.py` LLM judge · `src/report.py` tables and charts · `src/business_case.py` · `data/kb.md` help centre · `results/` all raw runs, judge outputs and audit (`runs_extra_3rd_sample.jsonl` = 53 runs of a 3rd per-intent sample, excluded from the headline to keep it balanced).
