"""QAForge | Conservative local semantic comparison preserving inputs, polarity and sequence."""

import re

PHASES = ("given", "when", "then")
# Only narrow equivalents; never collapse different account states, actions or results.
ALIASES = (
    (r"\b(?:signs? in|logs? in|authenticates?)\b", "signin"),
    (r"\b(?:signed in|logged in|authenticated)\b", "signedin"),
    (r"\b(?:signs? out|logs? out)\b", "signout"),
    (r"\b(?:signed out|logged out)\b", "signedout"),
    (r"\b(?:submits?|sends?)\b", "submit"),
    (r"\b(?:enters?|types?|inputs?)\b", "enter"),
    (r"\b(?:chooses?|selects?)\b", "select"),
    (r"\b(?:displays?|shows?|presents?)\b", "show"),
    (r"\b(?:sees?|views?)\b", "see"),
    (r"\b(?:rejected|declined|denied)\b", "rejected"),
    (r"\b(?:incorrect|wrong)\b", "incorrect"),
    (r"\b(?:unchanged|unmodified)\b", "unchanged"),
    (r"\b(?:should be|must be|will be)\b", "is"),
    (r"\b(?:should|must|will)\b", ""),
    (r"\b(?:remains?|stays?)\b", "remain"),
)
LITERAL = re.compile(
    r'"[^"\n]*"|“[^”\n]*”|\x27[^\x27\n]*\x27|(?<![\w.])[+-]?\d+(?:,\d{2,3})*(?:\.\d+)?(?!\w)|\b\w*\d\w*\b|[₹$£€%<>!=+*/-]'
)


def semantic_step(text):
    # Preserve case and whitespace inside literals, exact signs and numerals.
    tokens = []
    cursor = 0
    for match in LITERAL.finditer(text):
        tokens.extend(_words(text[cursor : match.start()]))
        tokens.append(("literal", match[0]))
        cursor = match.end()
    tokens.extend(_words(text[cursor:]))
    return tuple(tokens)


def _words(text):
    text = text.casefold()
    for pattern, substitute in ALIASES:
        text = re.sub(pattern, substitute, text)
    return re.findall(r"\w+", re.sub(r"\b(?:the|a|an)\b", "", text))


def signature(row):
    # Do not merge rows whose assumptions/evidence describe different contexts.
    return tuple(
        tuple(semantic_step(line) for line in row[key].splitlines()) for key in PHASES
    )


def duplicate(row, other):
    if any(row.get(k, "") != other.get(k, "") for k in ("assumption", "evidence")):
        return False
    return signature(row) == signature(other)
