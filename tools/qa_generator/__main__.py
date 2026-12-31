"""Build 4 | Run the test case generator and export drafts for manual review."""

import argparse
import json
import webbrowser
from datetime import datetime
from pathlib import Path
from tempfile import mkdtemp

from gherkin.parser import Parser
from requests import RequestException

from core.exceptions import FrameworkError
from tests.api.clients.base_api_client import BaseAPIClient

from .generator import CATEGORIES, TestCaseGenerator, case_schema, validate_cases

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = Path(__file__).parent / "examples"


def render_feature(cases: dict) -> str:
    """Assign stable IDs within each draft and check the generated Gherkin."""
    lines = [
        "# AI QA Framework | Draft for review. Step bindings are not included.",
        "Feature: Requirement validation",
    ]
    index = 0
    for category in CATEGORIES:
        for case in cases[category]:
            index += 1
            lines.extend(
                [
                    "",
                    f"  @{category}",
                    f"  Scenario: TC_DRAFT_{index:03d} - {case['title']}",
                    f"    Given {case['given']}",
                    f"    When {case['when']}",
                    f"    Then {case['then']}",
                ]
            )
    feature = "\n".join(lines) + "\n"
    Parser().parse(feature)
    return feature


def save_draft(folder: Path, cases: dict, source: str, requirement: str) -> Path:
    """Keep every run separate so earlier work stays intact."""
    feature = render_feature(cases)
    folder.mkdir(parents=True, exist_ok=True)
    prefix = datetime.now().strftime("%Y%m%d_%H%M%S_")
    draft = Path(mkdtemp(prefix=prefix, dir=folder))
    record = {"source": source, "requirement": requirement, "cases": cases}
    (draft / "cases.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (draft / "draft.feature").write_text(feature, encoding="utf-8")
    # Escape markup before embedding any model or user text inside the local script.
    template = Path(__file__).with_name("review.html").read_text(encoding="utf-8")
    blocks = json.dumps(feature.strip().split("\n\n")).replace("<", r"\u003c")
    data = json.dumps(record).replace("<", r"\u003c")
    start, rest = template.split("__RECORD__;")
    middle, end = rest.split("__BLOCKS__;")
    review = f"{start}{data};{middle}{blocks};{end}"
    (draft / "review.html").write_text(review, encoding="utf-8")
    return draft


def main() -> None:
    parser = argparse.ArgumentParser(description="Create reviewable BDD scenarios.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--demo",
        action="store_true",
        help="Use the bundled sample without contacting Ollama",
    )
    mode.add_argument("--text", help="Plain-English requirement")
    mode.add_argument("--file", type=Path, help="UTF-8 requirement file")
    parser.add_argument(
        "--count", type=int, choices=(1, 2, 3), help="Cases per category, default 1"
    )
    parser.add_argument(
        "--open", action="store_true", help="Open the review screen in your browser"
    )
    args = parser.parse_args()
    try:
        if args.demo:
            if args.count is not None:
                parser.error("The offline demo has a fixed case count.")
            requirement = (EXAMPLES / "login.txt").read_text(encoding="utf-8")
            source = "Offline sample"
            cases = validate_cases(
                json.loads((EXAMPLES / "login.json").read_text()), case_schema(1)
            )
        else:
            requirement = (
                args.file.read_text(encoding="utf-8-sig") if args.file else args.text
            )
            config = json.loads(
                (ROOT / "config/domains/ai.json").read_text(encoding="utf-8-sig")
            )
            settings = config["applications"]["ollama"]["environments"]["qa"]
            source = settings["model"]
            with BaseAPIClient(settings) as client:
                client.session.trust_env = False
                cases = TestCaseGenerator(client).generate(requirement, args.count or 1)
        draft = save_draft(
            ROOT / "tools/qa_generator/drafts", cases, source, requirement.strip()
        )
    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        RequestException,
        FrameworkError,
    ) as error:
        parser.exit(
            1,
            f"Generation failed: {error}\nCheck the input, local Ollama service and model.\n",
        )
    print(
        f"{source} | {len(cases['positive'])} positive, {len(cases['negative'])} negative"
    )
    print(f"Review drafts in {draft}")
    if args.open:
        webbrowser.open((draft / "review.html").as_uri())


if __name__ == "__main__":
    main()
