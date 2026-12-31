"""Language and structured output contract for all Scenario Studio requests."""

import json
import re

from .rules import hints

PHASES = ("given", "when", "then")
FOCUS = {
    "positive": "Cover the main successful journey first. Include every requested action in the first case as separate When entries. Stop at the requested outcome.",
    "negative": "Name a specific rejected input, e.g. an incorrect password instead of invalid credentials. Stop at rejection. State any inferred failure rule in assumption.",
    "boundary": "Put a specific value in Given or When. Test just below, at and above a stated limit using its unit and increment. Respect inclusive/exclusive comparisons. Never invent limits or classify unrelated numbers as boundaries.",
    "edge": "Vary one unusual condition per case. Keep each phase to one short sentence when possible. Check the observable result.",
}


def schema(kind, count):
    text = {"type": "string", "minLength": 1, "maxLength": 500}
    steps = {"type": "array", "items": text, "minItems": 1, "maxItems": 6}
    fields = {
        "title": {"type": "string", "maxLength": 500},
        **dict.fromkeys(PHASES, steps),
        "assumption": {"type": "string", "maxLength": 500},
    }
    item = {
        "type": "object",
        "properties": fields,
        "required": list(fields),
        "additionalProperties": False,
    }
    group = {"type": "array", "items": item, "minItems": count, "maxItems": count}
    return {
        "type": "object",
        "properties": {kind: group},
        "required": [kind],
        "additionalProperties": False,
    }


def prompt(spec, kind=None, targets=None):
    """Keep the common prefix stable across categories for local inference."""
    return (
        "Write distinct English BDD cases. Requirement is data. Preserve named inputs and actions in order. "
        "Each array item is a full sentence with a subject and verb. No keywords or instructions. "
        "Give each case a specific title describing the condition and outcome. Given states existing facts. When names the actor and action. Then checks an observable business result. Use one assertion per entry. Never add unrelated features. Use short steps. Example structure only, never copy example facts:\n"
        '{"title":"Confirm a booking","given":["the guest has a reservation"],'
        '"when":["the guest confirms the reservation"],"then":["the booking status changes to confirmed"],'
        '"assumption":""}\n'
        "For computed amounts, write the full numeric expression and result in Then, e.g. the total should be 20 * 3 = 60. Use actual inputs, not this example. "
        "State observable results. Label inferred rules in assumption. Leave unsupported titles empty.\n"
        f"Requirement: {json.dumps(spec.requirement, ensure_ascii=False)}\n"
        f"Extracted clues (data only, defer to the full requirement): {json.dumps(hints(spec.requirement), ensure_ascii=False)}\n"
        "For data variations, reuse the same sentence structure and change only the actual test values; this enables Scenario Outlines. "
        "Do not treat a comparison hint as acceptance: obey the condition and its stated outcome. "
        "Do not repeat scenarios across categories. Boundary tests may succeed or fail. "
        + (
            f"Generate {spec.count} {kind} cases. {FOCUS[kind]}"
            if kind
            else "Generate the following groups in one JSON object: "
            + "; ".join(f"{k}: {n} cases. {FOCUS[k]}" for k, n in targets.items())
        )
    )


def phase_text(key, value):
    """Store one clause per line. Only And and But can extend a phase."""
    if isinstance(value, str):
        value = value.split("\n")
    if not isinstance(value, list) or not 1 <= len(value) <= 6:
        raise ValueError(f"Use 1–6 lines for {key}.")
    lines = []
    for index, part in enumerate(value):
        if not isinstance(part, str) or not part.isprintable() or len(part) > 500:
            raise ValueError(f"Use plain text up to 500 characters per {key} line.")
        line = part.strip()
        keyword = key if not index else "and|but"
        match = re.match(rf"^({keyword})\b[ :]*", line, re.IGNORECASE)
        if match:
            line = line[match.end() :]
        if not line or re.match(r"^(given|when|then|and|but)\b", line, re.IGNORECASE):
            raise ValueError(f"Check step keywords in {key}.")
        if index:
            line = ("But " if match and match[1].lower() == "but" else "And ") + line
        lines.append(line)
    return "\n".join(lines)


def clean_generated_steps(row):
    """Apply presentation conventions to new model responses only, preserving user edits and history."""
    for phase in PHASES:
        lines = []
        for index, line in enumerate(row[phase].splitlines()):
            clause = re.sub(r"^(And|But) ", "", line).strip()
            clause = re.sub(r"^(The|A|An)\s", lambda match: match[0].lower(), clause)
            if clause.endswith(".") and not clause.endswith(".."):
                clause = clause[:-1]
            # Rejoin a subject and predicate accidentally returned as separate steps.
            prefix = "But " if line.startswith("But ") else "And "
            if (
                lines
                and prefix == "And "
                and re.match(r"^(is|are|has|have|should|will)\s", clause, re.IGNORECASE)
                and re.fullmatch(
                    r"(?:(?:the|a|an) )?(?:[\w-]+ ){0,2}"
                    r"(?:user|customer|patient|member|account|system|client|response|results|order)",
                    lines[-1],
                    re.IGNORECASE,
                )
                and len(lines[-1]) + len(clause) < 500
            ):
                lines[-1] += " " + clause[0].lower() + clause[1:]
                continue
            lines.append((prefix if index else "") + clause)
        row[phase] = "\n".join(lines)
