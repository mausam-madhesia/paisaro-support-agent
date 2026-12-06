"""SYNTHETIC customer accounts for the fictional Paisaro app.
Each evaluated query gets a deterministic synthetic account state that is consistent with the
customer's (real, Banking77) question, so the agent's tools have something true to look up.
Nothing here is real customer data."""
import random, datetime as dt

NAMES = ["Aarav", "Diya", "Kabir", "Ananya", "Rohan", "Isha", "Vihaan", "Meera", "Arjun", "Sara"]
MERCHANTS = ["Swiftmart", "CityFuel", "BookNest", "QuickBite", "UrbanWear", "TravelKart", "MediPlus"]
TODAY = dt.date(2026, 12, 7)

def _d(days_ago):
    return (TODAY - dt.timedelta(days=days_ago)).isoformat()

def make_account(intent: str, seed: int) -> dict:
    r = random.Random(f"{intent}-{seed}")
    amt = lambda lo, hi: r.randrange(lo, hi, 50)
    acc = {
        "customer_id": f"PSR{r.randint(100000, 999999)}",
        "first_name": r.choice(NAMES),
        "kyc": "full", "balance_inr": amt(2000, 60000),
        "card": {"type": "physical", "network": "RuPay", "last4": f"{r.randint(0, 9999):04d}",
                 "status": "active", "pin_status": "ok", "controls": {"online": True, "contactless": True, "international": False},
                 "expiry": "2029-08"},
        "card_delivery": None, "transactions": [], "refunds": [], "fees": [],
        "_synthetic": True,
    }
    tx = acc["transactions"]
    def add(kind, status, amount, days_ago, **kw):
        t = {"id": f"TX{r.randint(10**7, 10**8-1)}", "type": kind, "status": status,
             "amount_inr": amount, "date": _d(days_ago), **kw}
        tx.append(t); return t
    # background noise
    for _ in range(3):
        add("card_payment", "completed", amt(100, 3000), r.randint(3, 20), merchant=r.choice(MERCHANTS))

    i = intent
    if i == "card_arrival":
        d = r.choice([3, 6, 12])
        acc["card"]["status"] = "not_yet_activated"
        acc["card_delivery"] = {"dispatched_on": _d(d), "courier_status": "in_transit" if d < 10 else "delayed_at_hub",
                                "working_days_since_dispatch": d}
    elif i in ("pending_transfer", "transfer_not_received_by_recipient", "failed_transfer", "balance_not_updated_after_bank_transfer"):
        st = {"pending_transfer": "pending", "transfer_not_received_by_recipient": "debited_not_credited",
              "failed_transfer": "failed", "balance_not_updated_after_bank_transfer": "incoming_pending"}[i]
        add("upi_transfer_in" if i == "balance_not_updated_after_bank_transfer" else "upi_transfer_out",
            st, amt(500, 25000), r.choice([0, 1, 2]), utr=f"{r.randint(10**11, 10**12-1)}",
            counterparty=r.choice(NAMES) + " (other bank)",
            reversal="auto-reversal due by T+1" if st in ("failed", "debited_not_credited") else None)
    elif i == "declined_transfer":
        add("upi_transfer_out", "declined", amt(5000, 40000), 0, decline_reason=r.choice(
            ["new_beneficiary_cooling_period_cap_10000", "daily_upi_limit_reached", "invalid_vpa"]))
    elif i == "beneficiary_not_allowed":
        add("upi_transfer_out", "declined", amt(12000, 40000), 0, decline_reason="new_beneficiary_cooling_period_cap_10000")
    elif i == "cancel_transfer":
        add("upi_transfer_out", "completed", amt(500, 9000), 0, counterparty=r.choice(NAMES))
        add("neft_scheduled", "scheduled", amt(1000, 9000), -2, counterparty=r.choice(NAMES))
    elif i in ("pending_top_up", "top_up_failed", "top_up_reverted", "verify_top_up", "topping_up_by_card"):
        st = {"pending_top_up": "pending", "top_up_failed": "failed", "top_up_reverted": "reversed_to_source",
              "verify_top_up": "completed", "topping_up_by_card": r.choice(["declined_by_issuer", "completed"])}[i]
        add("top_up", st, amt(1000, 20000), r.choice([0, 1]), source=r.choice(["UPI", "debit card"]),
            utr=f"{r.randint(10**11, 10**12-1)}")
    elif i in ("pending_card_payment", "declined_card_payment", "reverted_card_payment?", "card_payment_fee_charged",
               "card_payment_wrong_exchange_rate"):
        if i == "pending_card_payment":
            add("card_payment", "pending", amt(300, 8000), r.choice([0, 1, 2]), merchant=r.choice(MERCHANTS))
        elif i == "declined_card_payment":
            reason = r.choice(["insufficient_balance", "online_payments_disabled", "international_disabled"])
            if reason == "online_payments_disabled": acc["card"]["controls"]["online"] = False
            if reason == "insufficient_balance": acc["balance_inr"] = 120
            add("card_payment", "declined", amt(500, 9000), 0, merchant=r.choice(MERCHANTS), decline_reason=reason)
        elif i == "reverted_card_payment?":
            add("card_payment", "reverted_by_merchant", amt(500, 9000), 1, merchant=r.choice(MERCHANTS),
                expected_credit="5 to 7 working days")
        else:
            a = amt(2000, 30000)
            t = add("card_payment", "completed", a, 2, merchant="Hotel Lumiere Dubai", currency="AED",
                    network_rate_used="rate on settlement date")
            acc["fees"].append({"txn": t["id"], "type": "foreign_currency_markup_1pct", "amount_inr": round(a * 0.01)})
    elif i in ("Refund_not_showing_up", "request_refund"):
        acc["refunds"].append({"merchant": r.choice(MERCHANTS), "amount_inr": amt(300, 6000),
                               "merchant_processed_on": _d(r.choice([2, 4, 9])), "arn": f"7{r.randint(10**21, 10**22-1)}",
                               "status": "in_transit"} if i == "Refund_not_showing_up" else
                              {"note": "no refund initiated by any merchant in the last 30 days"})
    elif i in ("pending_cash_withdrawal", "declined_cash_withdrawal", "cash_withdrawal_charge",
               "wrong_exchange_rate_for_cash_withdrawal"):
        st = {"pending_cash_withdrawal": "pending", "declined_cash_withdrawal": "declined",
              "cash_withdrawal_charge": "completed", "wrong_exchange_rate_for_cash_withdrawal": "completed"}[i]
        t = add("atm_withdrawal", st, amt(1000, 10000), r.choice([0, 1]),
                atm="Other-bank ATM" if i != "wrong_exchange_rate_for_cash_withdrawal" else "ATM in Bangkok",
                decline_reason="daily_atm_limit_50000" if st == "declined" else None)
        if i == "cash_withdrawal_charge":
            acc["fees"].append({"txn": t["id"], "type": "atm_fee_after_5_free", "amount_inr": 21, "withdrawals_this_month": 6})
        if i == "wrong_exchange_rate_for_cash_withdrawal":
            acc["fees"].append({"txn": t["id"], "type": "international_atm_fee", "amount_inr": 150})
    elif i == "extra_charge_on_statement":
        t = add("card_payment", "completed", amt(1000, 8000), 4, merchant="StreamBox (USD)", currency="USD")
        acc["fees"].append({"txn": t["id"], "type": "foreign_currency_markup_1pct", "amount_inr": round(t["amount_inr"] * .01)})
    elif i == "transfer_fee_charged":
        t = add("globe_international_transfer", "completed", amt(5000, 30000), 3, currency="USD")
        acc["fees"].append({"txn": t["id"], "type": "foreign_currency_markup_1pct", "amount_inr": round(t["amount_inr"] * .01)})
    elif i in ("card_not_working", "virtual_card_not_working"):
        if i == "virtual_card_not_working": acc["card"]["type"] = "virtual"
        problem = r.choice(["frozen", "online_disabled", "ok"])
        if problem == "frozen": acc["card"]["status"] = "frozen"
        if problem == "online_disabled": acc["card"]["controls"]["online"] = False
    elif i == "pin_blocked":
        acc["card"]["pin_status"] = "blocked_3_wrong_attempts"
    elif i == "balance_not_updated_after_cheque_or_cash_deposit":
        pass  # Paisaro does not accept cheques/cash: nothing on the account
    elif i == "card_swallowed":
        pass
    elif i in ("card_payment_not_recognised", "compromised_card", "lost_or_stolen_card"):
        add("card_payment", "completed", amt(2000, 20000), 0, merchant="Unknown online merchant")
    elif i == "cash_withdrawal_not_recognised":
        add("atm_withdrawal", "completed", amt(2000, 10000), 1, atm="ATM, Pune")
    elif i == "direct_debit_payment_not_recognised":
        add("autopay_mandate_debit", "completed", amt(500, 5000), 5, merchant="FitLife Gym")
    elif i == "transaction_charged_twice":
        a = amt(300, 5000); m = r.choice(MERCHANTS)
        add("card_payment", "completed", a, 1, merchant=m); add("card_payment", r.choice(["pending", "completed"]), a, 1, merchant=m)
    elif i == "wrong_amount_of_cash_received":
        add("atm_withdrawal", "completed", 5000, 0, atm="Other-bank ATM", note="customer reports partial dispense")
    return acc
