"""Bridge explicit arithmetic requirements, generated assertions and local Gherkin drafts."""

import re

from .arithmetic import CURRENCY, calculate, display

START = re.compile(
    r"^(?:calculate|evaluate|compute|verify|what is)\s*:?\s+", re.IGNORECASE
)
PREFIX = re.compile(
    r"^(?:(?:And|But|Then) )?(?:[a-z' -]+?\s(?:is|equals|should be|must be|becomes|of)\s+)?",
    re.IGNORECASE,
)
SELECT = re.compile(
    r"(?:calculate |compute |find |how many )?(?:the number of )?(permutations?|combinations?)(?: of| from)? (\d{1,5})(?: distinct)?(?: items| objects| elements)? (?:taken |choose |select |taking |choosing |selecting )?(\d{1,5})(?: at a time)?",
    re.IGNORECASE,
)


def expression(text):
    phrase = text.strip().rstrip("?.").strip()
    match = SELECT.fullmatch(phrase)
    if match:
        op = "perm" if match[1].lower().startswith("p") else "comb"
        return f"{op}({match[2]},{match[3]})"
    phrase = START.sub("", phrase)
    return re.sub(
        r"^(\d+)\s*([pc])\s*(\d+)$",
        lambda m: ("perm" if m[2].lower() == "p" else "comb") + f"({m[1]},{m[3]})",
        phrase,
        flags=re.IGNORECASE,
    )


def check_equations(row):
    """Check explicit numeric equalities, never treat names, API parameters or comparisons as formulas."""
    for line in row["then"].splitlines():
        if "=" not in line or not re.search(r"(?<![!<>=])=(?!=)", line):
            continue
        left, *right = line.strip().rstrip(".").split("=")
        left = PREFIX.sub("", left.strip())
        if not re.match(r"(?:[₹£€$\d(+.\-]|[a-z]+\s*\()", left, re.IGNORECASE):
            continue
        if not re.search(r"\d", left) or not re.search(r"\d", right[-1]):
            continue
        try:
            if len(set(CURRENCY.findall(line))) > 1:
                raise ValueError("Mixed currencies.")
            expected = calculate(left)
            if any(calculate(part.strip()) != expected for part in right):
                raise ValueError(
                    f"Incorrect equation. The expression evaluates to {display(expected)}."
                )
        except ValueError as error:
            raise ValueError(f"Check the expected calculation. {error}") from error


def validate_request(story):
    """Report malformed standalone arithmetic instead of guessing via the LLM."""
    for line in story.strip().splitlines():
        expr = expression(line)
        if not re.search(r"\d", expr) or not re.search(
            r"[+*/^!%×÷(]|\d\s*[xX−-]\s*\d", expr
        ):
            continue
        if re.fullmatch(r"[\d\s.,()×÷−*/^!%+₹$£€-]+", expr) or re.match(
            r"^(?:perm|comb|npr|ncr|p|c|fact|factorial|round|sqrt|min|max|abs|avg|sum|mean|mod)\s*\(",
            expr,
            re.IGNORECASE,
        ):
            calculate(expr)


def direct(story):
    """Accept a standalone expression or one calculation per line."""
    formulas = []
    for line in story.strip().splitlines():
        if not line.strip():
            continue
        expr = expression(line)
        if not re.search(r"[+*/^!%×÷(]|\d\s*[pPcCxX−-]\s*\d", expr):
            return []
        try:
            result = display(calculate(expr))
        except ValueError:
            return []
        if len(expr) + len(result) > 420:
            return []
        if (expr, result) not in formulas:
            formulas.append((expr, result))
    return formulas


def math_variants(story, kind, count):
    formulas = direct(story)
    if not formulas:
        return []
    if kind == "positive":
        # Supply distinct nearby selection sizes only for a single counting exercise.
        original_count = len(formulas)
        choice = re.fullmatch(
            r"(perm|comb|npr|ncr|p|c)\(\s*(\d+)\s*,\s*(\d+)\s*\)",
            formulas[0][0],
            re.IGNORECASE,
        )
        if choice and original_count == 1 and 5 <= int(choice[2]) <= 100:
            n = int(choice[2])
            for size in range(2, n - 1):
                if len(formulas) >= count:
                    break
                if size != int(choice[3]):
                    example = f"{choice[1]}({n},{size})"
                    formulas.append((example, display(calculate(example))))
        return [
            {
                "title": f"Evaluate {expr}",
                **(
                    {
                        "assumption": "Additional selection size for the same population, without replacement."
                    }
                    if index >= original_count
                    else {}
                ),
                "given": ["the calculator is ready"],
                "when": [f"the user evaluates {expr}"],
                "then": [f"the result should be {expr} = {value}"],
            }
            for index, (expr, value) in enumerate(formulas[:count])
        ]
    match = re.fullmatch(
        r"(perm|comb|npr|ncr|p|c)\(\s*(\d+)\s*,\s*(\d+)\s*\)",
        formulas[0][0],
        re.IGNORECASE,
    )
    if not match:
        return []
    name = match[1].lower()
    n = int(match[2])
    if not 3 <= n <= 100:
        return []
    examples = {
        "negative": [(n, n + 1), (n, -1), (-1, 1)],
        "boundary": [(n, 0), (n, 1), (n, n)],
        "edge": [(0, 0), (1, 1), (n, n - 1)],
    }
    rows = []
    for size, chosen in examples.get(kind, []):
        expr = f"{name}({size},{chosen})"
        if any(
            expr.replace(" ", "") == f.replace(" ", "").lower() for f, _ in formulas
        ):
            continue
        outcome = (
            (
                "the calculator should report an invalid selection size"
                if size >= 0
                else "the calculator should report an invalid population size"
            )
            if kind == "negative"
            else f"the result should be {expr} = {display(calculate(expr))}"
        )
        rows.append(
            {
                "title": f"Check {expr}",
                "given": ["the calculator is ready"],
                "when": [f"the user evaluates {expr}"],
                "then": [outcome],
                "assumption": "Use distinct items without replacement. Reject negative counts and selections larger than the population.",
            }
        )
    return rows[:count]
