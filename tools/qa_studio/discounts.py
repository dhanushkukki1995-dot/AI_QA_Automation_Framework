"""Derive examples for single-rate INR coupons with an inclusive minimum and cap."""

import re
from decimal import Decimal

MONEY = r"₹\s*([1-9]\d{0,8}|[1-9]\d{0,2}(?:,\d{2})*,\d{3}|[1-9]\d{0,2}(?:,\d{3})+)(?![\d,]|\.\d)"
MINIMUM = re.compile(rf"{MONEY}\s*(?:or more|and above|or above)")
CAP = re.compile(rf"(?:maximum discount (?:of|is)|capped at)\s*{MONEY}")


def read_terms(story):
    text = " ".join(story.lower().split())
    if not all(
        term in text
        for term in ("coupon", "order", "discount", "expired", "invalid", "reject")
    ):
        return None
    if re.search(
        r"tax|shipping|round|stack|multiple|member|exclu|unless|except|only|cashback|fee|first|\bnot\b",
        text,
    ):
        return None
    rates = re.findall(r"\b(\d{1,2})\s*%", text)
    minimum, cap = MINIMUM.search(text), CAP.search(text)
    if (
        not minimum
        or not cap
        or len(rates) != 1
        or len(re.findall(r"\d[\d,]*", text)) != 3
    ):
        return None
    rate = int(rates[0])
    low, limit = (int(m[1].replace(",", "")) for m in (minimum, cap))
    if not rate or not 1 < low < 10**9 or limit >= 10**9:
        return None
    threshold, remainder = divmod(limit * 100, rate)
    if remainder or threshold - low < 10:
        return None
    return low, rate, limit, threshold


def money(value):
    return f"₹{value:,}" if value == int(value) else f"₹{value:,.2f}"


def discount_variants(story, kind, count):
    terms = read_terms(story)
    if not terms:
        return []
    low, rate, cap, threshold = terms
    interval = (threshold - low) // 4
    examples = {
        "positive": [
            (low + interval * i, "valid", f"Apply the {rate}% discount")
            for i in (1, 2, 3)
        ],
        "negative": [
            (low + interval, "expired", "Reject an expired coupon"),
            (low + interval, "invalid", "Reject an invalid coupon"),
            (low - 1, "valid", "Reject a coupon below the minimum order value"),
        ],
        "boundary": [
            (low, "valid", "Accept the minimum eligible order"),
            (low + 1, "valid", "Discount an order one rupee above the minimum"),
            (threshold, "valid", "Reach the exact discount cap"),
        ],
        "edge": [
            (threshold - 1, "valid", "Keep the calculated discount just below the cap"),
            (threshold + 1, "valid", "Limit the discount just above the cap threshold"),
            (
                threshold + 1,
                "expired",
                "Reject an expired coupon even when the order qualifies for the maximum discount",
            ),
        ],
    }
    rows = []
    for total, status, title in examples[kind][:count]:
        eligible = status == "valid" and total >= low
        savings = (
            min(Decimal(total) * rate / 100, Decimal(cap)) if eligible else Decimal(0)
        )
        outcomes = (
            [f"the checkout should show a discount of {money(savings)}"]
            if eligible
            else ["the checkout should reject the coupon", "the discount should be ₹0"]
        )
        outcomes.append(
            f"the final payable amount should be {money(Decimal(total) - savings)}"
        )
        article = "a" if status == "valid" else "an"
        rows.append(
            {
                "title": f"{title} on an order of {money(total)}",
                "given": [f"the customer's order total is {money(total)}"],
                "when": [f"the customer applies {article} {status} coupon at checkout"],
                "then": outcomes,
                "assumption": "Use whole-rupee order totals with no other adjustments. Display exact discounts to the paise.",
            }
        )
    return rows
