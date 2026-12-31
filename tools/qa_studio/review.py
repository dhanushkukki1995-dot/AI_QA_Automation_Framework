"""Review model drafts before display. These checks do not establish business correctness."""

import re

from .flow import PHASES
from .semantics import duplicate
from .transfers import debit_issue

MISSING_INPUT = "Give a concrete boundary input in Given or When."
VAGUE = re.compile(
    r"\b(?:work(?:s)? (?:properly|correctly|as expected)|behave as expected|"
    r"(?:be|is|was) (?:successful|correct|valid)|(?:complete|process|execute) successfully|"
    r"(?:show|display|return) (?:the |an? )?(?:appropriate|expected|correct|relevant) (?:message|error|results?))"
    r"[.! ]*$",
    re.IGNORECASE,
)
LIMIT = re.compile(
    r"\b(?:limit(?:ed)?(?: to| of| is)?|maximum(?: of)?|minimum(?: of)?|at most|at least|up to|"
    r"no more than|more than|less than|exceed(?:s|ing)?)\s*(\d+(?:\.\d+)?)\b",
    re.IGNORECASE,
)


# Accept both modal expectations and declarative outcomes. Never require "should".
PREDICATE = re.compile(
    r"\s(?:is|are|was|were|has|have|can|cannot|should|must|will|does|do|remains?|"
    r"appears?|sees?|shows?|displays?|returns?|contains?|includes?|matches?|changes?|"
    r"receives?|stays?|opens?|closes?|loads?|fails?|succeeds?|expires?|updates?|"
    r"exists?|becomes?|starts?|ends?|arrives?|disappears?|persists?|increases?|decreases?)\b",
    re.IGNORECASE,
)


def normalized_step(text: str) -> tuple:
    """Compare unquoted wording loosely but preserve literal case and spacing."""
    pieces = re.split(r'("[^"]*"|“[^”]*”)', text)
    words = []
    for index, piece in enumerate(pieces):
        if index % 2:
            words.append(piece)
            continue
        piece = re.sub(r"\b(?:the|a|an)\b", "", piece.casefold())
        piece = re.sub(r"\bshould be\b", "is", piece)
        words.extend(re.findall(r"\d+\.\d+|\w+|[<>=+%/-]", piece))
    return tuple(words)


def signature(row):
    """Ignore punctuation and spacing while retaining comparison operators and test values."""
    return tuple(normalized_step(row[key]) for key in PHASES)


def review_issue(row, requirement, accepted):
    if issue := debit_issue(row):
        return issue
    for phase in PHASES:
        seen = set()
        for line in row[phase].splitlines():
            clause = re.sub(r"^(And|But) ", "", line)
            masked = re.sub(r'"[^"]*"|“[^”]*”', "value", clause)
            if re.search(
                r"^(?:feature|scenario|background|examples|rule)\s*:|^(?:#|@|\||\*)|"
                r"\b(?:todo|tbd|fixme|lorem ipsum)\b|<[^>]+>|\[insert .+?\]",
                masked,
                re.IGNORECASE,
            ):
                return "Replace placeholders and embedded Gherkin headings with concrete steps."
            if phase == "given" and re.search(
                r"\b(?:should|must|will)\b", masked, re.IGNORECASE
            ):
                return "Given needs an existing state, not an expectation."
            if phase == "then" and re.fullmatch(
                r"(?:the )?(?:result|response|output|status|message) (?:is|should be) (?:as expected|correct|valid|displayed)",
                masked,
                re.IGNORECASE,
            ):
                return "State the exact visible result."
            if clause.casefold() in seen:
                return "Remove repeated steps from this scenario."
            seen.add(clause.casefold())
            if re.search(r"[.!?]\s+[A-Z]|\s(?:Given|When|Then|And)\s", clause):
                return "Separate each action or assertion into its own step."
            if re.search(
                r"\b(?:and|or|the|a|an|with|to|should|is|are|be|for|from|in the|must|will|has|have)$",
                clause,
                re.IGNORECASE,
            ):
                return "Finish each clause with a concrete action or result."
            if phase == "when" and re.search(r"\bshould\b", clause, re.IGNORECASE):
                return (
                    "Move the expected result to Then and describe the trigger in When."
                )
            if (len(clause.split()) < 3 and not PREDICATE.search(clause)) or re.match(
                r"^(?:\d+[.)]|enter|select|click|press|open|type|replace|submit|navigate|check|verify|"
                r"ensure|sign in|log in|search for|add|remove|wait|retry|record|confirm|leave|read)\s",
                clause,
                re.IGNORECASE,
            ):
                return f"Use a complete {phase} clause with an actor and verb."
            if (
                phase == "then"
                and not PREDICATE.search(clause)
                and not re.search(
                    r"^(?:(?:the|a|an) )?[a-z-]+ [a-z]{3,}s (?:the|a|an|its|to|by|from|[0-9]+)\b",
                    clause,
                    re.IGNORECASE,
                )
            ):
                return "Describe what the user should see or what state should change."
    if re.fullmatch(
        r"(?:the )?[\w -]+ (?:fails|succeeds|is rejected|is unsuccessful)",
        row["then"],
        re.IGNORECASE,
    ):
        return "Explain how the user can observe the outcome, such as an error or an unchanged balance."
    if any(
        signature(row) == signature(other) or duplicate(row, other)
        for other in accepted
    ):
        return "Use different preconditions, actions or results. Changing a title is insufficient."
    if any(VAGUE.search(line) for line in row["then"].splitlines()):
        return "Specify a visible field, stored value or exact state change in Then."
    if row["type"] == "boundary":
        limit_values = set(
            LIMIT.findall(" ".join(row.get(key, "") for key in (*PHASES, "assumption")))
        )
        if limit_values:
            known = set(re.findall(r"\d+(?:\.\d+)?", requirement))
            proposed = set(re.findall(r"\d+(?:\.\d+)?", row.get("assumption", "")))
            if limit_values - known - proposed:
                return "Identify the proposed numerical limit in the assumption."
            if limit_values - known and LIMIT.search(requirement):
                return "Use the stated numerical limit. Vary the test input instead."
        if not re.search(
            r"\d|\b(?:empty|first|last|earliest|latest|midnight|zero|one)\b",
            row["given"] + " " + row["when"],
            re.IGNORECASE,
        ):
            return MISSING_INPUT
    return ""
