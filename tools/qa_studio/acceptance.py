"""Run repeatable QAForge acceptance examples without writing to the tester's history."""

import argparse
from datetime import datetime

from .benchmark import STORIES
from .design import ROOT, TYPES, RequestSpec, generate, validate
from .exports import export
from .intelligence_checks import FORMULA, STRICT
from .presentation_checks import CART, COUPON, compile_cases

EXAMPLES = {
    "coupons": (COUPON, TYPES),
    "banking": (STORIES["Banking"], ("positive", "negative", "boundary")),
    "search": ('Search for "running shoes"', ("boundary", "edge")),
    "permutations": ("6P2", TYPES),
    "combinations": ("6C2", TYPES),
    "arithmetic": ("10% of ₹1,200\n(1200 - 120) * 1.18\nround(2.675,2)", ("positive",)),
    "strict_decimal": (STRICT, ("positive", "negative", "boundary")),
    "cart_automatic": (CART.rsplit("\n", 1)[0], ("positive", "negative", "boundary")),
    "business_score": (FORMULA, ("positive",)),
}
LIVE = {
    "appointments": (STORIES["Healthcare"], TYPES),
    "passwords": (STORIES["Authentication"], TYPES),
    "api": (
        "POST /users accepts a name of 2 to 50 characters and a unique email. Return HTTP 201 on success, HTTP 400 on invalid names and HTTP 409 for duplicate email addresses.",
        TYPES,
    ),
    "tracking": (
        "A customer enters a 12-digit tracking number. Show the shipment status for a known number. Reject malformed numbers. Display a not-found message for unknown numbers.",
        TYPES,
    ),
}


def run(directory, examples):
    directory.mkdir(parents=True, exist_ok=True)
    summary = []
    success = True
    for name, (story, kinds) in examples.items():
        target = 3 * len(kinds)
        print(f"Testing {name}", flush=True)
        (directory / f"{name}.txt").write_text(story, encoding="utf-8")
        rows, notes = generate(
            RequestSpec(requirement=story, categories=list(kinds), count=3)
        )
        if rows:
            validate(rows)
            for fmt in ("feature", "xlsx", "csv", "json"):
                data = export(rows, fmt)
                if fmt == "feature" and len(compile_cases(data.decode())) != len(rows):
                    raise ValueError(f"{name} failed Gherkin round trip")
                (directory / f"{name}.{fmt}").write_bytes(data)
        if len(rows) != target:
            success = False
        message = f"{name} | {len(rows)}/{target} | " + " ".join(notes)
        summary.append(message)
        (directory / "summary.txt").write_text("\n".join(summary), encoding="utf-8")
        print(message)
    return success


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--live",
        action="store_true",
        help="Also exercise four requirements using the configured Ollama model.",
    )
    args = parser.parse_args()
    folder = (
        ROOT
        / "reports"
        / "qaforge"
        / datetime.now().strftime("acceptance-%Y%m%d-%H%M%S-%f")
    )
    print(f"Reports: {folder}")
    if not run(folder, EXAMPLES | (LIVE if args.live else {})):
        raise SystemExit(
            "Some categories returned fewer cases than requested. Review summary.txt."
        )
