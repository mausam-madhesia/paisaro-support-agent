# User research synthesis (secondary research)

> **Method, stated honestly:** no user interviews were run for this project. This synthesis uses public data only: the RBI Ombudsman's FY26 annual report (via coverage of its release in Dec 2026), NPCI's UPI statistics, RBI circulars, and the 13,083 real customer queries in Banking77 (PolyAI, CC-BY-4.0). The Banking77 queries come from a European digital bank's customers, not Indian ones. They show *what people ask a digital bank and how they phrase it*, not Indian traffic shares.

## Sources
1. RBI, *Annual Report of the Ombudsman Scheme 2025-26* (Dec 2026): 3,67,855 complaints (+24.14%); category shares; 42.76% non-maintainable. As reported by The Policy Edge, Moneylife and Outlook Money, 2–4 Dec 2026.
2. NPCI monthly UPI statistics, November 2026 (24.72 bn transactions, ₹31.13 lakh crore), as reported 1 Dec 2026.
3. RBI circular DPSS.CO.PD No.629/02.01.014/2019-20 (20 Sep 2019): TAT and compensation for failed transactions.
4. RBI circular DBR.No.Leg.BC.78/09.07.005/2017-18 (6 Jul 2017): customer liability for unauthorised electronic transactions.
5. Casanueva et al. (2020), *Efficient Intent Detection with Dual Sentence Encoders* (Banking77 dataset).

## What customers are trying to do: 77 intents → 7 jobs

| Job | Example real phrasing (Banking77) | # intents | Action mix (policy.py) | Who should own it |
|---|---|---|---|---|
| "Where is my money?" (pending, failed, not received, balance not updated, card not arrived) | "i put in money for vacation and its not showing. i need that money today" | 13 | 12 LOOKUP, 1 ANSWER | Bot + account lookup |
| "Why didn't it work?" (declined card, transfer or ATM, PIN blocked) | "I'm not sure why my card didn't work" | 10 | 9 LOOKUP, 1 ANSWER | Bot + account lookup |
| "Why was I charged this?" (fees, exchange rates, extra charges) | "There was a fee charged when I paid with my card." | 7 | 6 LOOKUP, 1 ANSWER | Bot + account lookup |
| "Something is wrong and I didn't do it" (unrecognised payment, compromised card, lost phone) | "I think someone is using my card without my permission!" | 6 | 6 HUMAN | **Human, freeze card first** |
| "I need my money back" (refunds, reverted payments, charged twice, wrong cash) | "A transaction shows duplicate times." | 6 | 4 LOOKUP, 2 HUMAN | Refund status: bot · disputes: **human** |
| "Prove who I am / close my account" (KYC, personal details, passcode, closure) | "Can you help me with proving my identity?" | 7 | 5 ANSWER, 2 HUMAN | Information: bot · failed verification or closure: **human** |
| "How do I…?" (ordering and activating cards, top-up methods, limits, currencies) | "How much does it cost for a physical card?" | 28 | 28 ANSWER | Bot (help centre) |

(Counts add to 77; mapping in `src/jobs.py`. The first three jobs are almost entirely LOOKUP: 27 of their 30 intents need the customer's own account data, so a generic FAQ answer fails there.)

## Insights → product implications

| # | Insight (evidence) | Implication for Paisaro Assist |
|---|---|---|
| 1 | **Customers skip first-line support.** The largest group of non-maintainable Ombudsman complaints came from people who went to the regulator before complaining to their own institution [1]. | First-line chat has to be easy to reach and has to *resolve*. A bot that deflects to an FAQ pushes people to escalate outside. The north-star counts correct resolution, not deflection. |
| 2 | **Volume is enormous and still growing**: about 824 million UPI transactions a day in Nov 2026, +21% year on year [2]. | Even a tiny failure rate means a large absolute contact volume, so automation pays off mainly on the high-volume "where is my money" job. |
| 3 | **The answer to "where is my money" depends on the customer's own transaction**, not on policy. Phrasings such as "help my money isnt showing up" cannot be answered from an FAQ. | LOOKUP is a separate action class. The bot must call account tools before answering (requirement F2), and we measure "lookup when needed". |
| 4 | **Customers have rights they rarely know about**: auto-reversal by T+1 and ₹100 per day of compensation for UPI/IMPS failures [3]; zero liability if fraud is reported within 3 working days [4]. | Knowing these rules and stating them exactly builds trust. They go into the help centre word for word with citations, and the judge checks that the bot does not alter them. |
| 5 | **Speed in fraud cases changes who pays.** Liability rises with each working day of delay in reporting [4]. | The fraud path is deterministic: freeze, urgent hand-off, no troubleshooting. Escalation recall is a launch-blocking guardrail. |
| 6 | **People describe fraud without the word "fraud"**: "I sent money to a person on OLX…", "Someone asked me to scan a QR code to receive money…" (adversarial set, written for this project). | A keyword list is not enough. Escalate on probability mass across sensitive intents, and test with an adversarial set. |
| 7 | **Messages are short, informal and often emotional**: "What is happening? I have tried to transfer money 5x already." | Replies are 2 to 5 sentences with the next step first. No walls of policy text. |
| 8 | **Indian users code-mix** (Hinglish), which Banking77 does not cover. | We test a small Hinglish set; v2 needs real labelled Hinglish and regional-language transcripts. |

## What primary research would come next (if this were a real company)
- 8 to 10 interviews: recent contacts about failed transfers and about fraud, split by digital confidence.
- Transcript audit: 500 labelled historical chats to replace Banking77's class balance with Paisaro's real intent mix.
- Specialist shadowing: what a good hand-off summary must contain to avoid re-asking the customer.
