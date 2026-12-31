"""QAForge | Deterministic fixtures for unambiguous, explicitly specified numeric validation."""

import re
from decimal import Decimal

from .rules import extract_rules

# One self-contained validation rule, with explicit success and failure behavior.
# Richer or uncertain requirements go to Ollama rather than discarding other rules.
SIMPLE = re.compile(
    r"(?:The )?(?P<field>[a-z][a-z ]{0,35}?) must be (?P<constraint>between .+? (?:inclusive|exclusive)|"
    r"(?:at least|at most|more than|less than|exactly) .+?)\.\s*"
    r"(?:Use|Accept) (?P<precision>whole numbers|integers|\d decimal places?)\.\s*"
    r"Valid values (?:must be|are) accepted\.\s*"
    r'Invalid values must (?:display|show) "(?P<error>[^"\n]{1,180})"\.?',
    re.IGNORECASE,
)


def simple_plan(story, kinds, count):
    """Generate only explicit single-field rules; preserve exact errors and grid precision."""
    match = SIMPLE.fullmatch(" ".join(story.split()))
    if not match:
        return None
    # Require a strictly numeric constraint (no compound/conditional clauses or unknown units).
    phrase = match["constraint"]
    number = r"[+-]?\d{1,9}(?:\.\d{1,8})?"
    if not re.fullmatch(
        rf"(?:between {number} and {number} (?:inclusive|exclusive)|(?:at least|at most|more than|less than|exactly) {number})",
        phrase,
        re.IGNORECASE,
    ):
        return None
    rule = next(
        (r for r in extract_rules(phrase) if "operator" in r and "values" in r), None
    )
    if rule is None:
        return None
    precision = re.search(r"\d", match["precision"])
    step = Decimal(1).scaleb(-int(precision[0])) if precision else Decimal(1)
    values = [Decimal(v) for v in rule["values"]]
    if any(n % step for n in values):
        return None
    lo, hi = values[0], values[-1]
    operator = rule["operator"]

    def accepted(n):
        if operator == "range":
            return lo <= n <= hi
        if operator == "exclusive_range":
            return lo < n < hi
        return {">=": n >= lo, ">": n > lo, "<=": n <= lo, "<": n < lo, "==": n == lo}[
            operator
        ]

    candidates = sorted({n + i * step for n in values for i in range(-1, 2)})
    # Reserve exact and adjacent points for boundary first. Additional distinct positive/negative
    # inputs are two/three increments away. Never create duplicates merely to fill the target.
    boundary = list(dict.fromkeys([lo, hi, *candidates]))
    if len(values) == 1:
        boundary = [lo - step, lo, lo + step]
    pool = sorted({n + i * step for n in values for i in range(-4, 5)} - set(boundary))
    if len(values) == 2:
        middle = ((lo + hi) / 2 // step) * step
        if middle not in boundary:
            pool.insert(0, middle)
    kinds = list(kinds)
    plan = {kind: [] for kind in kinds}
    used = set()
    field = match["field"].lower()
    for kind in ("boundary", "positive", "negative", "edge"):
        if kind not in plan:
            continue
        order = boundary if kind == "boundary" else boundary + pool
        if kind == "edge":
            continue  # No unusual business conditions have been stated.
        for n in order:
            if (
                n in used
                or (kind == "positive" and not accepted(n))
                or (kind == "negative" and accepted(n))
            ):
                continue
            value = format(n, "f")
            valid = accepted(n)
            title = f"{'Accept' if valid else 'Reject'} {'boundary ' if n in boundary else ''}{field} of {value}"
            result = (
                f"the {field} value of {value} is accepted"
                if valid
                else f'the user sees "{match["error"]}"'
            )
            plan[kind].append(
                {
                    "title": title,
                    "given": f"the user is entering the {field} value",
                    "when": f"the user submits the {field} value of {value}",
                    "then": result,
                }
            )
            used.add(n)
            if len(plan[kind]) == count:
                break
    return plan


def boundary_issue(row, requirement, extracted=None):
    """Check scoped numeric boundary inputs only where field and values are unambiguous."""
    if row["type"] != "boundary":
        return ""
    rules = [
        r
        for r in (extracted if extracted is not None else extract_rules(requirement))
        if r.get("field") and r.get("boundary") and r.get("unit") != "time"
    ]
    for field in dict.fromkeys(r["field"] for r in rules):
        # Match an expressly named input, not unrelated account balances, IDs, or expected outputs.
        pattern = rf"\b{re.escape(field)}\s*(?:of|is|=|to|:)?\s*([₹$£€]?)\s*([+-]?\d[\d,]*(?:\.\d+)?)\b"
        inputs = re.findall(pattern, row["when"], re.IGNORECASE)
        if len(inputs) != 1:
            continue
        symbol, value = inputs[0]
        relevant = [
            r
            for r in rules
            if r["field"] == field and (not symbol or r["unit"] == symbol)
        ]
        if not relevant:
            continue
        tested = Decimal(value.replace(",", ""))
        possible = {Decimal(p["value"]) for r in relevant for p in r["boundary"]}
        if tested not in possible:
            # Whole currency unit is a reasonable business assumption only when labeled.
            if (
                symbol
                and re.search(
                    r"whole[- ](?:rupee|dollar|pound|euro)",
                    row.get("assumption", ""),
                    re.IGNORECASE,
                )
                and any(
                    abs(tested - Decimal(v)) <= 1 for r in relevant for v in r["values"]
                )
            ):
                continue
            return f"Use a concrete value at or immediately adjacent to the stated {field} boundary."
    return ""
