# Paisaro Assist: AI first-line support agent + PM package

> **Status (7 Dec 2026): work in progress.** The end-to-end evaluation is still running on free-tier API quota. Full results, charts and the write-up will land here when it finishes.

An AI support agent for **Paisaro**, a *fictional* Indian digital-banking app (UPI, debit card, multi-currency travel wallet), built as a product-management project: an intent router with a deterministic escalation guardrail, a grounded LLM agent with tools, an evaluation harness, and a PM package.

- **Real data:** customer queries from [Banking77](https://github.com/PolyAI-LDN/task-specific-datasets) (PolyAI, CC-BY-4.0): 10,003 train / 3,080 test, 77 intents.
- **Synthetic, labelled:** Paisaro's help centre fees and limits, customer accounts, and a 30-case adversarial set.
- **Real regulation:** RBI circulars on failed-transaction turnaround times (2019) and customer liability for unauthorised transactions (2017), cited in `data/kb.md`.

PM docs: [PRD](docs/PRD.md) · [Metrics tree](docs/METRICS_TREE.md) · [User research](docs/USER_RESEARCH.md) · [Experiment plan](docs/EXPERIMENT_PLAN.md)

Run the demo: `pip install -r requirements.txt && streamlit run app.py` (set `GEMINI_API_KEY` in `.streamlit/secrets.toml` for the LLM step).
