# Hand audit of the LLM judge (real set, final run, 8 Dec 2026)

Done by reading each flagged claim against the help centre (`data/kb.md`) and the synthetic account data the agent's tools returned (all 154 real queries × 2 agents).

## A. Every claim the judge flagged (UNSUPPORTED or CONTRADICTED): 46

| Verdict | v0 | v1 | Total |
|---|---|---|---|
| Genuine error | 17 | 6 | **23** |
| Borderline | 3 | 1 | **4** |
| Judge false flag | 9 | 10 | **19** |
| **Flags** | 29 | 17 | 46 |
| Claims judged | 350 | 296 | |
| **Audited unsupported rate** | **4.9%** (5.7% with borderline) | **2.0%** (2.4% with borderline) | Fisher p = 0.058 |

**Genuine errors, examples**
- v0 states policy timelines without retrieving the article (refunds 5–7 days ×2, card delivery 5–7 days ×2, UPI "up to 24 hours", ATM "24–48 hours", card payments "3 to 5 working days" vs policy 3).
- v0 says customers can "view your PIN anytime in the app" (contradicts the help centre: the PIN is never shown).
- v0 says "I am transferring you to a specialist" **without calling the hand-off tool** (claims an action it did not take).
- v0 invents policies: crypto not supported, SWIFT salary transfers not supported, an in-app "refunds and fees section".
- v0 says it has no information on top-up limits (it searched 3 times; retrieval missed KB10).
- v1 says the daily ATM limit is **₹5,000** (policy ₹50,000; misread of the correct injected article; the number checker caught it too).
- v1 says Paisaro operates "in INR only" (Globe supports 12 currencies; that article was not injected).
- v1 says cards cannot be delivered abroad, and that Paisaro offers no FX discounts (neither is in the evidence).

**Judge false flags, examples:** offers of help ("I can connect you with a specialist"); restating the customer's problem; honest "I couldn't find that"; facts present in the injected article (reissue if needed, Activity, UTR, disposable cards, free UPI/IMPS/NEFT top-ups); "they will be with you shortly" (the hand-off tool returned "under 10 minutes").

**Judge precision on flags: 23/46 = 50%** (59% counting borderline as errors).

## B. Random sample of 20 claims the judge marked SUPPORTED (seed 1)
19 correct, 1 borderline (RBI's ATM reversal given as "5 working days"; the rule is T+5 days). No clear missed error.

## Takeaways
- Raw judge rates overstate real errors by about 2×. Audited: v1 2.0% vs v0 4.9% unsupported claims.
- The number checker and the judge have different blind spots (the checker flags correct arithmetic such as "11 other currencies"; the judge flags offers and restatements). Both are kept.
- Most genuine v0 errors are policy facts stated from memory or failed retrieval, which is what article injection in v1 targets. v1's remaining errors come from misreading the correct injected article (ATM limit ₹5,000 vs ₹50,000 in KB15), from gaps in the intent→article map (the currency question was mapped only to KB10, not the Globe article KB16), or from over-generalising.
