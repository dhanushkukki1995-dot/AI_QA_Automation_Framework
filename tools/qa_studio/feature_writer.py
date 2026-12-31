"""Render compact Gherkin only when expanded cases match the reviewed input."""

import re
from collections import Counter
from itertools import groupby

from gherkin.errors import ParserError
from gherkin.parser import Parser
from gherkin.pickles.compiler import Compiler

from .classification import tags

PHASES = ("given", "when", "then")
TOPICS = (
    (r"\b(?:API|HTTP|endpoint)\b", "API request and response validation"),
    (r"\b(?:refund|refunds)\b", "Refund processing"),
    (
        r"\b(?:coupon|promo code|voucher)s?\b",
        "Coupon eligibility and discounts at checkout",
    ),
    (
        r"\b(?:beneficiar\w*|transfer(?:s|red)?)\b",
        "Transfers to an existing beneficiary",
    ),
    (
        r"\b(?:appointment|patient|booking|visit)s?\b",
        "Appointment booking and availability",
    ),
    (
        r"\b(?:permutations?|combinations?|perm|comb|npr|ncr)\b",
        "Permutations and combinations",
    ),
    (r"\b(?:search|searches|query|queries)\b", "Search queries and matching results"),
    (r"\b(?:orders?|checkout)\b", "Order checkout"),
    (r"\b(?:passwords?|passphrases?)\b", "Password validation"),
    (r"\b(?:sign[ -]?in|log[ -]?in|credentials)\b", "Customer sign-in"),
    (r"\b(?:shipment|parcel|tracking)\b", "Shipment tracking"),
    (
        r"\bleave (?:balance|request|application)",
        "Leave requests and available balances",
    ),
    (r"(?=.*\bcart\b)(?=.*\bquantity\b)", "Shopping cart quantity validation"),
    (r"\b(?:shopping cart|cart|basket)\b", "Shopping cart management"),
    (
        r"\b(?:calculate|calculator|evaluate)\b",
        "Calculator results and input validation",
    ),
)
# Use numeric and quoted literals only. Never parameterize arbitrary prose.
VALUE = re.compile(
    r'("[^"\n]*"|“[^”\n]*”|(?<![\w.])[+-]?\d+(?:,\d{2,3})*(?:\.\d+)?(?!\w))'
)


def feature_name(rows):
    evidence = rows[0].get("evidence", "")
    formula = re.match(r"Formula:\s*([^=]+)=", evidence, re.IGNORECASE)
    if formula and all(row.get("evidence") == evidence for row in rows):
        return formula[1].strip().replace("_", " ").capitalize() + " calculation"
    texts = [" ".join(row[k] for k in ("title", *PHASES)) for row in rows]
    for pattern, name in TOPICS:
        if all(re.search(pattern, text, re.IGNORECASE) for text in texts):
            if "beneficiary" in name and not all(
                "beneficiar" in t.lower() for t in texts
            ):
                return "Transfer processing"
            if "appointment" in name.lower() and not any(
                re.search(r"patient|appointment|doctor", t, re.IGNORECASE)
                for t in texts
            ):
                return "Booking and availability"
            if name.startswith("Search") and all(
                re.search(r"signed in|signs in", t, re.IGNORECASE) for t in texts
            ):
                return "Search results for signed-in customers"
            return name
    if any("search" in t.lower() for t in texts) and any(
        re.search(r"sign[ -]?in|log[ -]?in", t, re.IGNORECASE) for t in texts
    ):
        return "Sign-in and search"
    first = rows[0]["title"]
    if len(rows) == 1:
        return first
    terms = Counter()
    for text in texts:
        terms.update(dict.fromkeys(re.findall(r"[a-zA-Z]{4,}", text.lower()), 1))
    skip = {
        "check",
        "verify",
        "apply",
        "test",
        "validate",
        "using",
        "scenario",
        "ready",
        "expected",
        "that",
        "this",
        "with",
        "from",
        "should",
        "when",
        "then",
        "have",
        "user",
        "customer",
        "given",
        "valid",
        "invalid",
        "result",
        "results",
        "their",
        "they",
        "shows",
        "displayed",
        "after",
        "before",
        "enters",
        "requests",
        "system",
        "receives",
    }
    common = [
        term
        for term, freq in terms.most_common()
        if freq == len(rows) and term not in skip
    ]
    return (
        (common[0].capitalize() + " validation")
        if common
        else " / ".join(row["title"] for row in rows[:2])[:130]
    )


def presentation(rows):
    return {"name": feature_name(rows) if rows else "", "tags": [tags(r) for r in rows]}


def fields(row):
    return [row["title"], *(row[k] for k in PHASES)]


def shape(row):
    return (
        tags(row),
        row.get("assumption"),
        row.get("evidence"),
        tuple(VALUE.sub("{}", v) for v in fields(row)[1:]),
    )


def steps(values):
    result = []
    for phase, text in zip(PHASES, values[1:], strict=True):
        first, *rest = text.splitlines()
        result.extend([phase.title() + " " + first, *rest])
    return result


def column_name(phase, prefix, index):
    assignment = re.search(
        r"(?:\bwith\s+|,\s*)([a-z][a-z _]{0,35})\s*=\s*$", prefix, re.IGNORECASE
    )
    if assignment:
        return assignment[1].strip().lower().replace(" ", "_")
    options = (
        ("quantity", "quantity"),
        ("temperature", "temperature"),
        ("score", "score"),
        ("age", "age"),
        ("password", "password"),
        ("length", "length"),
        ("duration", "duration"),
        ("booking", "booking"),
        ("slot", "slot"),
        ("order total", "order_total"),
        ("payable", "payable"),
        ("discount", "discount"),
        ("balance", "opening_balance" if phase == "given" else "closing_balance"),
        ("transfer", "amount"),
        ("search", "query"),
        ("status", "status"),
    )
    nearby = [
        (prefix.lower().rfind(hint), label)
        for hint, label in options
        if hint in prefix.lower()
    ]
    return max(nearby)[1] if nearby else f"{phase}_{index}"


def outline(group):
    if len(group) < 2 or any(
        re.search(r"[<>|\\]", value) for row in group for value in fields(row)
    ):
        return None
    templates = fields(group[0])
    columns = {}
    # Process step data before titles so that titles can reuse descriptive columns.
    for pos in (1, 2, 3, 0):
        chunks = [VALUE.split(fields(row)[pos]) for row in group]
        if any(parts[::2] != chunks[0][::2] for parts in chunks):
            if pos != 0:
                return None
            # Titles may describe the same data-driven journey in different words.
            names = tuple(fields(row)[0] for row in group)
            name = "scenario_title"
            if name in columns.values():
                name += "_name"
            columns[names] = name
            templates[pos] = "<" + name + ">"
            continue
        merged = chunks[0].copy()
        for i in range(1, len(merged), 2):
            values = tuple(parts[i] for parts in chunks)
            if len(set(values)) == 1:
                continue
            if values not in columns:
                name = column_name(
                    ("title", *PHASES)[pos], merged[i - 1], len(columns) + 1
                )
                if name in columns.values():
                    name += f"_{len(columns) + 1}"
                columns[values] = name
            merged[i] = "<" + columns[values] + ">"
        templates[pos] = "".join(merged)
    if not columns or len(columns) > 8 or not any("<" in v for v in templates[1:]):
        return None
    return templates, [list(columns.values()), *zip(*columns, strict=True)]


def render(rows, compact):
    lines = ["Feature: " + feature_name(rows)]
    notes = Counter(r["assumption"] for r in rows if r.get("assumption"))
    shared = {
        note: f"A{i}"
        for i, note in enumerate((k for k, v in notes.items() if v > 1), 1)
    }
    for note, label in shared.items():
        scope = "all scenarios" if notes[note] == len(rows) else "marked scenarios"
        lines.append(f"  Assumption {label} ({scope}): {note}")
    for _, batch in groupby(rows, shape):
        group = list(batch)
        combined = outline(group) if compact else None
        for row in group[:1] if combined else group:
            lines.append("")
            if row.get("evidence"):
                lines.append("  # Evidence: " + row["evidence"])
            note = row.get("assumption")
            if note and (notes[note] != len(rows) or len(rows) == 1):
                lines.append("  # Assumption: " + shared.get(note, note))
            lines.append("  " + " ".join("@" + tag for tag in tags(row)))
            values, table = combined or (fields(row), [])
            lines.append(
                ("  Scenario Outline: " if table else "  Scenario: ") + values[0]
            )
            lines.extend("    " + line for line in steps(values))
            if table:
                lines.extend(["", "    Examples:"])
                widths = [max(map(len, col)) for col in zip(*table, strict=True)]
                for record in table:
                    cells = [v.ljust(w) for v, w in zip(record, widths, strict=True)]
                    lines.append("      | " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def feature_bytes(rows):
    """Fall back to separate scenarios if a table changes any name, step or tag."""
    for compact in (True, False):
        text = render(rows, compact)
        try:
            doc = Parser().parse(text)
            doc["uri"] = "reviewed.feature"
            cases = Compiler().compile(doc)
        except ParserError:
            continue
        if len(cases) == len(rows) and all(
            case["name"] == row["title"]
            and [s["text"] for s in case["steps"]]
            == [line.split(" ", 1)[1] for line in steps(fields(row))]
            and [t["name"] for t in case["tags"]] == ["@" + tag for tag in tags(row)]
            for case, row in zip(cases, rows, strict=True)
        ):
            return text.encode()
    raise ValueError(
        "Gherkin could not preserve the reviewed cases. Check step keywords and formatting."
    )
