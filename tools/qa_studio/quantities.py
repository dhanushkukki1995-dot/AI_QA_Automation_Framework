"""Plan example rows for explicitly listed integer cart quantities."""

import re


def quantity_plan(story: str, kinds: list[str], count: int):
    text = " ".join(story.split())
    if not re.search(r"\badd\b.*\bcart\b", text, re.IGNORECASE):
        return None
    if re.search(
        r"\b(?:except|unless|stock|multiple|member|only|per order|decimal|update|remove|increment|step size|even|odd)\b",
        text,
        re.IGNORECASE,
    ):
        return None
    bounds = [
        re.search(
            rf"{bound} (?:allowed )?quantity (?:is|of) (\d{{1,8}})\b",
            text,
            re.IGNORECASE,
        )
        for bound in ("minimum", "maximum")
    ]
    data = re.search(
        r"test (?:with )?quantities\s*:?\s*([^.;]+)\.?$", text, re.IGNORECASE
    )
    error = re.search(
        r'invalid quantities must (?:display|show) ["“]([^"”]+)["”]',
        text,
        re.IGNORECASE,
    )
    if not (
        all(bounds)
        and data
        and error
        and re.search(r"cart must remain unchanged", text, re.IGNORECASE)
        and re.search(r"valid quantities must be added", text, re.IGNORECASE)
    ):
        return None
    low, high = (int(match[1]) for match in bounds)
    items = re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+", data[1], flags=re.IGNORECASE)
    if low < 1 or high < low or not all(re.fullmatch(r"-?\d{1,8}", v) for v in items):
        return None
    values = list(dict.fromkeys(map(int, items)))
    plan = {kind: [] for kind in kinds}
    # Keep the limits together. Adjacent invalid values also exercise the boundary.
    for value in sorted(values, key=lambda n: n not in (low, high)):
        valid = low <= value <= high
        limit = value in (low, high)
        adjacent = value in (low - 1, high + 1)
        kind = "positive" if valid else "negative"
        if (limit or (adjacent and "negative" not in plan)) and "boundary" in plan:
            kind = "boundary"
        if kind not in plan or len(plan[kind]) >= count:
            continue
        label = "boundary " if limit or adjacent else ""
        result = (
            f"the cart should show a quantity of {value} for the product"
            if valid
            else f'the customer should see "{error[1]}"\nAnd the shopping cart should remain unchanged'
        )
        plan[kind].append(
            {
                "title": f"{'Accept' if valid else 'Reject'} a {label}quantity of {value}",
                "given": "the customer is viewing a product that is not yet in the shopping cart",
                "when": f"the customer tries to add the product to the cart with a quantity of {value}",
                "then": result,
            }
        )
    return plan, values


def derive_cart_plan(story, kinds, count):
    """Automatically derive cart boundaries for the same complete, explicit cart contract."""
    # A tightly scoped recognition prevents a local shortcut from ignoring any extra conditions.
    pattern = re.compile(
        r"A customer can add a product to the shopping cart\.\s*"
        r"The minimum allowed quantity is (\d{1,8}) and the maximum allowed quantity is (\d{1,8})\.\s*"
        r"Valid quantities must be added successfully\.\s*"
        r'Invalid quantities must (?:display|show) "([^"\n]{1,180})"\.\s*'
        r"The shopping cart must remain unchanged when an invalid quantity is entered\.?",
        re.IGNORECASE,
    )
    match = pattern.fullmatch(" ".join(story.split()))
    if not match:
        return None
    low, high = int(match[1]), int(match[2])
    if low < 1 or high < low:
        return None
    from .boundary import simple_plan

    synthetic = (
        f"The quantity must be between {low} and {high} inclusive. Use integers. "
        f'Valid values must be accepted. Invalid values must display "{match[3]}".'
    )
    plan = simple_plan(synthetic, kinds, count)
    for group in plan.values():
        for case in group:
            value = int(case["when"].split()[-1])
            case["given"] = (
                "the customer is viewing a product that is not yet in the shopping cart"
            )
            case["when"] = (
                f"the customer tries to add the product to the cart with a quantity of {value}"
            )
            case["then"] = (
                f"the cart should show a quantity of {value} for the product"
                if low <= value <= high
                else f'the customer should see "{match[3]}"\nAnd the shopping cart should remain unchanged'
            )
    return plan
