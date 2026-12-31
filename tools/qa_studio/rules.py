"""QAForge | Extract traceable constraints, business policies and numeric boundary candidates."""

import re
from decimal import Decimal, InvalidOperation
from functools import lru_cache

NUMBER = r"(?:[₹$£€]|INR\s*)?\s*[+-]?\d+(?:,\d{2,3})*(?:\.\d+)?(?::\d{2})?(?:\s*%)?"
UNIT = r"(?:\s+(?:business days?|days?|hours?|minutes?|seconds?|characters?|items?|units?|years?|rupees?|attempts?|digits?|months?|kg|mb|gb|marks?|points?|paise|cents?|degrees?)\b)?"
VALUE = NUMBER + UNIT
RANGE = re.compile(
    rf"(?:\bbetween\s+|\bfrom\s+)?({VALUE})\s*(?:to|through|[-\u2013]|and)\s*({VALUE})(?:\s+(inclusive|exclusive))?",
    re.IGNORECASE,
)
OPERATORS = {
    "at least": ">=",
    "minimum": ">=",
    "no less than": ">=",
    "not less than": ">=",
    "more than": ">",
    "greater than": ">",
    "at most": "<=",
    "maximum": "<=",
    "no more than": "<=",
    "not more than": "<=",
    "not exceeding": "<=",
    "up to": "<=",
    "capped at": "<=",
    "less than": "<",
    "fewer than": "<",
    "below": "<",
    "under": "<",
    "above": ">",
    "over": ">",
    "exactly": "==",
    "exceeding": ">",
    "exceeds": ">",
    "or more": ">=",
    "or above": ">=",
    "and above": ">=",
    "or less": "<=",
    "or below": "<=",
    "and below": "<=",
}
OP = "|".join(sorted(OPERATORS, key=len, reverse=True))
BOUND = re.compile(
    rf"\b({OP})\b(?:\s+(?:allowed\s+)?[a-z][a-z -]{{0,35}}?(?=\s+(?:is|of|:)))?(?:\s+(?:is|of)|\s*:)?\s*({VALUE})",
    re.IGNORECASE,
)
SUFFIX = re.compile(
    rf"({VALUE})\s+(or more|or above|and above|or less|or below|and below)\b",
    re.IGNORECASE,
)
SYMBOL = re.compile(rf"(?<![<>!=])(>=|<=|==|≥|≤|>|<)\s*({VALUE})", re.IGNORECASE)
POLICY = re.compile(
    r"\b(must|shall|cannot|reject\w*|prohibit\w*|only|require[ds]?|if|unless|unique|invalid|expired|accept\w*|allow\w*|return\w*|display\w*|show\w*|eligible|qualif\w*|may|should)\b",
    re.IGNORECASE,
)
QUOTES = re.compile(r'"[^"\n]*"|“[^”\n]*”|(?<!\w)\x27[^\x27\n]*\x27(?!\w)')
FIELD = re.compile(
    r"\b(?:minimum|maximum)(?: allowed)?\s+([a-z][a-z -]{0,35}?)\s+(?:is|of)\b",
    re.IGNORECASE,
)
KNOWN_FIELDS = re.compile(
    r"\b(?:transfer amount|order (?:total|value)|discount(?: cap)?|available balance|(?:password|name) length|batch size|tracking number|password|quantity|age|score|marks?|attempts?|duration|balance|amount|length|price|weight|temperature|percentage|rate|characters?|digits?|capacity|limit)\b",
    re.IGNORECASE,
)
UNIT_PATTERN = re.compile(
    r"\b(business days?|days?|hours?|minutes?|seconds?|characters?|items?|units?|years?|rupees?|attempts?|digits?|months?|kg|mb|gb|marks?|points?|paise|cents?|degrees?)\b",
    re.IGNORECASE,
)


def _field(clause, start):
    prefix = clause[:start]
    direct = FIELD.search(clause[start : start + 60])
    if direct:
        return direct[1].strip().lower()
    found = list(KNOWN_FIELDS.finditer(prefix))
    if found:
        return found[-1][0].lower()
    found = KNOWN_FIELDS.search(clause)
    return found[0].lower() if found else ""


def _numeric(text):
    match = re.search(r"[+-]?\d[\d,]*(?:\.\d+)?", text)
    if not match or ":" in text or len(match[0]) > 25:
        return None
    try:
        return Decimal(match[0].replace(",", ""))
    except InvalidOperation:
        return None


def _unit(text):
    currency = re.search(r"[₹$£€]|\bINR\b", text)
    if currency:
        return currency[0]
    if "%" in text:
        return "%"
    unit = UNIT_PATTERN.search(text)
    return unit[0].lower() if unit else ""


def _precision(values, unit, clause):
    explicit = re.search(r"\b(\d) decimal places?\b", clause, re.IGNORECASE)
    if explicit:
        return Decimal(1).scaleb(-int(explicit[1])), "explicit decimal places"
    if re.search(
        r"\bwhole (?:rupees?|dollars?|pounds?|euros?|numbers?|units?)\b|\bintegers?\b",
        clause,
        re.IGNORECASE,
    ):
        return Decimal(1), "explicit integer increment"
    if unit in ("₹", "$", "£", "€", "INR"):
        return Decimal(1).scaleb(
            min(-2, *(v.as_tuple().exponent for v in values))
        ), "currency minor unit or observed precision; confirm increment"
    scale = min(0, *(v.as_tuple().exponent for v in values))
    return Decimal(1).scaleb(scale), "observed precision; confirm input increment"


def _decimal(value):
    return format(value, "f")


def _matches(n, values, op):
    lo = values[0]
    if op == "range":
        return lo <= n <= values[1]
    if op == "exclusive_range":
        return lo < n < values[1]
    return {">=": n >= lo, ">": n > lo, "<=": n <= lo, "<": n < lo, "==": n == lo}[op]


def _constraint(rule, op, values):
    times = [re.fullmatch(r"(\d{1,2}):(\d{2})", v.strip()) for v in values]
    if all(times) and all(0 <= int(m[1]) < 24 and 0 <= int(m[2]) < 60 for m in times):
        minutes = [int(m[1]) * 60 + int(m[2]) for m in times]
        if len(minutes) == 2 and minutes[0] > minutes[1]:
            return {
                **rule,
                "operator": op,
                "unit": "time",
                "warning": "Overnight interval; clarify date and timezone.",
            }
        candidates = sorted(
            {
                x + offset
                for x in minutes
                for offset in (-1, 0, 1)
                if 0 <= x + offset < 1440
            }
        )

        def clock(n):
            return f"{n // 60:02d}:{n % 60:02d}"

        return dict(
            rule,
            operator=op,
            unit="time",
            values=[clock(n) for n in minutes],
            increment="1 minute",
            precision="minute precision; confirm timezone and increment",
            boundary=[
                {"value": clock(n), "matches": _matches(n, minutes, op)}
                for n in candidates
            ],
        )
    numbers = [_numeric(v) for v in values]
    units = [_unit(v) for v in values]
    unit = next((u for u in reversed(units) if u), "")
    rule.update(operator=op, unit=unit)
    if any(n is None for n in numbers) or len({u for u in units if u}) > 1:
        return rule
    if len(numbers) == 2 and numbers[0] > numbers[1]:
        rule["warning"] = "Reversed bounds; clarify the requirement."
        return rule
    step, precision = _precision(numbers, unit, rule["source"])
    # These are comparison results, not necessarily business acceptance (e.g. reject above X).
    candidates = sorted({x + offset * step for x in numbers for offset in (-1, 0, 1)})
    rule.update(
        values=[_decimal(n) for n in numbers],
        increment=_decimal(step),
        precision=precision,
        boundary=[
            {"value": _decimal(n), "matches": _matches(n, numbers, op)}
            for n in candidates
        ],
    )
    return rule


def extract_rules(text: str) -> list[dict]:
    """Return source clauses plus comparisons; quoted messages never become rules."""
    rules = []
    # Split only outside quoted messages, retaining the original source characters.
    masked_text = QUOTES.sub(lambda m: "_" * len(m[0]), text)
    separators = list(re.finditer(r"(?<=[.!?])\s+|[\n;]+", masked_text))
    starts = [0, *(m.end() for m in separators)]
    ends = [*(m.start() for m in separators), len(text)]
    for start, end in zip(starts, ends, strict=True):
        sentence = text[start:end]
        clause = sentence.strip()
        if not clause:
            continue
        masked = QUOTES.sub(lambda m: " " * len(m[0]), clause)
        masked = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", lambda m: " " * len(m[0]), masked)
        spans = []
        found = []
        for match in RANGE.finditer(masked):
            raw = match[0].lower()
            if " and " in raw and not raw.lstrip().startswith("between"):
                continue
            left, right = (match[i].strip() for i in (1, 2))
            rule = {
                "range": [left, right],
                "source": clause,
                "field": _field(masked, match.start()),
            }
            if not match[3]:
                rule["inclusivity"] = "inclusive assumed; confirm endpoints"
            found.append(
                (
                    match.start(),
                    _constraint(
                        rule,
                        "exclusive_range"
                        if (match[3] or "").lower() == "exclusive"
                        else "range",
                        [left, right],
                    ),
                )
            )
            spans.append(match.span())
        for pattern in (BOUND, SUFFIX, SYMBOL):
            for match in pattern.finditer(masked):
                if any(
                    match.start() < end and match.end() > start for start, end in spans
                ):
                    continue
                comparison, value = (
                    (match[2], match[1]) if pattern is SUFFIX else (match[1], match[2])
                )
                comparison, value = comparison.lower().strip(), value.strip()
                op = OPERATORS.get(
                    comparison, {"≥": ">=", "≤": "<="}.get(comparison, comparison)
                )
                rule = {
                    "comparison": comparison,
                    "value": value,
                    "source": clause,
                    "field": _field(masked, match.start()),
                }
                found.append((match.start(), _constraint(rule, op, [value])))
                spans.append(match.span())
        rules.extend(rule for _, rule in sorted(found, key=lambda pair: pair[0]))
        if (
            POLICY.search(masked)
            or "%" in masked
            or masked.lower().startswith("formula:")
        ):
            # Retain verbatim condition/outcome and error text for traceability.
            rule = {"policy": clause}
            condition = re.search(
                r"\b(if|unless|when)\b\s+(.+?)(?:,(?!\d)\s*|\bthen\b\s*)(.+)",
                masked,
                re.IGNORECASE,
            )
            if condition:
                rule.update(
                    condition=clause[condition.start(2) : condition.end(2)].strip(),
                    outcome=clause[condition.start(3) :].strip(),
                )
            if quotes := QUOTES.findall(clause):
                rule["messages"] = quotes
            rules.append(rule)
    return rules


@lru_cache(maxsize=128)
def hints(text):
    """Compact deterministic hints: source remains authoritative; comparisons are not outcomes."""
    selected, policies = [], []
    for rule in extract_rules(text):
        if "operator" in rule:
            label = rule.get("field") or "value"
            values = rule.get("range", [rule.get("value", "")])
            item = f"{label} {rule['operator']} {' and '.join(values)}"
            if rule.get("boundary"):
                item += "; probe " + ", ".join(c["value"] for c in rule["boundary"])
            selected.append(item)
        elif len(rule["policy"]) <= 125:
            policies.append(rule["policy"])
    compact = []
    for hint in dict.fromkeys(selected + policies):
        if len(" | ".join([*compact, hint])) <= 750:
            compact.append(hint)
    return " | ".join(compact)
