"""QAForge | Calculate explicit business formulas against supplied input rows, without eval()."""

import re

from .arithmetic import calculate, display

HEADER = re.compile(r"Formula:\s*([a-z][a-z _-]{0,40})\s*=\s*(.{1,300})", re.IGNORECASE)
EXAMPLE = re.compile(r"Example:\s*(.+)", re.IGNORECASE)
ASSIGNMENT = re.compile(
    r"([a-z][a-z _]{0,35})\s*=\s*([+-]?\d{1,16}(?:\.\d{1,12})?)", re.IGNORECASE
)


def substitute_inputs(formula: str, inputs: dict[str, str]) -> str:
    # Match named inputs (including multiword labels) as complete tokens, longest first.
    pattern = re.compile(
        r"(?<![\w])(?:"
        + "|".join(re.escape(k) for k in sorted(inputs, key=len, reverse=True))
        + r")(?![\w])",
        re.IGNORECASE,
    )
    substituted = set()

    def replace(match):
        key = match[0].casefold()
        substituted.add(key)
        return "(" + inputs[key] + ")"

    expression = pattern.sub(replace, formula)
    if substituted != set(inputs):
        raise ValueError(
            "Each example must supply only the inputs used by the formula."
        )
    return expression


def formula_plan(story, kinds, count):
    """An explicit formula and complete examples are exhaustive; never guess missing data."""
    lines = [line.strip() for line in story.splitlines() if line.strip()]
    if not lines or not lines[0].lower().startswith("formula:"):
        return None
    header = HEADER.fullmatch(lines[0])
    if not header or len(lines) < 2 or len(lines) > 13:
        raise ValueError(
            "Provide Formula: result = expression followed by 1 to 12 Example: input = value rows."
        )
    label, formula = header[1].strip().replace("_", " "), header[2]
    allowed = {kind: [] for kind in kinds}
    seen = set()
    for line in lines[1:]:
        example = EXAMPLE.fullmatch(line)
        if not example:
            raise ValueError(
                "Each business formula input row must begin with Example:."
            )
        inputs = {}
        for entry in example[1].split(";"):
            pair = ASSIGNMENT.fullmatch(entry.strip())
            if not pair:
                raise ValueError(
                    "Use numeric input assignments separated by semicolons in each Example."
                )
            key = pair[1].strip().casefold()
            if key in inputs:
                raise ValueError(f"Duplicate input: {key}.")
            inputs[key] = pair[2]
        if not inputs:
            raise ValueError("Each formula example needs at least one input.")
        expression = substitute_inputs(formula, inputs)
        # Unknown variables, unsafe syntax, mixed units, and division errors produce explicit validation errors.
        result = display(calculate(expression))
        identity = tuple(
            sorted((name, calculate(value)) for name, value in inputs.items())
        )
        if identity in seen:
            continue
        seen.add(identity)
        if "positive" not in allowed or len(allowed["positive"]) >= count:
            continue
        data = ", ".join(
            f"{name.replace('_', ' ')} = {value}"
            for name, value in sorted(inputs.items())
        )
        if len(data) + len(label) > 420 or len(expression) + len(result) > 420:
            raise ValueError(
                "Formula or example is too long for a business-readable scenario."
            )
        allowed["positive"].append(
            {
                "title": f"Calculate {label} with {data}",
                "given": f"the {label} calculation is available",
                "when": f"the user calculates the {label} with {data}",
                "then": [
                    f"the {label} should be {result}",
                    f"the calculation is {expression} = {result}",
                ],
                "evidence": lines[0],
            }
        )
    return allowed


def check_business_result(row):
    """Catch edits to the displayed result when the source formula and inputs stay explicit."""
    evidence = row.get("evidence", "")
    header = HEADER.fullmatch(evidence)
    if not header:
        return
    label = header[1].strip().replace("_", " ")
    prefix = f"the user calculates the {label} with "
    if not row["when"].startswith(prefix):
        return
    data = row["when"][len(prefix) :]
    result = re.fullmatch(
        rf"the {re.escape(label)} should be (.+)",
        row["then"].splitlines()[0],
        re.IGNORECASE,
    )
    if not result:
        return
    plan = formula_plan(
        evidence + "\nExample: " + data.replace(", ", "; "), ["positive"], 1
    )
    expected = plan["positive"][0]["then"][0].removeprefix(f"the {label} should be ")
    if calculate(result[1]) != calculate(expected):
        raise ValueError(
            f"Incorrect business result. The source formula evaluates to {expected}."
        )
