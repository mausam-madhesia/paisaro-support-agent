# Business case: Paisaro Assist

> Paisaro is fictional. Inputs are labelled **measured** (from this repo's evaluation) or **assumption** (stated, with sensitivity). The model is `src/business_case.py`; rerun it and this table regenerates.

## Model
- **Today:** every chat contact is handled by a human specialist.
- **With Paisaro Assist:** every contact is seen by the bot first (LLM cost on all contacts). Sensitive contacts go to a human. Non-sensitive contacts are contained at the measured end-to-end rate, minus a repeat-contact penalty for contacts that come back to a human anyway.
- **Human cost per chat** = salary × overhead ÷ productive hours × handle minutes.

## Inputs and result
| Input | Value | Type |
|---|---|---|
| Bot cost per contact (LLM, paid list price) | $0.00074 (₹0.065) | measured |
| Containment of non-sensitive contacts (v1 end-to-end) | 94.8% | measured, n=134 |
| Repeat-contact penalty | 21% | proxy: v1 replies the judge did not rate 'fully resolves' |
| monthly_contacts | 100,000 | assumption |
| sensitive_share | 0.1 | assumption |
| salary_inr | 325,000 | assumption |
| overhead_mult | 1.4 | assumption |
| productive_hours | 1,700 | assumption |
| handle_min | 10 | assumption |
| inr_per_usd | 88 | assumption |

**Base case:** human cost per chat ₹45; monthly support cost ₹44.6 lakh today → ₹14.5 lakh with Paisaro Assist; saving ₹30.1 lakh/month (67%), ≈79 FTE of chat time freed for complex cases.

**Sensitivity (saving % of support cost):** rows = repeat-contact penalty, columns = share of contacts that are sensitive

| Repeat penalty ↓ / sensitive share → | 5% | 10% | 20% | 30% |
|---|---|---|---|---|
| 10% | 81% | 77% | 68% | 60% |
| 21% | 71% | 67% | 60% | 52% |
| 35% | 58% | 55% | 49% | 43% |
| 50% | 45% | 43% | 38% | 33% |

Handle time and salary scale the rupee saving but not the percentage, because the bot's own cost (₹0.07 per contact) is negligible next to a human chat (₹45).

## What this does and does not say
- The **direction** is robust: even with half of bot-contained contacts coming back and 30% of all contacts sensitive, support cost falls by about a third.
- The **size** depends mostly on the repeat-contact penalty, which this repo can only proxy (with the judge's "fully resolves" score). It is the primary metric of the A/B test in `EXPERIMENT_PLAN.md` for that reason.
- Not counted: one-off build and integration cost, QA staffing for shadow mode, the value of faster first response (24×7, about 1 s), and the regulatory value of fraud reaching a specialist within minutes.
- The LLM's cost is not the constraint: at ₹0.07 per contact it is about 0.15% of a human chat. Optimising tokens matters less than containment quality.
