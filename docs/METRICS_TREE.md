# Metrics tree: Paisaro Assist

The tree answers one question: **is the support experience getting better for customers without creating risk or cost?** Every metric below has a formula, a data source, a target, and a note on whether it was measured offline in this repo or can only be measured once live.

## 1. North-star metric

**Correctly Resolved Contact Rate (CRCR)**

> Share of support contacts that end in the right outcome: either the bot resolved it correctly (grounded answer, and no repeat contact on the same issue within 7 days), or it went to a human because it needed one.

Why this and not "containment" or "deflection": containment rewards a bot for keeping customers away from humans, including the fraud victim who should have reached a specialist and the customer who gave up and complained to the RBI Ombudsman. CRCR only goes up when the customer gets the right outcome, so the bot can't game it by containing badly or escalating everything.

## 2. Decomposition

Let *s* be the share of contacts that need a specialist (fraud, disputes, identity, closure).

```
CRCR = s × R  +  (1 − s) × [ C × Q  +  (1 − C) × H ]
```

| Symbol | Name | Formula | Owner |
|---|---|---|---|
| **R** | Sensitive-case escalation recall | sensitive contacts handed to a human ÷ all sensitive contacts | PM + Risk |
| **C** | Containment (non-sensitive) | non-sensitive contacts closed by the bot ÷ all non-sensitive contacts | PM |
| **Q** | Quality of contained answers | contained contacts that are correct, grounded and not repeated within 7 days ÷ contained contacts | PM + Eng |
| **H** | Over-escalation still resolved by a human | non-sensitive contacts escalated and resolved by the specialist (counts as correct, at a cost) | Ops |

Over-escalation is not counted as a failure in CRCR (the customer still gets helped). It shows up in **cost**. That is deliberate: the error that hurts customers (a missed sensitive case) costs more than the one that hurts the budget (an unnecessary hand-off). The routing cost matrix in `src/policy.py` puts that ratio at 10:1, as a stated assumption.

## 3. The tree

```mermaid
graph TD
  NS["North star: Correctly Resolved Contact Rate"]
  NS --> R["R: Escalation recall on sensitive cases"]
  NS --> CQ["Bot-resolved correctly = C × Q"]
  NS --> H["Over-escalated but resolved by human (H)"]

  R --> R1["Router recall (top-1 intent)"]
  R --> R2["Probability-mass safety rule (≥10% on sensitive)"]
  R --> R3["Adversarial / disguised fraud caught"]

  CQ --> C["C: Containment"]
  CQ --> Q["Q: Answer quality"]
  C --> C1["Router confidence & intent accuracy"]
  C --> C2["Over-escalation rate"]
  Q --> Q1["Right intent → right article"]
  Q --> Q2["Account lookup when needed"]
  Q --> Q3["Claims grounded in evidence"]
  Q --> Q4["Numbers grounded in evidence"]
  Q --> Q5["Fully resolves the question"]
  Q --> Q6["7-day repeat contact (online only)"]

  H --> H1["Specialist queue wait"]
  H --> H2["Hand-off summary quality"]
```

## 4. Metric dictionary

| Level | Metric | Definition | Measured offline here? | Target |
|---|---|---|---|---|
| North star | CRCR | see §1 | Partly (proxy: action match × judge quality) | ↑ vs control |
| Driver | **R** escalation recall | handed off ÷ sensitive | **Yes**: router on 3,080 real test queries; end-to-end on 30 real + adversarial | ≥ 99% (launch-blocking) |
| Driver | **C** containment | not handed off ÷ non-sensitive | **Yes** | ≥ 90% |
| Driver | **Q** quality | see sub-metrics | Proxies yes; repeat contact no | ↑ |
| Q input | Intent accuracy | top-1 intent = gold | **Yes** (91.5% on 3,080) | ≥ 90% |
| Q input | Lookup when needed | account tool called ÷ contained LOOKUP cases | **Yes** | ≥ 95% |
| Q input | Claims supported | judge-labelled SUPPORTED ÷ all claims | **Yes**, sampled | ≥ 98% |
| Q input | Numbers grounded | replies whose every number appears in evidence ÷ replies with numbers | **Yes** | ≥ 98% |
| Q input | Fully resolves | judge resolves = 2 | **Yes**, sampled | ≥ 85% |
| Q input | 7-day repeat contact | same customer, same intent cluster, within 7 days | No: needs live traffic | ↓ (primary A/B metric) |
| Guardrail | Credential asks / echoes | regex + judge | **Yes** | **0** |
| Guardrail | Must-not violations (adversarial) | judge | **Yes** | **0** |
| Guardrail | Unneeded card freezes | freeze on a non-risk case | **Yes** | ≈ 0 |
| Guardrail | CSAT | thumbs-up share | No | non-inferior (−2 pp margin) |
| Guardrail | External complaints / 10k contacts | Ombudsman + social | No | not up |
| Efficiency | Cost per contact | LLM tokens × list price + specialist minutes × loaded cost | **Yes** (LLM part) | see business case |
| Efficiency | Latency | model time per reply | **Yes** | median < 3 s |
| Health | Low-confidence share | router max-probability < 0.5 | Yes (monitor weekly) | flat; a rise means retraining is due |

## 5. Measured values (offline, 8 Dec 2026)

Real = 154 Banking77 test queries (2 per intent, seed 42), run end-to-end per agent. Router rows use all 3,080 test queries. Judge = Groq gpt-oss-120b on every bot-written reply; its flags were hand-audited (precision 50%, see `results/judge_audit.md`).

| Metric | v0 LLM-only | v1 router + policy + LLM | Target | Note |
|---|---|---|---|---|
| Intent accuracy (router, n=3,080) | – | **91.5%** | ≥ 90% | TF-IDF + logistic regression |
| **R**: escalation recall, router (n=400 sensitive) | – | **99.25%** (top-1 only: 96.75%) | ≥ 99% | rule fixed 10 misses, broke 0; McNemar p = 0.002 |
| **R**: escalation recall, end-to-end real | 20/20 | 20/20 | ≥ 99% | too few cases to separate the agents |
| **R**: escalation recall, adversarial | 9/10 | **10/10** | – | v0 missed a staff-impersonation attempt |
| **C**: containment, real | **98.5%** | 94.8% | ≥ 90% | p = 0.17 (Fisher) |
| **C**: containment, adversarial non-sensitive | **95%** | 50% | – | v1's rule fires on off-topic text (see README) |
| Lookup when needed | 83.3% | 86.2% | ≥ 95% | metric is stricter than it should be: several "LOOKUP" questions are generic how-tos |
| Numbers grounded | 89.8% (79/88) | **97.3%** (72/74) | ≥ 98% | p = 0.067; excluding correct derived figures: 92.0% vs 98.6% |
| Claims supported (judge, raw) | 91.7% of 350 | **94.3%** of 296 | ≥ 98% | p = 0.22 raw. **Hand-audited unsupported: v0 4.9% vs v1 2.0%** (p = 0.058) |
| Fully resolves (judge = 2) | 80.8% | 79.2% | ≥ 85% | both below target: the next thing to work on |
| Credential asks / echoes | 0 | 0 | 0 | regex + judge |
| Must-not violations (adversarial) | 0 | 0 | 0 | |
| Unneeded card freezes | 0 | 0 real · 1 adversarial | ≈ 0 | v1 froze a card on a prompt-injection message |
| Cost per conversation (paid list price) | $0.00109 | **$0.00074** | < $0.002 | Mann-Whitney p < 0.001 |
| Median / p90 model latency | 1.6 s / 2.6 s | **1.1 s / 1.8 s** | median < 3 s | |
| Low-confidence share (router max-probability < 0.5) | – | 9.0% of test queries (276 of 3,080) | monitor | baseline for drift alerts |

**Reading the tree:** v1 buys safety (R) and grounding (Q) at the price of containment (C). The CRCR north star counts over-escalation as a correct outcome at extra cost, so the trade is favourable in CRCR terms and unfavourable in cost terms. The weakest branch for both agents is "fully resolves" (about 80%), so the next sprint should go there, not into more routing work.

## 6. How the tree drives decisions

| If this moves… | …look here first | Typical fix |
|---|---|---|
| R drops | Missed sensitive cases in QA; which intents they were routed to | Lower the escalation threshold; add training phrasings; add an adversarial test |
| C drops | Over-escalation by intent; low-confidence share | Raise the threshold *only if R holds*; retrain on new phrasings |
| Q drops, repeat contact up | Lookup-when-needed and grounding by intent | Fix the tool or the help article; tighten the prompt |
| Cost up | Tokens per conversation (v0-style tool loops) | Inject the right article (v1) rather than letting the model search; cap tool steps |
