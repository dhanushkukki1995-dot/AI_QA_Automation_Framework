"""Conservative wording corrections for generated drafts, never approved edits."""

import re

from .flow import PHASES, phase_text

ACTION = re.compile(
    r"(?P<actor>(?:the|a|an) (?:[\w-]+ ){0,2}?[\w-]+) "
    r"(?P<verb>enters|types|selects|submits|clicks|presses|opens|requests|searches for|signs in|logs in|uploads|sends)"
    r"(?P<object> .+)?$",
    re.IGNORECASE,
)
NEXT_CLAUSE = re.compile(
    r"(?:,? and |\. )(?=(?:the|a|an) (?:[\w-]+ ){1,5}"
    r"(?:is|are|has|have|should|must|remains?|appears?|displays?|receives?|sees?|"
    r"enters|submits|selects|opens|clicks|searches|presses|sends|uploads|returns?|fails?)\b)",
    re.IGNORECASE,
)
SHARED_ACTION = re.compile(
    r" and (?=submits|selects|clicks|enters|presses|searches for|uploads|sends|opens)\b",
    re.IGNORECASE,
)
QUOTED = re.compile(r""""[^"]*"|“[^”]*”|(?<!\w)'[^']*'(?!\w)""")
PAST = {
    "enters": "entered",
    "types": "typed",
    "selects": "selected",
    "opens": "opened",
    "requests": "requested",
    "signs in": "signed in",
    "logs in": "logged in",
}


def split_step(text: str, phase: str) -> list[str]:
    """Split independent clauses while preserving quoted data and compound nouns."""
    mask = QUOTED.sub(lambda m: "_" * len(m[0]), text)
    actor = ACTION.fullmatch(mask) if phase == "when" else None
    cuts = [(m.start(), m.end(), "") for m in NEXT_CLAUSE.finditer(mask)]
    if actor and not cuts:
        cuts = [
            (m.start(), m.end(), actor["actor"] + " ")
            for m in SHARED_ACTION.finditer(mask)
        ]
    # "The buyer and the seller are notified" has a compound subject.
    if cuts and not re.search(
        r"\s(?:is|are|has|have|should|must|[a-z]+s)\b",
        mask[: cuts[0][0]],
        re.IGNORECASE,
    ):
        return [text]
    start, prefix = 0, ""
    parts = []
    for left, right, subject in sorted(cuts):
        parts.append(prefix + text[start:left])
        start, prefix = right, subject
    parts.append(prefix + text[start:])
    return parts


def refine(row: dict, story: str) -> None:
    """Convert setup actions into states and move subsequent actions to When."""
    phases = {}
    for phase in PHASES:
        parts = []
        for line in row[phase].splitlines():
            clauses = split_step(re.sub(r"^(And|But) ", "", line), phase)
            if line.startswith("But "):
                clauses[0] = "But " + clauses[0]
            parts.extend(clauses)
        phases[phase] = parts

    setup = phases["given"]
    for step in (*setup, *phases["when"]):
        if re.search(
            r"\b(?:invalid|incorrect) (?:search query|input|data|value|(?:login )?credentials)$",
            QUOTED.sub("", step).strip(),
            re.IGNORECASE,
        ) and not QUOTED.search(step):
            raise ValueError(
                "Specify which field is wrong and provide a concrete test condition."
            )

    while len(setup) > 1 and ACTION.fullmatch(setup[-1]):
        phases["when"].insert(0, setup.pop())
    action = ACTION.fullmatch(setup[0])
    if action:
        actor, verb, obj = (
            action["actor"],
            action["verb"].lower(),
            action["object"] or "",
        )
        if verb == "opens" and obj.endswith((" page", " screen", " form")):
            setup[0] = f"{actor} is on{obj}"
        elif verb in PAST:
            setup[0] = f"{actor} has {PAST[verb]}{obj}"
        else:
            raise ValueError(
                "Describe the starting state in Given and put the action in When."
            )
    for phase, parts in phases.items():
        row[phase] = phase_text(phase, parts)
    # Keep hypothetical outcomes visible without silently inventing product rules.
    if not row.get("assumption") and row["type"] != "positive":
        result = row["then"].replace("\nAnd ", " and ")
        if result.casefold() not in story.casefold():
            row["assumption"] = (
                "Confirm this proposed outcome against the acceptance criteria."
            )


def clarify_outcome(row: dict, story: str) -> None:
    """Clarify narrow login failures and distinguish empty results from invalid input."""
    result = row["then"]
    setup = re.fullmatch(
        r"(the (?:user|customer|member|patient|employee)) (?:has entered|enters) (?:an? |the )?(?:incorrect|wrong) password",
        row["given"],
        re.IGNORECASE,
    )
    if (
        setup
        and row["type"] == "negative"
        and re.fullmatch(
            r"the (?:login|log-in|sign-in)(?: attempt)? fails", result, re.IGNORECASE
        )
        and re.fullmatch(
            r"the \w+ (?:attempts to (?:log ?in|sign in)|submits the (?:login|sign-in) form)",
            row["when"],
            re.IGNORECASE,
        )
        and not re.search(
            r"lockout|locked|redirect|attempts|reset|challenge|verification",
            story,
            re.IGNORECASE,
        )
    ):
        actor = setup[1]
        row.update(
            title="An incorrect password prevents sign-in",
            given=f"{actor} is on the sign-in page",
            when=f"{actor} enters the identifier for a registered account\nAnd {actor} enters an incorrect password\nAnd {actor} submits the sign-in form",
            then=f"{actor} should see a sign-in error\nAnd {actor} should remain signed out",
        )
        note = (
            "Confirm the account identifier, sign-in form and expected error behaviour."
        )
        row["assumption"] = (row.get("assumption", "") + " " + note).strip()
    if (
        re.search(
            r"\b(?:invalid|malformed) (?:search|query)", row["title"], re.IGNORECASE
        )
        and re.search(
            r"no (?:search )?results|no match|results are empty", result, re.IGNORECASE
        )
        and not re.search(
            r"invalid|malformed|unsupported|illegal", story, re.IGNORECASE
        )
    ):
        raise ValueError(
            "A valid search with no matches is not invalid. Test a distinct rejected input and its visible validation."
        )
