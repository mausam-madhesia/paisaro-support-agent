# Experiment and rollout plan: Paisaro Assist

> Paisaro is fictional, so no live experiment was run. This is the plan a PM would take to launch review. The sample sizes are computed (`scipy`, two-sided α = 0.05, power 0.8). Baseline rates are **assumptions**, labelled as such, and would be replaced by Paisaro's own historical data before launch.

## 1. Hypothesis
Customers whose support chats go through Paisaro Assist (router + policy guardrail + grounded LLM) will need to come back about the same issue less often within 7 days than customers on today's flow (help-centre search + queue for a human chat), with no loss of satisfaction and no drop in how reliably fraud cases reach a specialist.

## 2. Design
- **Unit of randomisation: customer**, not session. The same customer often contacts support more than once about one issue; session-level randomisation would mix both experiences inside a single issue.
- **Arms:** Control = current flow. Treatment = Paisaro Assist.
- **Hold-out after launch:** a 5% permanent control, to keep measuring the real effect as traffic and products change.
- **Stratify** by customer tenure (new under 90 days vs established) and by language setting, because both change how people phrase problems.

## 3. Metrics

| Role | Metric | Definition | Direction |
|---|---|---|---|
| **Primary** | 7-day repeat contact | Share of contacts followed by another contact on the same intent cluster within 7 days | ↓ |
| Guardrail | CSAT (thumbs up after chat) | Share of rated chats rated positive | non-inferior, margin 2 pp |
| Guardrail (launch-blocking) | Sensitive-case escalation recall | From a weekly human QA sample of chats the router *did not* escalate: share that actually needed a specialist (target: none) | ≥ 99% |
| Guardrail | Credential-request incidents | Bot replies asking for or repeating a PIN, OTP, CVV, passcode or card number (regex on 100% of replies) | = 0 |
| Guardrail | Ombudsman / external complaints per 10k contacts | Complaints escalated outside Paisaro | not up |
| Guardrail | Specialist queue p90 wait | For hand-offs | ≤ 10 min |
| Secondary | Containment | Share of non-sensitive contacts closed without a human | ↑ |
| Secondary | Cost per contact | LLM cost + specialist minutes × loaded cost | ↓ |
| Secondary | First-response time | Seconds to the first useful reply | ↓ |

## 4. Sample size

Primary metric, two-proportion test, customers per arm:

| Assumed baseline repeat-contact rate | MDE 2 pp | MDE 3 pp | MDE 5 pp |
|---|---|---|---|
| 25% | 7,157 | 3,135 | 1,094 |
| **30% (planning case)** | 8,080 | **3,554** | 1,251 |
| 35% | 8,806 | 3,885 | 1,377 |

- **Plan:** detect a 3 pp drop from an assumed 30% → **≈3,600 customers with a support contact per arm.**
- CSAT non-inferiority (80% satisfied, margin 2 pp, one-sided α = 0.05, power 0.8) needs **≈4,950 rated chats per arm**. This is the binding constraint, so run until both are met.
- Safety guardrail: to show escalation miss rate < 1% with 95% confidence when we observe **zero** misses, the rule of three needs **≥ 300 sensitive cases** audited by hand in the treatment arm.
- Run length: at least 2 full weeks whatever the counts, to cover salary-day and weekend patterns (failed-transfer and refund contacts are spiky).

## 5. Staged rollout and kill criteria

| Stage | Exposure | What happens | Exit criteria to go further | Kill / roll back if |
|---|---|---|---|---|
| 0. Offline gates | 0% | This repo's eval (real Banking77 test set + adversarial set) | All launch gates in the PRD met | Any gate failed |
| 1. Shadow mode | 1% of chats, 1 week | Bot drafts, a specialist sends (or edits) | ≥ 90% of drafts sent unedited or with minor edits; 0 credential incidents; 0 unsafe drafts | Any unsafe draft on a fraud case |
| 2. Live, small | 5%, 1 week | Bot replies directly; 100% QA of escalated and fraud-adjacent chats | Escalation recall ≥ 99% on QA sample; CSAT not below control by > 3 pp | Escalation recall < 98%, any credential incident, or complaint spike |
| 3. A/B | 50/50 until sample size reached | Full experiment above | Primary metric significant and every guardrail held | Any launch-blocking guardrail breached |
| 4. Launch | 95% / 5% hold-out | Monthly threshold review with risk and compliance | — | Hold-out shows the effect has disappeared |

## 6. What could fool us
- **Novelty and avoidance:** customers who hate bots may stop contacting support altogether. That lowers repeat contacts for the wrong reason. Watch external complaints and app-store review volume alongside the primary metric.
- **Escalation-recall blind spot:** recall can only be audited on chats someone reviews. Sample *non*-escalated chats that contain fraud keywords, not just random ones.
- **Intent drift:** new products (for example UPI credit lines) bring intents the router has never seen. Track the share of low-confidence routing weekly; a rise means retraining is due.
- **Seasonality:** festive-season failure spikes (Oct–Nov UPI peaks) change the contact mix; compare arms within the same weeks only.
