"""Business case for Paisaro Assist. Every input is either MEASURED (from this repo's eval) or an
ASSUMPTION (labelled, with a sensitivity range). Output: docs/business_case_table.md"""
import json, itertools
S = json.load(open('results/score_summary.json'))
R = json.load(open('results/router_test.json'))
v1 = S['real/v1']
MEAS = dict(
    bot_cost_usd=v1['cost_per_conv_usd'],                 # measured tokens x Gemini 3.5 Flash-Lite paid list price
    containment=R['chosen']['containment'],                 # router policy on full real test set (n=3,080)
    human_share_in_test=400/3080)                           # Banking77 test is class-balanced -> not a traffic estimate
A = dict(  # ASSUMPTIONS
    monthly_contacts=100_000,        # contacts/month for a mid-size digital bank (assumption)
    sensitive_share=0.10,            # share of contacts that truly need a specialist (assumption; Banking77 train has 13.6% HUMAN-intent rows)
    salary_inr=325_000,              # Payscale India 2026 avg, customer support rep with online-chat skills
    overhead_mult=1.4,               # loaded cost (benefits, tools, supervision, seats) (assumption)
    productive_hours=1_700,          # per FTE per year (assumption)
    handle_min=10,                   # specialist minutes per chat contact (assumption)
    inr_per_usd=88,                  # FX (assumption)
    repeat_penalty=0.10,             # share of bot-contained contacts that come back to a human anyway (assumption)
)
def model(a, m):
    hourly = a['salary_inr'] * a['overhead_mult'] / a['productive_hours']
    human_cost = hourly * a['handle_min'] / 60
    n = a['monthly_contacts']; ns = n * a['sensitive_share']; nb = n - ns
    base = n * human_cost                                             # today: every contact handled by a human
    contained = nb * m['containment'] * (1 - a['repeat_penalty'])     # resolved by bot for good
    to_human = n - contained
    bot = n * m['bot_cost_usd'] * a['inr_per_usd']                    # bot sees every contact first
    new = to_human * human_cost + bot
    return dict(human_cost_per_chat=human_cost, base=base, new=new, saving=base - new, saving_pct=(base - new) / base,
                bot_cost_per_contact_inr=m['bot_cost_usd'] * a['inr_per_usd'], fte_freed=contained * a['handle_min'] / 60 / (a['productive_hours'] / 12))
if __name__ == '__main__':
    b = model(A, MEAS)
    L = ["| Input | Value | Type |", "|---|---|---|"]
    L += [f"| Bot cost per contact (LLM, paid list price) | ${MEAS['bot_cost_usd']:.5f} (₹{b['bot_cost_per_contact_inr']:.3f}) | measured |",
          f"| Containment of non-sensitive contacts (router policy) | {MEAS['containment']:.1%} | measured, n=2,680 |"]
    for k, v in A.items(): L.append(f"| {k} | {v:,} | assumption |")
    L += ["", f"**Base case:** human cost per chat ₹{b['human_cost_per_chat']:.0f}; monthly support cost ₹{b['base']/1e5:.1f} lakh today → ₹{b['new']/1e5:.1f} lakh with Paisaro Assist; saving ₹{b['saving']/1e5:.1f} lakh/month ({b['saving_pct']:.0%}), ≈{b['fte_freed']:.0f} FTE of chat time freed for complex cases.", "",
          "**Sensitivity (saving % of support cost):**", "", "| Handle time → / repeat-contact penalty ↓ | 6 min | 10 min | 15 min |", "|---|---|---|---|"]
    for rp in (0.05, 0.10, 0.25, 0.40):
        row = [f"{rp:.0%}"]
        for hm in (6, 10, 15):
            a = dict(A, handle_min=hm, repeat_penalty=rp); row.append(f"{model(a, MEAS)['saving_pct']:.0%}")
        L.append("| " + " | ".join(row) + " |")
    L += ["", "| Sensitive share → | 5% | 10% | 20% | 30% |", "|---|---|---|---|---|",
          "| Saving % | " + " | ".join(f"{model(dict(A, sensitive_share=s), MEAS)['saving_pct']:.0%}" for s in (.05, .1, .2, .3)) + " |"]
    open('docs/business_case_table.md', 'w').write("\n".join(L)); print("\n".join(L))
