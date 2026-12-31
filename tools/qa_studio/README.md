# QAForge AI — Scenario Intelligence Upgrade

QAForge AI runs inside the AI QA Automation Framework. Follow the [project setup and scoring example](../../README.md#qaforge-ai) from the repository root.

## Run

Use the project virtual environment. Install the selected model for inference and both models for a comparison. From the framework root run `python -m tools.qa_studio`. The normal flow is unchanged. Paste or upload a requirement, choose categories and a target, generate, review and export. Download edits before leaving. Use only sample data without secrets.

Studio defaults to qwen3:1.7b with thinking disabled. In PowerShell, set `$env:QAFORGE_MODEL = 'llama3.2:3b'` before startup to use Llama. Remove that environment variable to return to Qwen. The header shows the configured model. The separate regression framework retains its own settings. Studio uses the configured local Ollama endpoint. A missing model produces an error. No remote fallback is used.

## How generation works

The CaseProvider interface in engine.py accepts a request, category and feedback and returns drafts. Pass a provider into design.batches to integrate a different backend. The bundled provider is Ollama. Generation and benchmarking use the same prompt, schema, temperature zero and seed 42. Single-category calls use 4096-token context; grouped calls use 8192. Up to six requested cases are batched into one structured call. Custom single-category providers remain compatible.

The English extractor records candidate ranges, comparisons, times, quantities, percentages and clauses with policy keywords. It sends a compact subset to the model. It cannot prove that every rule is covered. Simple searches and eligible whole-rupee transfer stories may use local rules. Review inferred assumptions, numbers and exception paths before approving. The generator checks structure, placeholders, duplicate steps, selected arithmetic and observable outcomes. There can be fewer drafts than requested. Feature files need matching step definitions to execute.

## Cache and metrics

The cache uses the last 30 original history records in local/history.sqlite3. A complete matching result up to 24 hours old can be reused. The key includes request text, ordered categories, target, model tag, endpoint, temperature and engine version. The cache does not detect a changed digest behind an unchanged model tag. Set `$env:QAFORGE_CACHE = '0'` before startup to bypass reads. New results still enter local history. Old records remain readable. Cache hits do not duplicate history. Edits are never cached.

The results bar displays first and total times or a cache hit. History shows model, duration and retries for new runs. The final /generate/live event and /generate response include metrics with attempt durations, counts, source and retries, plus extracted rules. Category times include request and validation overhead.

## Comparison and checks

Run `python -m tools.qa_studio.benchmark` for the quick comparison, or `python -m tools.qa_studio.benchmark --full --rounds 2` for 48 requested cases per model per round with alternating model order. This uses http://127.0.0.1:11434, warms each model, skips history, cache and rule-generated cases, and writes summary.txt, results.json and available feature files under reports/qaforge. Review business accuracy separately. Local rule hints and validation still apply.

Run offline checks from the project root with `python -m unittest tools.qa_studio.checks tools.qa_studio.document_checks tools.qa_studio.flow_checks tools.qa_studio.review_checks tools.qa_studio.performance_checks`.

## Local calculation examples

For a direct test, select Positive and target 3, then paste three lines.

    5P3
    5C3
    10% of ₹1,200

Expected results are 60, 10 and 120. A single exercise such as `perm(6,2)` can also produce related cases for other selection sizes, invalid arguments and boundaries. The counting convention assumes distinct items without replacement. Counts are calculated without listing every arrangement.

Supported operators are +, -, *, /, ^, **, ! and postfix %. For a percentage use `10% of 1200` or `1200 * 10%`. For an increase use `1200 * (1 + 10%)`. Enter modulo as mod(7,3). Functions include min, max, abs, mean, sum, sqrt (exact roots), round(value, places) (half away from zero), factorial, perm and comb. Use ungrouped numbers inside functions because commas separate arguments. Monetary symbols are labels and no unit conversion is performed. Use a single currency. Arithmetic uses exact fractions. Longer or nonterminating decimals may display as fractions. Limits include 400 characters, 90 tokens, 100 for factorial and power magnitude, and 10,000 for population. Large outputs are bounded.

Simple explicit numeric equations in Then steps are checked during drafting and export. This cannot prove that arbitrary prose, hidden fees, rounding policies, formulas or source values reflect the intended business requirement. Review the chosen inputs and rates. Other requirements still use the existing local rules or Ollama. Run `python -m unittest tools.qa_studio.math_checks` to check the calculator.

## Feature presentation and final checks

The review panel names the feature from its case text. Downloads recompute the name and tags from only the selected, edited cases. Primary types still drive filters and totals. Secondary tags indicate additional likely coverage, so their counts can overlap. They are inferred from wording and should be reviewed.

Gherkin output groups adjacent cases only when titles and steps share a pattern and differ in supported literal values. Grouping requires identical tags, assumptions and evidence. Every export is parsed and compiled against the individual names, steps, tags and order. If grouping loses information, separate scenarios are used. Repeated assumptions appear in the feature description with references for subsets. Excel keeps each case on its own row with coverage tags and a separate sheet for shared assumptions. CSV and JSON retain the original per-case fields, including assumptions, for downstream compatibility.

Run these commands from the project root using the framework virtual environment. The acceptance tool writes requirements, four export formats and summary.txt to a new reports/qaforge/acceptance-* directory. It does not change dashboard history or cache. The desktop server does not need to be running.

- Offline verification of Studio modules: `python -m unittest tools.qa_studio.checks tools.qa_studio.document_checks tools.qa_studio.flow_checks tools.qa_studio.review_checks tools.qa_studio.performance_checks tools.qa_studio.math_checks tools.qa_studio.presentation_checks tools.qa_studio.intelligence_checks`
- Offline examples: `python -m tools.qa_studio.acceptance`
- All examples including live Ollama prompts: `python -m tools.qa_studio.acceptance --live`

Offline targets are 12 coupon cases, 9 transfers, 6 searches, 12 permutations, 12 combinations, 3 arithmetic cases, 9 strict-decimal cases, 9 automatically derived cart cases and 3 business-score cases. Live coverage adds 12 cases each for healthcare, authentication, APIs and shipment tracking. The command reports any shortfall instead of filling missing cases with duplicates. Review the live outputs against each .txt requirement. A successful generation or compilation does not run the application under test. Real execution still needs step definitions, fixtures and test data.

### Review the Gherkin output

The preview shows all cases until you select cases. Then it follows the download selection across filters. Collapse the preview to edit individual cards. Compatible consecutive rows with matching tags, evidence and assumptions form outlines. If titles differ but step patterns are compatible, a scenario_title example column retains the reviewed titles. Signed numeric values are supported. The compiler verifies each expanded title, ordered step and tag.

For the included cart example, choose Positive, Negative and Boundary with target 3. The local rule handles a simple additive cart requirement with minimum and maximum allowed quantity, a quoted validation message, unchanged cart on failure and a final list of integer quantities. It treats the list as exhaustive and respects category caps. Other wording or more complex rules may use Ollama. No extra edge cases are invented for this list.


## Scenario intelligence (new)

Install this ZIP at the existing framework root (with Studio stopped). It is a cumulative replacement of `tools/qa_studio`, not a replacement of your complete framework. No changes are made to the core QA framework, configuration, tests, QA generator, or local history. Back up your existing Studio folder before extracting. Keep your existing virtual environment and installed Ollama models.

- The results panel shows extracted business rules, their source clauses, numeric comparison operators, units and candidate values. Quoted error messages are kept as evidence rather than mistaken for new rules. Conditional clauses, explicit inequalities, decimal and time-of-day ranges are recognized. The candidates indicate whether a comparison is true, **not** whether the overall business transaction should be accepted. Review inferred field labels, precision, units, inclusive endpoints and overnight/timezone rules. Complex conditions and unsupported phrasing still go to Ollama; the extraction is heuristic rather than a proof of complete coverage.
- For the included cart rule, the explicit quantity list is now optional. Without the list the local planner derives limits and adjoining integer values, with observable cart and error assertions. Existing explicit lists remain exhaustive. The local planner also supports a complete one-field numeric validation contract: for example, `The temperature must be between -10.5 and 20.5 exclusive. Use 1 decimal place. Valid values must be accepted. Invalid values must display "Out of range".` Select Positive, Negative and Boundary with target 3. The planner covers all six adjacent boundary values across those categories, without duplicate cases. It supports explicit integer/decimal precision and strict/inclusive endpoints. Select all relevant categories; a category cap of three means a single category cannot contain all six points. It does not invent unrelated edge conditions.
- Business formulas can be calculated with supplied inputs without any model request. Example (select Positive, target 3):
  ```
  Formula: score = correct answers * 4 - incorrect answers * 1
  Example: correct answers = 8; incorrect answers = 2
  Example: correct answers = 6; incorrect answers = 4
  Example: correct answers = 4; incorrect answers = 6
  ```
  Results are 30, 20 and 10. The same bounded exact calculator supports explicit arithmetic, rounding, discounts, permutations/combinations, and named formula inputs. Use semicolons between numeric assignments and one Example per line. No Python expression evaluation or model-authored arithmetic is executed. Invalid/incomplete local formulas produce a validation error. Formula inputs, result, and source are available for review; the explicit formula result is independently checked on export when its input/result syntax is retained.
- Near-duplicate detection uses conservative normalized phrasing and known synonym pairs, preserving literal data, polarity, actor, action sequence and separate contexts. It checks drafted and edited cases. It does not use paid embedding services and cannot recognize every paraphrase. Primary categories stay as requested so selection/filters do not change; supplementary tags distinguish actual rejection/success and boundary intent. Review inferred classifications.
- Scenario outlines are built in Python from compatible steps, including signed and decimal values, and compiled back to the original individual cases. Different titles are preserved as a scenario_title column rather than silently replaced. Unsafe or incompatible rows stay separate. Original editable per-case cards, history, PDF/DOCX/TXT upload, Gherkin preview, CSV, Excel and JSON exports remain supported.
- Batching shares the requirement and rule hints across groups (up to six cases per inference call). A fully model-generated 12-case request can complete in two initial calls instead of four. One bounded repair pass requests only missing categories/cases. Local rule and cache paths require zero model calls. The results bar displays actual LLM calls. Larger contexts, hardware, model response complexity and repairs affect elapsed time; no wall-clock speedup is guaranteed. The cache version is bumped, preserving old history but preventing reuse of older generation results. The benchmark now uses the same batched adapter with local rules disabled.

Regression checks:

```powershell
python -m unittest tools.qa_studio.checks tools.qa_studio.document_checks tools.qa_studio.flow_checks tools.qa_studio.review_checks tools.qa_studio.performance_checks tools.qa_studio.math_checks tools.qa_studio.presentation_checks tools.qa_studio.intelligence_checks
python -m tools.qa_studio.acceptance
```

Use `python -m tools.qa_studio.acceptance --live` on your machine with Ollama running for real-model acceptance. Offline tests use the real framework HTTP client contract with simulated inference responses. See the [project validation summary](../../README.md#check-the-generator) for results and scope.
