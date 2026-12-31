"""QAForge | Infer coverage tags without changing the user's requested primary category."""

import re

# Avoid treating "no error", "not rejected", and "invalid error" as rejection outcomes.
NEGATIVE = re.compile(
    r"\b(?:reject(?:ed|s|ion)?|denied|declined|blocked|forbidden|unauthorized|not found|not allowed|error (?:message|code)|fails?|"
    r"(?:is|are|be|remains?) (?:invalid|incorrect|expired|insufficient)|"
    r"invalid (?:selection size|population size|input|format))\b",
    re.IGNORECASE,
)
TITLE_NEGATIVE = re.compile(
    r"\b(?:reject(?:ed|s|ion)?|denied|declined|blocked|forbidden|not allowed|fails?|prevents? sign-in)\b",
    re.IGNORECASE,
)
POSITIVE = re.compile(
    r"\b(?:accept(?:ed|s)?|confirmed|succeed(?:s|ed)?|successful|eligible|approved|created|completed|discount|reference number)\b",
    re.IGNORECASE,
)
BOUNDARY = re.compile(
    r"\b(?:minimum|maximum|threshold|cap|lower bound|upper bound|boundary|just below|just above|one (?:unit|rupee|character|day|point) (?:below|above)|exact(?:ly)? at|limit)\b",
    re.IGNORECASE,
)
NEGATED = re.compile(
    r"\b(?:no|not|without)\s+(?:(?:an?|the|any)\s+)?(?:errors?|error messages?|reject(?:ed|ion)?)\b",
    re.IGNORECASE,
)


def outcome(row):
    then = NEGATED.sub("", row["then"])
    # A rejection outweighs a displayed total, but not a negated rejection.
    if NEGATIVE.search(then):
        return "negative"
    if POSITIVE.search(then):
        return "positive"
    return None


def tags(row):
    labels = [row["type"]]
    title = NEGATED.sub("", row["title"])
    if BOUNDARY.search(title):
        labels.append("boundary")
    result = outcome(row)
    if result == "negative" or (result is None and TITLE_NEGATIVE.search(title)):
        labels.append("negative")
    elif result == "positive" and row["type"] in ("boundary", "edge"):
        labels.append("positive")
    return tuple(dict.fromkeys(labels))
