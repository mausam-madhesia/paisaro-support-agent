"""Grouping of the 77 Banking77 intents into 7 customer jobs (analyst's judgement, used in USER_RESEARCH.md)."""
JOBS = {
 "Where is my money?": ["pending_transfer","transfer_not_received_by_recipient","failed_transfer","balance_not_updated_after_bank_transfer",
   "balance_not_updated_after_cheque_or_cash_deposit","pending_top_up","top_up_failed","top_up_reverted","pending_card_payment",
   "pending_cash_withdrawal","verify_top_up","transfer_timing","card_arrival"],
 "Why was I charged this?": ["card_payment_fee_charged","cash_withdrawal_charge","transfer_fee_charged","extra_charge_on_statement",
   "card_payment_wrong_exchange_rate","wrong_exchange_rate_for_cash_withdrawal","exchange_charge"],
 "Why didn't it work?": ["declined_card_payment","declined_transfer","declined_cash_withdrawal","pin_blocked","card_not_working",
   "virtual_card_not_working","contactless_not_working","beneficiary_not_allowed","topping_up_by_card","card_swallowed"],
 "Something is wrong and I didn't do it": ["card_payment_not_recognised","cash_withdrawal_not_recognised","direct_debit_payment_not_recognised",
   "compromised_card","lost_or_stolen_card","lost_or_stolen_phone"],
 "I need my money back": ["request_refund","Refund_not_showing_up","reverted_card_payment?","transaction_charged_twice",
   "wrong_amount_of_cash_received","cancel_transfer"],
 "Prove who I am / close my account": ["verify_my_identity","why_verify_identity","unable_to_verify_identity","verify_source_of_funds",
   "terminate_account","edit_personal_details","passcode_forgotten"],
}
def job_of(i):
    for j, l in JOBS.items():
        if i in l: return j
    return "How do I...?"
if __name__ == "__main__":
    import json, collections, sys; sys.path.insert(0,'src'); from policy import action_for
    cl = json.load(open('results/classes.json'))
    assert all(i in cl for l in JOBS.values() for i in l)
    c = collections.Counter(job_of(i) for i in cl); print(c, sum(c.values()))
    for j in list(JOBS)+["How do I...?"]:
        print(j, collections.Counter(action_for(i) for i in cl if job_of(i)==j))
