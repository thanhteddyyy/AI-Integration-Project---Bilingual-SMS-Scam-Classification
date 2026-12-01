"""Keyword rules that suggest an English tier-2 class ("impersonated entity first", as in Vietnamese).

Used (1) to pre-fill the review file (scripts/export_en_tier2_review.py) and (2) to fix IMC25 rows labelled
other_scam whose text clearly names another scenario (scripts/build_tier2_en_data.py). Accuracy of both
uses is measured against the human-reviewed gold set and written to the tier-2 English report.
"""
from __future__ import annotations

import re

# Ordered: the first matching rule wins. Specific impersonated entities come before generic words
# ("pay the redelivery fee by card" is delivery, not banking).
RULES: list[tuple[str, str, str]] = [
    (
        "social_impersonation",
        "S1 family member / wrong number / new phone",
        r"\b(hi|hey|hello)?\s*(mum|mom|mam|dad|mummy|daddy)\b|wrong number|(this is|it'?s|here'?s) my new (phone|number)|new phone"
        r"|my (old )?phone (is )?(broke|broken|lost)|is this .{0,20}\?|sorry to bother you|we met (at|on)|remember me"
        r"|can you (please )?transfer",
    ),
    (
        "prize_lottery",
        "P1 prize / winner / gift",
        r"\b(won(?!['’]t)|winner|win|lottery|jackpot|congratulations?|congrats|gift ?card|voucher|reward|giveaway|raffle"
        r"|selected to receive|free (iphone|gift)|claim your|complimentary|cash await\w*|lucky day|awarded|bonus|sweepstakes?)\b"
        r"|\bprize",
    ),
    (
        "delivery_logistics",
        "D1 courier / parcel",
        r"\b(usps|u\.s\.p\.s|fedex|dhl|d\.h\.l|d-h-l|ups|u\.p\.s|royal ?mail|evri|hermes|parcel ?force|canada ?post|auspost"
        r"|australia post|post ?office|postal|la poste|correos|post ?nl|postnord|yodel|dpd|gls|aramex|courier|parcel|package"
        r"|pack ?age|paket|paquete|pakke\w*|posthus|shipment|redeliver\w*|delivery|deiivery|tracking|u-s-p-s"
        r"|your item (was|will|could)|info provided for your item|(update|find) your address|did not find your address)\b",
    ),
    (
        "gov_utility_services",
        "G1 government / tax / toll / fine",
        r"\b(irs|hmrc|gov(ernment)?|govt|govuk|dvla|dmv|medicare|medicaid|social security|ssa|nhs|council tax"
        r"|tax (refund|rebate|return)|stimulus|toll(?!\s*-?\s*free)\w*|e-?zpass|fastrak|sunpass|ezdrive|penalty|court|police|customs"
        r"|immigration|census|covid|vaccin\w*|cra|ato|mygov|centrelink|revenue|assurance maladie|carte vitale|ameli)\b"
        r"|\birs[_ #-]|\.gov\b",
    ),
    (
        "gov_utility_services",
        "G2 telecom / utility",
        r"\b(vodafone|o2|ee|three|at&t|verizon|t-?mobile|sprint|bell|rogers|telus|telstra|optus|vivo|claro|movistar"
        r"|sim( card)?|data plan|unlimited data|recharge|mobile (bill|account|number)|phone bill|network provider|carrier|electric\w*|power|energy"
        r"|water bill|gas bill|utility|utilities|ofgem)\b",
    ),
    (
        "other_scam",
        "O1 non-bank brand account (Netflix/Amazon/Apple/social media)",
        r"\b(netflix|n\.e\.t\.f\.l\.l\.x|amazon|apple( ?id)?|icloud|instagram|facebook|whatsapp|telegram|gmail|outlook"
        r"|microsoft|google|tiktok|ebay|spotify|disney)\b",
    ),
    (
        "banking_finance",
        "B1 bank / wallet / card",
        r"\b(bank\w*|wells ?fargo|chase|citi(bank)?|bofa|bank of america|hsbc|barclays|lloyds|natwest|santander|halifax"
        r"|monzo|revolut|nationwide|td|tdmobile\w*|td ?bank|t\.d\.|rbc|scotiabank|bmo|cibc|anz|nab|westpac|commonwealth"
        r"|capital ?one|usaa|navy federal|pnc|m&t|mtb|afcu|first ?horizon|wf|wf ?alert\w*|la ?caixa|credit union|paypal"
        r"|p\.ay\.p\.a\.l|venmo|zelle|cash ?app|apple ?pay|paytm|gcash|metamask|icard|wallet|visa|mastercard|amex|debit"
        r"|credit card|tarjeta|seguridad web|ach|a/c|card (has been|was|is)"
        r"|account (has been|is|was) (locked|suspended|blocked|restricted|on hold)|unusual (activity|sign)|transaction|payment)\b"
        r"|\btd[#\d]",
    ),
    (
        "other_scam",
        "O2 job offer / investment / crypto (no EN class)",
        r"\b(cv|resume|interview|salary|hiring|recruit\w*|part[- ]time|remote(ly)?|per day|daily income|data clerk|assistant"
        r"|purchasing agent|invest\w*|crypto|bitcoin|b-t\.c|btc|trade|trading|forex|profit)\b",
    ),
    (
        "other_scam",
        "O3 dating / adult",
        r"\b(mon profil|ses photos|(her|my) profile|divorc\w*|affair|dating|lonely|inviting you to be her friend|rdv|tchatter|see her|photos?)\b",
    ),
    (
        "other_scam",
        "O4 marketplace sale / fake shop",
        r"\b(venta|vendita|flash sales?|your order|complete the sale)\b",
    ),
]
COMPILED = [(cls, name, re.compile(pat, re.IGNORECASE)) for cls, name, pat in RULES]


def suggest(text: str) -> tuple[str, str]:
    for cls, name, rx in COMPILED:
        m = rx.search(text)
        if m:
            return cls, f"{name} ('{m.group(0).strip()}')"
    return "", ""
