"""Build reviewable search variations only for simple, unambiguous search stories."""

import re

SEARCH = re.compile(
    r"(?:(?:i want (?:a |the )?(?:user|customer) to |i want to |(?:the |a )?(?:user|customer) ))?"
    r"(?:(?:log ?in|logs in|signs? in)(?: (?:to|on|into) ([\w.-]+))? and )?"
    r"search(?:es)? for (?P<quote>[\"']?)(?P<query>[\w-]+(?: [\w-]+){0,5})(?P=quote)[.!]?",
    re.IGNORECASE,
)
RULE = re.compile(
    r"\b(and|or|with|then|when|if|without|only|should|must|under|over|by|within|up|to|limit|at|in|on|from|for|not)\b",
    re.IGNORECASE,
)


def search_variants(story: str, kind: str, count: int) -> list[dict]:
    """Vary the matching data or the query without assuming a product-specific length limit."""
    if kind not in {"boundary", "edge"}:
        return []
    match = SEARCH.fullmatch(story.strip())
    if not match or RULE.search(match["query"]):
        return []
    query = match["query"]
    if not query.isascii() or not all(word.isalpha() for word in query.split()):
        return []
    site = match[1]
    if site and site.islower():
        site = site.capitalize()
    context = "the user is on the search page"
    if re.search(
        r"\b(?:log ?in|logs in|signs? in)\b",
        story[: story.lower().find("search")],
        re.IGNORECASE,
    ):
        context = "the user is signed in" + (f" to {site}" if site else "")
    if kind == "boundary":
        variations = [
            ("No matches", "zero records match", "no matching records are displayed"),
            (
                "One match",
                "exactly one record matches",
                "the only matching record is displayed",
            ),
            (
                "Two matches",
                "exactly 2 records match",
                "both matching records are displayed",
            ),
        ]
        return [
            {
                "title": f'{title} for "{query}"',
                "given": [context, f'{state} "{query}"'],
                "when": [f'the user searches for "{query}"'],
                "then": [result],
                "assumption": "Confirm that a controlled set of search records is available.",
            }
            for title, state, result in variations[:count]
        ]
    alternate = query.upper() if query != query.upper() else query.lower()
    variations = [
        ("Different letter case", alternate, "letter case"),
        ("Leading space", " " + query, "leading spaces"),
        ("Trailing space", query + " ", "trailing spaces"),
    ]
    return [
        {
            "title": f'{title} in the search for "{query}"',
            "given": [
                context,
                f'the user has already searched for "{query}"',
            ],
            "when": [f'the user searches for "{value}"'],
            "then": [
                "the new results should contain exactly the same items as the original results"
            ],
            "assumption": f"Confirm that search ignores {condition}.",
        }
        for title, value, condition in variations[:count]
    ]
