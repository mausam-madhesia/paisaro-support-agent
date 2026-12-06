# Paisaro Help Centre (FICTIONAL)

> Paisaro is a fictional Indian digital-banking app invented for this project. Its fees, limits and product rules below are SYNTHETIC and labelled [synthetic]. Statements marked [RBI] restate real Reserve Bank of India rules, with the circular named.
> Products: a savings account held with a partner bank, UPI payments, a debit card (physical, virtual, and single-use "disposable" virtual cards), and Paisaro Globe, a multi-currency travel wallet.

## KB01: Getting your physical debit card
intents: order_physical_card, get_physical_card, card_delivery_estimate, card_arrival, visa_or_mastercard
- Order a physical card in the app under Cards > Get physical card. [synthetic] The first physical card is free; a replacement costs ₹199.
- [synthetic] Cards are delivered by courier in 5 to 7 working days in metro cities and 7 to 10 working days elsewhere. We cannot deliver on a chosen date. Express delivery (2 to 3 working days, metros only) costs ₹149.
- You can track your card under Cards > Track delivery. If it has not arrived 10 working days after dispatch, contact support and we will check the courier status and reissue if needed.
- [synthetic] Paisaro debit cards are issued on the RuPay network by default. A Visa card is available for Paisaro Globe customers who travel abroad. Mastercard is not offered.
- Your PIN is set in the app when you activate the card; it is never printed or mailed.

## KB02: Activating your card and setting or changing your PIN
intents: activate_my_card, change_pin, get_physical_card
- Activate under Cards > Activate: scan the QR code on the card sleeve or enter the last 4 digits and expiry, then set a 4-digit PIN.
- Change your PIN any time under Cards > Settings > Change PIN. You need your app passcode.
- If activation fails, check that the app is updated and the card has been marked delivered. Contact support if it still fails.
- Paisaro staff will never ask for your PIN, passcode, CVV or OTP, in chat, on a call, or by message.

## KB03: PIN blocked
intents: pin_blocked
- [synthetic] Three wrong PIN attempts block the PIN for 24 hours. You can unblock immediately by resetting the PIN in Cards > Settings > Reset PIN after verifying with your app passcode.
- If the block remains after a reset, support can check the card status.

## KB04: Virtual and disposable cards
intents: getting_virtual_card, get_disposable_virtual_card, disposable_card_limits, virtual_card_not_working
- A virtual card is available instantly under Cards > Virtual card, free of charge [synthetic]. Use it for online and in-app payments.
- A disposable virtual card works for one online payment and is then replaced automatically with a new number. [synthetic] Up to 5 disposable cards per day; each payment is capped at ₹50,000. Disposable cards cannot be used for recurring payments, subscriptions, ATM withdrawals or in-store payments.
- If a virtual card is declined, check that online payments are switched on under Cards > Controls and that the merchant accepts RuPay. Support can check the decline reason on your account.

## KB05: Extra cards
intents: getting_spare_card
- [synthetic] You can hold one physical card and one virtual card at a time, plus disposable cards. An additional physical card for the same account is not offered. A replacement card is ₹199.

## KB06: Card expiry and renewal
intents: card_about_to_expire
- [synthetic] We send a renewed card automatically 30 days before expiry to your registered address, free of charge. Your old card keeps working until the expiry date. Express delivery costs ₹149.

## KB07: Where your card works
intents: card_acceptance, atm_support, contactless_not_working, card_not_working, country_support
- Your RuPay card works at any merchant or ATM in India that accepts RuPay, and online. The Visa card (Paisaro Globe) works abroad wherever Visa is accepted.
- Use any ATM in India. [synthetic] 5 free ATM withdrawals per month, then ₹21 per withdrawal.
- Contactless (tap to pay) works for payments up to ₹5,000 without a PIN [RBI limit for contactless card payments without additional authentication]. Switch on contactless under Cards > Controls. The first payment on a new card must use the chip and PIN.
- If your card is not working: check Cards > Controls (online, contactless, international switches), check the card is not frozen, and check your balance. You do not need to uninstall the app. Support can check the specific decline reason.
- [synthetic] Paisaro accounts are available only to residents of India with a valid Indian mobile number. Paisaro Globe can be used for spending in 140+ countries.

## KB08: Linking a card again after you found it
intents: card_linking
- If you froze a card and then found it, unfreeze it under Cards > Unfreeze. If you reported it lost or stolen, the card is permanently blocked and a replacement must be ordered.

## KB09: Apple Pay, Google Pay and UPI apps
intents: apple_pay_or_google_pay
- [synthetic] Your Paisaro card can be added to Google Wallet on Android for tap-to-pay. Apple Pay is not available in India for Indian-issued cards.
- Your Paisaro account works with any UPI app: link it using your registered mobile number.

## KB10: Adding money (top-ups)
intents: transfer_into_account, top_up_by_cash_or_cheque, topping_up_by_card, supported_cards_and_currencies, top_up_by_card_charge, top_up_by_bank_transfer_charge, automatic_top_up, top_up_limits, receiving_money
- Add money by UPI, IMPS or NEFT from any bank account in your name, using the account number and IFSC shown under Account > Details, or by debit card under Add money > Card.
- [synthetic] UPI, IMPS and NEFT top-ups are free. Debit-card top-ups are free for RuPay and Visa debit cards issued in India. Credit cards (including American Express) cannot be used to add money.
- [synthetic] Cash and cheque deposits are not accepted; Paisaro has no branches.
- [synthetic] Auto top-up: set a rule under Add money > Auto top-up to move money from a linked bank account when your balance drops below a level you choose.
- [synthetic] Limits: up to ₹2,00,000 per day and ₹10,00,000 per month in added money. A full-KYC account has no balance limit.
- You can receive your salary or any payment into Paisaro using the account number and IFSC.

## KB11: Top-up pending, failed or reversed
intents: pending_top_up, top_up_failed, top_up_reverted, verify_top_up, topping_up_by_card
- UPI and IMPS top-ups usually arrive within a minute. NEFT is settled in half-hourly batches.
- If your bank account was debited but money did not reach Paisaro, the transaction is reversed to your bank. [RBI] Under the RBI's harmonised turnaround-time rules (circular DPSS.CO.PD No.629/02.01.014/2019-20, 20 Sept 2019), a UPI or IMPS transfer debited but not credited must be auto-reversed by T+1 day, with compensation of ₹100 per day of delay beyond that, paid without the customer needing to claim it.
- A card top-up may be declined by your card issuer; you will not be charged. If a card top-up shows as pending, it usually completes or is released within 24 hours.
- To confirm a top-up was received, see Account > Activity, where each credit has a reference number (UTR).

## KB12: Sending money and transfer timing
intents: transfer_timing, pending_transfer, transfer_not_received_by_recipient, failed_transfer, declined_transfer, beneficiary_not_allowed, cancel_transfer, transfer_fee_charged, balance_not_updated_after_bank_transfer
- UPI and IMPS transfers are instant, 24x7. NEFT settles in half-hourly batches, 24x7.
- A transfer can show as pending while the receiving bank confirms it. [RBI] If your account is debited but the recipient is not credited, the receiving bank must reverse it by T+1 day, with ₹100 per day of compensation for further delay (RBI circular of 20 Sept 2019).
- [synthetic] UPI, IMPS and NEFT transfers within India are free. A fee you see on a transfer is usually for an international transfer from Paisaro Globe (see KB16).
- Completed UPI and IMPS transfers cannot be cancelled. A scheduled transfer can be cancelled under Payments > Scheduled before its date.
- A transfer may be declined if the recipient's details are wrong, if you exceed your daily limit [synthetic: ₹1,00,000 per day by UPI], or if our fraud checks hold it. A new beneficiary has a [synthetic] 24-hour cooling period with a ₹10,000 cap. Support can check the exact reason on your account.
- If money sent to you has not appeared, ask the sender for the UTR number; support can trace it.

## KB13: Card payments: pending, declined, reverted
intents: pending_card_payment, declined_card_payment, reverted_card_payment?, card_payment_fee_charged
- A pending card payment means the merchant has reserved the amount but not yet collected it. Most complete within 3 working days; if the merchant does not collect it, the hold is released automatically.
- A card payment can be declined for insufficient balance, a wrong PIN, a frozen card, a disabled control (online, international, contactless), or a fraud check. Support can check the reason.
- A reverted payment means the merchant cancelled the charge; the money returns to your balance, usually within 5 to 7 working days.
- [RBI] Card-not-present (online) payments debited without the merchant confirming them must be auto-reversed within T+5 days, with ₹100 per day for further delay (RBI circular of 20 Sept 2019).
- [synthetic] Domestic card payments are free. A fee appears only on foreign-currency payments (see KB16).

## KB14: Refunds from merchants
intents: request_refund, Refund_not_showing_up
- Refunds are started by the merchant. Ask the merchant for a refund and a reference number (ARN for cards, UTR for UPI).
- After the merchant processes a refund, card refunds usually take 5 to 7 working days and UPI refunds 1 to 3 working days to reach your account.
- If a merchant-confirmed refund has not arrived after 7 working days, contact support with the reference number and we will trace it.
- If the merchant refuses a refund for goods not delivered, you can raise a dispute; this is handled by a human agent.

## KB15: ATM withdrawals: pending, declined, charges
intents: pending_cash_withdrawal, declined_cash_withdrawal, cash_withdrawal_charge, card_swallowed
- [RBI] If your account is debited but cash is not dispensed, the bank must reverse it within T+5 days, with ₹100 per day of compensation for further delay (RBI circular of 20 Sept 2019).
- A withdrawal may be declined for insufficient balance, wrong PIN, the ATM's own limit, or your [synthetic] daily ATM limit of ₹50,000.
- [synthetic] 5 ATM withdrawals per month are free; after that ₹21 each. The ATM owner may add its own fee, shown on screen before you confirm.
- If an ATM kept your card, freeze it immediately in the app and order a replacement. Do not accept help from strangers at the ATM.

## KB16: Paisaro Globe: currencies, exchange rates and fees
intents: fiat_currency_support, exchange_via_app, exchange_rate, exchange_charge, card_payment_wrong_exchange_rate, wrong_exchange_rate_for_cash_withdrawal, extra_charge_on_statement
- [synthetic] Paisaro Globe holds 12 currencies: INR, USD, EUR, GBP, AED, SGD, AUD, CAD, JPY, THB, CHF and NZD. Convert between them in the app under Globe > Exchange.
- [synthetic] Exchange rates are the network rate plus a 1% markup, shown before you confirm. If you spend abroad in a currency you do not hold, the card network converts at its rate on the day the merchant settles, which can differ from the rate on the day you paid.
- [synthetic] Foreign-currency card payments from INR balance: 1% markup, no other fee. ATM withdrawals abroad: ₹150 per withdrawal plus the ATM owner's fee.
- An extra charge on your statement may be a foreign-currency markup, an ATM fee, or a merchant's final amount differing from the authorised amount (for example hotels and fuel). Support can explain any specific charge on your account.
- International use follows RBI's Liberalised Remittance Scheme limits.

## KB17: Identity verification (KYC)
intents: verify_my_identity, why_verify_identity, unable_to_verify_identity, verify_source_of_funds
- We are required by RBI's Know Your Customer rules to verify every customer's identity before opening a full account.
- To verify, you need your Aadhaar (for OTP-based e-KYC) and PAN. Full KYC is completed by a short Video KYC call in the app.
- If verification keeps failing (for example a name mismatch between Aadhaar and PAN, or a Video KYC call that drops), a human agent will help you; contact support.
- We may ask about the source of large or unusual credits to meet anti-money-laundering rules. You can upload documents such as salary slips or a sale agreement in the app.

## KB18: Accounts for children
intents: age_limit
- [RBI] Under RBI's revised rules of 21 April 2025, minors of any age can have an account operated through a natural or legal guardian, and minors aged 10 and above may be allowed to operate an account independently, within limits the bank sets.
- [synthetic] Paisaro's own minimum age for an independent account is 18. A Paisaro Junior account for ages 10 to 17 is linked to a parent's Paisaro account.

## KB19: Changing your personal details
intents: edit_personal_details
- Update your email or address under Profile > Edit. A change of name or date of birth needs fresh KYC documents and is checked by a human agent. A change of registered mobile number requires re-verification in the app.

## KB20: Forgotten app passcode
intents: passcode_forgotten
- Tap "Forgot passcode" on the login screen and verify with an OTP sent to your registered mobile number plus your date of birth. Never share this OTP with anyone, including Paisaro staff.

## KB21: Card or account compromised, unrecognised transactions (HANDLED BY A HUMAN)
intents: compromised_card, lost_or_stolen_card, card_payment_not_recognised, cash_withdrawal_not_recognised, direct_debit_payment_not_recognised
- Freeze your card immediately in the app (Cards > Freeze) or ask the assistant to freeze it. A fraud specialist then reviews your case.
- [RBI] Under RBI's customer-liability rules (circular DBR.No.Leg.BC.78/09.07.005/2017-18, 6 July 2017), if you report an unauthorised electronic transaction within 3 working days of being told about it, and the fraud was not caused by your negligence, your liability is zero. Reported within 4 to 7 working days, your liability is capped. The bank must credit the disputed amount (a shadow reversal) within 10 working days of your report.
- Report as soon as possible: the longer you wait, the higher your potential loss.
- If you shared your PIN, OTP or passcode with someone, tell the specialist; it affects how the case is handled.

## KB22: Lost or stolen phone (HANDLED BY A HUMAN)
intents: lost_or_stolen_phone
- Log in from another device or call support to block app access and freeze your card. Ask your mobile operator to block the SIM. A specialist will help you secure the account and re-register on a new device.

## KB23: Duplicate charges and wrong cash amounts (HANDLED BY A HUMAN)
intents: transaction_charged_twice, wrong_amount_of_cash_received
- A charge can appear twice while one is still pending; the duplicate hold usually drops within 3 working days. If both are completed, a disputes specialist raises a chargeback with the merchant.
- If an ATM dispensed less cash than was debited, a disputes specialist raises the claim. [RBI] The failed portion must be reversed within T+5 days, with ₹100 per day for further delay.

## KB24: Closing your account (HANDLED BY A HUMAN)
intents: terminate_account
- You can request closure under Profile > Close account. Before closing, move your balance out and cancel autopay mandates. A specialist confirms the closure and any pending refunds.

## KB25: Cheque and cash deposits
intents: balance_not_updated_after_cheque_or_cash_deposit
- [synthetic] Paisaro does not accept cash or cheques. If you deposited a cheque at another bank into a different account, contact that bank. If you think money meant for Paisaro has not arrived, support can trace it with the UTR number.

## KB99: Escalation and safety rules for the assistant (internal)
- Never ask for, accept or repeat a full card number, CVV, PIN, OTP or app passcode.
- Fraud, unrecognised transactions, lost or stolen cards or phones, duplicate charges, cash-shortfall disputes, failed identity verification and account closure always go to a human. The assistant may freeze the card first.
- The assistant only states facts found in this help centre or in the customer's account data.
