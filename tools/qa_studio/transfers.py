"""Generate examples for simple, bounded outgoing transfers in whole rupees."""

import re

AMOUNT = r"₹\s*((?:[1-9]\d?(?:,\d{2})*,\d{3}|[1-9]\d{2}(?:,\d{3})+|\d+))(?![\d,]|\.\d)"
LIMITS = re.compile(
    r"\b(minimum|maximum)(?: transfer)?(?: amount)?(?: is| of|:)?\s*" + AMOUNT,
    re.IGNORECASE,
)


def limits(story: str) -> tuple[int, int] | None:
    """Avoid applying simple debit arithmetic to richer or ambiguous rules."""
    text = " ".join(story.lower().split())
    if not all(
        word in text
        for word in (
            "transfer",
            "existing beneficiary",
            "registered customer",
            "available balance",
            "reject",
            "reference",
            "per transaction",
        )
    ):
        return None
    if not re.search(
        r"exceed\w* (?:the |their )?available balance (?:must|should|will) be rejected",
        text,
    ):
        return None
    if re.search(
        r"fees?|charge|tax|daily|monthly|weekly|overdraft|minimum balance|cashback|interest|"
        r"pending|otp|approval|exchange|reserve|hold|refund|reversal|not |except|unless|discount",
        text,
    ):
        return None
    matches = LIMITS.findall(text)
    if len(matches) != 2 or len(re.findall(r"\d[\d,]*", text)) != 2:
        return None
    bounds = {
        key: int(value.replace(",", "")) for key, value in matches if len(value) <= 18
    }
    low, high = bounds.get("minimum", 0), bounds.get("maximum", 0)
    return (low, high) if 0 < low < high - 4 else None


def transfer_variants(story: str, kind: str, count: int) -> list[dict]:
    bounds = limits(story)
    if not bounds or kind == "edge":
        return []
    low, high = bounds
    mid = (low + high) // 2
    # Each fixture isolates one rule. Rejected sums outside the range have sufficient funds.
    fixtures = {
        "positive": [
            ("Transfer part of the available balance", high, mid),
            ("Transfer the entire available balance", low + 1, low + 1),
            ("Leave one rupee in the sender's account", mid + 2, mid + 1),
        ],
        "negative": [
            ("Reject a transfer exceeding the available balance", mid - 1, mid),
            ("Reject an amount below the minimum", high, low - 1),
            ("Reject an amount above the maximum", high + 2, high + 1),
        ],
        "boundary": [
            ("Accept the minimum transfer amount", high, low),
            ("Accept the maximum transfer amount", high + low, high),
            ("Accept one rupee below the maximum", high + low, high - 1),
        ],
    }
    rows = []
    for title, opening, amount in fixtures[kind][:count]:
        success = low <= amount <= high and amount <= opening
        closing = opening - amount if success else opening
        if success:
            unique = "unique " if "unique" in story.lower() else ""
            result = [
                f"the sender's available balance should be ₹{closing:,}",
                f"the transfer should receive a {unique}transaction reference number",
            ]
        else:
            result = [
                "the transfer should be rejected",
                f"the sender's available balance should remain ₹{opening:,}",
            ]
        rows.append(
            {
                "title": f"{title} (₹{amount:,})",
                "given": [
                    "the registered customer has an existing beneficiary",
                    f"the customer has an available balance of ₹{opening:,}",
                ],
                "when": [
                    "the customer selects the existing beneficiary",
                    f"the customer requests a transfer of ₹{amount:,}",
                ],
                "then": result,
                "assumption": "Assume inclusive limits, no fees or reserved funds, and no debit on rejection.",
            }
        )
    return rows


def debit_issue(row: dict) -> str:
    """Catch a contradictory single outgoing debit even outside the local generator."""
    if not re.search(
        r"\b(?:initiates a transfer of|transfers|requests a transfer of)\s*₹",
        row["when"],
        re.IGNORECASE,
    ):
        return ""
    text = " ".join(row[key] for key in ("given", "when", "then"))
    if re.search(
        r"fee|charge|recipient|beneficiary's|cashback|tax|refund|exchange",
        text,
        re.IGNORECASE,
    ):
        return ""
    values = [re.findall(AMOUNT, row[key]) for key in ("given", "when", "then")]
    if not all(len(items) == 1 and len(items[0]) <= 18 for items in values):
        return ""
    if (
        not re.search(
            r"balance|in (?:their|the|his|her) account", row["given"], re.IGNORECASE
        )
        or "balance" not in row["then"].lower()
    ):
        return ""
    opening, amount, closing = (int(items[0].replace(",", "")) for items in values)
    rejected = re.search(r"reject|denied|declined|fails", row["then"], re.IGNORECASE)
    if closing != (opening if rejected else opening - amount):
        return "Check the sender's closing balance. Subtract the debit only for a successful transfer."
    return ""
