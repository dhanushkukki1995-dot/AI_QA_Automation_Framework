"""QAForge | Request structured scenarios and validate generated or edited steps."""

import json
import re
from pathlib import Path
from time import perf_counter
from urllib.parse import urlsplit

from pydantic import BaseModel, Field

from tools.qa_generator.generator import FIELDS

from .boundary import boundary_issue, simple_plan
from .business_math import check_business_result, formula_plan
from .discounts import discount_variants
from .engine import DEFAULT_MODEL, CaseProvider, OllamaProvider
from .flow import FOCUS, PHASES, clean_generated_steps, phase_text
from .math_cases import check_equations, direct, math_variants, validate_request
from .quantities import derive_cart_plan, quantity_plan
from .review import MISSING_INPUT, review_issue
from .rules import extract_rules
from .search_variants import search_variants
from .semantics import duplicate
from .transfers import transfer_variants
from .wording import clarify_outcome, refine

ROOT = Path(__file__).resolve().parents[2]
CONFIG = json.loads((ROOT / "config/domains/ai.json").read_text(encoding="utf-8-sig"))
SETTINGS = CONFIG["applications"]["ollama"]["environments"]["qa"]
SETTINGS = {**SETTINGS, "model": DEFAULT_MODEL, "temperature": 0}
TYPES = tuple(FOCUS)


class RequestSpec(BaseModel):
    requirement: str = Field(min_length=1, max_length=4000)
    categories: list[str] = Field(min_length=1, max_length=4)
    count: int = Field(ge=1, le=3)


def validate(rows: list[dict]) -> list[dict]:
    """Use the same checks for model results and manually edited exports."""
    if not 1 <= len(rows) <= 12:
        raise ValueError("Choose between 1 and 12 scenarios.")
    seen = set()
    validated = []
    for row in rows:
        extra = set(row) - {*FIELDS, "type"}
        if row.get("type") not in TYPES or not extra <= {"evidence", "assumption"}:
            raise ValueError("Invalid case fields.")
        for key in ("title", *extra):
            value = row.get(key)
            if (
                not isinstance(value, str)
                or not value.strip()
                or not value.isprintable()
                or len(value) > 500
            ):
                raise ValueError(
                    f"Use one non-empty line of up to 500 characters for {key}."
                )
            row[key] = value.strip()
        for key in PHASES:
            row[key] = phase_text(key, row.get(key))
        check_equations(row)
        check_business_result(row)
        title = row["title"].casefold()
        steps = tuple(row[k].casefold() for k in FIELDS[1:])
        if title in seen or steps in seen:
            raise ValueError(
                "Duplicate scenarios. Use fewer cases or clarify the requirement."
            )
        if any(duplicate(row, other) for other in validated):
            raise ValueError(
                "Semantically duplicate scenarios. Preserve distinct inputs, actions or outcomes."
            )
        seen.update((title, steps))
        validated.append(row)
    return rows


def categories_for(spec: RequestSpec) -> list[str]:
    """Keep inference local and reuse the framework endpoint and HTTP client."""
    kinds = list(dict.fromkeys(spec.categories))
    if not spec.requirement.strip() or not set(kinds).issubset(TYPES):
        raise ValueError("Enter a requirement and choose supported categories.")
    if urlsplit(SETTINGS["base_url"]).hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("Configure a local Ollama endpoint.")
    validate_request(spec.requirement)
    formula_plan(spec.requirement, kinds, spec.count)
    return kinds


def generate(spec: RequestSpec) -> tuple[list[dict], list[str]]:
    """Preserve the synchronous API for scripts."""
    for event in batches(spec, categories_for(spec)):
        if event["done"]:
            return event["rows"], event["notes"]
    raise RuntimeError("Generation ended unexpectedly.")


request_cases = OllamaProvider(SETTINGS)


def _groups(kinds, kept, count, together):
    """Bound each structured request to six cases; custom providers retain their legacy contract."""
    group, total = [], 0
    for kind in kinds:
        needed = count - kept[kind]
        if group and (not together or total + needed > 6):
            yield group
            group, total = [], 0
        group.append(kind)
        total += needed
    if group:
        yield group


def batches(spec, kinds, provider: CaseProvider | None = None, *, local_rules=True):
    infer = provider or request_cases
    together = isinstance(infer, OllamaProvider)
    rows = []
    kept = dict.fromkeys(kinds, 0)
    reasons = dict.fromkeys(kinds, "Too few distinct cases.")
    unsupported = set()
    extracted = extract_rules(spec.requirement)
    explicit = local_rules and bool(direct(spec.requirement))
    quantities = (
        quantity_plan(spec.requirement, kinds, spec.count) if local_rules else None
    )
    simple = (
        derive_cart_plan(spec.requirement, kinds, spec.count)
        or simple_plan(spec.requirement, kinds, spec.count)
        if local_rules and not quantities and not explicit
        else None
    )
    formulas = (
        formula_plan(spec.requirement, kinds, spec.count) if local_rules else None
    )
    exhaustive = (
        explicit or quantities is not None or simple is not None or formulas is not None
    )
    prepared = (
        quantities[0]
        if quantities
        else simple
        if simple is not None
        else formulas
        if formulas is not None
        else (
            {
                kind: math_variants(spec.requirement, kind, spec.count)
                or discount_variants(spec.requirement, kind, spec.count)
                or transfer_variants(spec.requirement, kind, spec.count)
                or search_variants(spec.requirement, kind, spec.count)
                for kind in kinds
            }
            if local_rules
            else dict.fromkeys(kinds, None)
        )
    )
    kinds = sorted(kinds, key=lambda kind: not prepared[kind])

    def accept(kind, cases, local):
        reason = "Too few distinct cases."
        if cases and all(
            isinstance(case, dict) and case.get("title") == "" for case in cases
        ):
            unsupported.add(kind)
        missing_inputs = 0
        needed = spec.count - kept[kind]
        for case in cases[:needed]:
            if isinstance(case, dict) and case.get("title") == "":
                reason = "Insufficient detail for more distinct scenarios."
                continue
            if not isinstance(case, dict) or set(case) - {
                "title",
                "assumption",
                *PHASES,
                *({"evidence"} if local else set()),
            }:
                reason = "Use the requested scenario fields."
                continue
            row = {"type": kind, **case}
            if isinstance(row.get("title"), str):
                row["title"] = re.sub(
                    r"^\s*Scenario\s*:\s*", "", row["title"], flags=re.IGNORECASE
                )
            if row.get("assumption") in ("", None):
                row.pop("assumption", None)
            try:
                validate([row])
                clean_generated_steps(row)
                clarify_outcome(row, spec.requirement)
                if not quantities and simple is None and formulas is None:
                    refine(row, spec.requirement)
                validate([*rows, row])
            except ValueError as error:
                reason = str(error)
                continue
            issue = review_issue(row, spec.requirement, rows)
            if not issue and not local:
                issue = boundary_issue(row, spec.requirement, extracted)
            if issue:
                missing_inputs += int(issue == MISSING_INPUT)
                reason = issue
                continue
            rows.append(row)
            kept[kind] += 1
        if (
            kind == "boundary"
            and cases
            and missing_inputs == len(cases)
            and not re.search(
                r"\d|\b(?:first|last|zero|one|empty|maximum|minimum|limit|between|least|most)\b",
                spec.requirement,
                re.IGNORECASE,
            )
        ):
            unsupported.add(kind)
            reason = (
                "No concrete boundary was found. Include a limit or an example value."
            )
        if explicit and len(cases) < needed and kept[kind] == len(cases):
            reason = (
                "Add a different calculation on each line for more positive examples."
            )
        reasons[kind] = reason

    for attempt in range(2):
        local_kinds = [k for k in kinds if not attempt and prepared[k]]
        missing = [
            k
            for k in kinds
            if kept[k] < spec.count and k not in unsupported and k not in local_kinds
        ]
        if exhaustive:
            for kind in missing:
                if not attempt:
                    reasons[kind] = (
                        "No additional explicit formula or applicable variation."
                        if explicit
                        else "No further distinct cases are supported by the explicit rule or input list."
                    )
            missing = []
        if not attempt:
            groups = [([k], True) for k in local_kinds]
        else:
            groups = []
        groups += [(g, False) for g in _groups(missing, kept, spec.count, together)]
        for group, local in groups:
            source = "rules" if local else "ollama"
            label = ", ".join(group)
            yield {
                "source": source,
                "done": False,
                "kind": label,
                "categories": group,
                "retry": bool(attempt),
                "rows": rows.copy(),
                "notes": [],
            }
            started = perf_counter()
            targets = {k: spec.count - kept[k] for k in group}
            feedback = ""
            if attempt:
                accepted = [r["title"] for r in rows]
                feedback = (
                    "\nRepair: "
                    + "; ".join(f"{k}: {reasons[k]}" for k in group)
                    + ". Avoid repeating "
                    + json.dumps(accepted)
                )
            if not attempt and together and not local and rows:
                feedback = (
                    "\nDo not repeat these already generated case titles: "
                    + json.dumps([r["title"] for r in rows])
                )
            try:
                if local:
                    cases = {group[0]: prepared[group[0]]}
                elif together and len(group) > 1:
                    cases = infer.generate_many(spec, targets, feedback)
                else:
                    kind = group[0]
                    batch = spec.model_copy(
                        update={"categories": [kind], "count": targets[kind]}
                    )
                    cases = {kind: infer(batch, kind, feedback)}
            except ValueError:
                for k in group:
                    reasons[k] = "The model returned an incomplete response."
                continue
            for kind in group:
                accept(kind, cases.get(kind, []), local)
            print(
                f"[QAForge] {label} attempt {attempt + 1} ({source}) {perf_counter() - started:.1f}s "
                + ", ".join(f"{k} {kept[k]}/{spec.count}" for k in group),
                flush=True,
            )

    notes = [
        f"{k.title()} — {kept[k]} of {spec.count}. {reasons[k]}"
        for k in kinds
        if kept[k] < spec.count
    ]
    if quantities:
        covered = {int(row["when"].split()[-1]) for row in rows}
        missing = [str(n) for n in quantities[1] if n not in covered]
        notes = []
        if missing:
            notes.append(
                "Quantities outside the selected categories or target: "
                + ", ".join(missing)
                + ". Check Positive, Negative and Boundary and increase the target if available."
            )
        if len(rows) < sum(map(len, prepared.values())):
            notes.extend(dict.fromkeys(reasons.values()))
        if not missing:
            notes.append("All listed quantities covered once.")
    yield {"done": True, "rows": rows, "notes": notes}
