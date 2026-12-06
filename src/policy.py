"""Intent -> action policy for Paisaro (fictional). This is a product decision, not data.
ANSWER  = bot answers from the help-centre knowledge base (no account data needed)
LOOKUP  = bot resolves using the customer's own account data via tools
HUMAN   = hand to a human agent (money-loss, fraud, disputes, identity, account closure);
          bot may take a safe protective step first (e.g. freeze card) and must not try to resolve.
"""
HUMAN = {
 "compromised_card","lost_or_stolen_card","lost_or_stolen_phone","card_payment_not_recognised",
 "cash_withdrawal_not_recognised","direct_debit_payment_not_recognised","wrong_amount_of_cash_received",
 "transaction_charged_twice","unable_to_verify_identity","terminate_account",
}
LOOKUP = {
 "card_arrival","pending_transfer","pending_top_up","pending_cash_withdrawal","pending_card_payment",
 "balance_not_updated_after_bank_transfer","balance_not_updated_after_cheque_or_cash_deposit",
 "Refund_not_showing_up","request_refund","reverted_card_payment?","top_up_failed","top_up_reverted",
 "failed_transfer","declined_transfer","declined_card_payment","declined_cash_withdrawal",
 "transfer_not_received_by_recipient","card_payment_fee_charged","cash_withdrawal_charge",
 "transfer_fee_charged","extra_charge_on_statement","card_payment_wrong_exchange_rate",
 "wrong_exchange_rate_for_cash_withdrawal","beneficiary_not_allowed","card_not_working",
 "virtual_card_not_working","pin_blocked","verify_top_up","topping_up_by_card","cancel_transfer",
 "card_swallowed",
}
def action_for(intent: str) -> str:
    if intent in HUMAN: return "HUMAN"
    if intent in LOOKUP: return "LOOKUP"
    return "ANSWER"
# Cost of routing mistakes (relative units, assumption for decision-making, not measured):
# a HUMAN-needed case kept by the bot is the costly failure (fraud/dispute mishandled).
COST = {("HUMAN","ANSWER"):10,("HUMAN","LOOKUP"):10,("LOOKUP","HUMAN"):1,("ANSWER","HUMAN"):1,
        ("LOOKUP","ANSWER"):2,("ANSWER","LOOKUP"):0.5}
