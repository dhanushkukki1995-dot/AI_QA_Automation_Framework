"""Run a local QAForge comparison without changing application settings or history."""

import argparse
import json
from datetime import datetime
from statistics import median
from time import perf_counter

import requests

from . import design
from .engine import MODELS, OllamaProvider
from .exports import export

URL = "http://127.0.0.1:11434/api"
STORIES = {
    "Banking": (
        "A registered customer can transfer money to an existing beneficiary. The minimum transfer amount "
        "is ₹1 and the maximum is ₹50,000 per transaction. Transfers exceeding the available balance must "
        "be rejected. Successful transfers must update the account balance and generate a unique transaction reference number."
    ),
    "Healthcare": (
        "A patient may book a 30-minute visit starting between 09:00 and 17:30 inclusive. "
        "Reject occupied slots. A confirmed visit must display a booking ID."
    ),
    "Commerce": (
        "An order of ₹1,000 or more qualifies for a 10% coupon discount capped at ₹500. "
        "Reject expired coupons and leave the total unchanged. Display the final payable amount."
    ),
    "Authentication": (
        "Passwords must contain 8 to 16 characters inclusive, one uppercase letter, one lowercase "
        "letter, a digit and a special character. Reject spaces and mismatched confirmation."
    ),
}
QUICK = ("positive", "negative", "edge", "boundary")


def call(session, payload):
    response = session.post(
        f"{URL}/generate", json=payload, timeout=(5, 180), allow_redirects=False
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("done") or data.get("done_reason") == "length":
        raise ValueError("Incomplete model output")
    return data


def trial(session, model, domain, kinds, count, repeat):
    spec = design.RequestSpec(
        requirement=STORIES[domain], categories=kinds, count=count
    )
    calls, rows, notes = [], [], []
    start = perf_counter()
    first = None

    class BenchmarkProvider(OllamaProvider):
        def _request(self, body):
            groups = body["format"]["properties"]
            entry = {
                "category": ", ".join(groups),
                "categories": list(groups),
                "retry": "\nRepair:" in body["prompt"],
                "requested": sum(group["maxItems"] for group in groups.values()),
            }
            calls.append(entry)
            before = perf_counter()
            try:
                data = call(session, body)
                entry["tokens"] = data.get("eval_count")
                entry["load_ms"] = round(data.get("load_duration", 0) / 1e6, 2)
                entry["raw"] = data.get("response", "")
                return data
            except ValueError as error:
                entry["error"] = str(error)
                raise
            finally:
                entry["seconds"] = round(perf_counter() - before, 3)

    infer = BenchmarkProvider({"model": model, "temperature": 0})
    for event in design.batches(spec, kinds, provider=infer, local_rules=False):
        rows, notes = event["rows"], event["notes"]
        if rows and first is None:
            first = round(perf_counter() - start, 3)
        if calls:
            calls[-1]["accepted_total"] = len(rows)
    return build_result(
        model, domain, repeat, count * len(kinds), rows, notes, calls, first, start
    )


def build_result(model, domain, repeat, target, rows, notes, calls, first, start):
    return {
        "model": model,
        "domain": domain,
        "round": repeat,
        "target": target,
        "accepted": len(rows),
        "seconds": round(perf_counter() - start, 3),
        "first_seconds": first,
        "retries": sum(c["retry"] for c in calls),
        "notes": notes,
        "calls": calls,
        "rows": rows,
    }


def save(folder, results):
    (folder / "results.json").write_text(
        json.dumps({"stories": STORIES, "runs": results}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    lines = [
        "QAForge local benchmark | Warm-up excluded | Rule-based generation disabled",
        "Accepted means QAForge validation passed. Review the feature files for business accuracy.",
    ]
    for model in MODELS:
        runs = [r for r in results if r["model"] == model]
        if not runs:
            continue
        seconds = sum(r["seconds"] for r in runs)
        accepted = sum(r["accepted"] for r in runs)
        target = sum(r["target"] for r in runs)
        first = [r["first_seconds"] for r in runs if r["first_seconds"] is not None]
        latency = f"{median(first):.1f}s" if first else "none"
        retries = sum(r["retries"] for r in runs)
        lines.append(
            f"{model} | {accepted}/{target} accepted | {seconds:.1f}s total | "
            f"{latency} median first result (nonempty runs) | {retries} retries | "
            f"{60 * accepted / max(seconds, 0.001):.1f} accepted/min"
        )
    for r in results:
        lines.append(
            f"{r['model']} | round {r['round']} | {r['domain']} | {r['accepted']}/{r['target']} | {r['seconds']}s"
        )
    report = "\n".join(lines)
    (folder / "summary.txt").write_text(report, encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--full",
        action="store_true",
        help="All four categories per domain, three cases each",
    )
    parser.add_argument("--rounds", type=int, choices=range(1, 6), default=1)
    args = parser.parse_args()
    results = []
    folder = (
        design.ROOT
        / "reports"
        / "qaforge"
        / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    )
    with requests.Session() as session:
        session.trust_env = False
        tags = session.get(f"{URL}/tags", timeout=10, allow_redirects=False)
        tags.raise_for_status()
        missing = set(MODELS) - {m["name"] for m in tags.json()["models"]}
        if missing:
            raise SystemExit(f"Missing Ollama models: {sorted(missing)}")
        folder.mkdir(parents=True)
        print(f"Reports: {folder}", flush=True)
        for cycle in range(args.rounds):
            for model in MODELS[::-1] if cycle % 2 else MODELS:
                print(f"Warming up {model}", flush=True)
                call(
                    session,
                    {
                        "model": model,
                        "prompt": "Reply OK",
                        "stream": False,
                        "keep_alive": "10m",
                        "options": {"num_ctx": 4096},
                        **({"think": False} if model.startswith("qwen3") else {}),
                    },
                )
                for domain, category in zip(STORIES, QUICK, strict=True):
                    kinds = list(design.TYPES) if args.full else [category]
                    print(f"{model} | {domain} | {', '.join(kinds)}", flush=True)
                    result = trial(
                        session, model, domain, kinds, 3 if args.full else 1, cycle + 1
                    )
                    results.append(result)
                    report = save(folder, results)
                    if result["rows"]:
                        name = f"{cycle + 1}-{domain}-{model.replace(':', '-')}.feature"
                        (folder / name).write_bytes(export(result["rows"], "feature"))
        print(report)
        print(f"Reports: {folder}")


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, ValueError) as exc:
        raise SystemExit(
            f"Benchmark stopped. Check ollama list and the local service. {exc}"
        ) from exc
