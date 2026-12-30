![AI QA Automation Framework — Build 3. All 51 scenarios passed in local regression.](docs/assets/qa-overview.png)

[![GitHub Actions on main](https://github.com/dhanushkukki1995-dot/AI_QA_Automation_Framework/actions/workflows/automation.yml/badge.svg?branch=main)](https://github.com/dhanushkukki1995-dot/AI_QA_Automation_Framework/actions/workflows/automation.yml) **[Explore the code](#inside-the-framework)** · **[Run a test](#quick-start)** · **[Read a report](#execution-reports)** · **[Run CI](#github-actions)**

# AI QA Automation Framework

**What should a test prove?** A checkout total should add up to the cent. A protected API should reject an anonymous request. A language model should return JSON that a program can parse.

This Python framework turns each question into a readable Gherkin scenario. Pytest runs the steps, and a custom HTML report shows which check failed and what happened before it.

| Explore a suite | Local result | What it checks |
| --- | ---: | --- |
| [UI · SauceDemo](tests/ui/features/) | **17/17** | Login, inventory, sorting, cart changes, checkout and logout |
| [API · DummyJSON](tests/api/features/ecommerce/dummyjson/) | **28/28** | Authentication, token refresh, product and user operations, schemas and error responses |
| [AI · Ollama](tests/ai/features/chatbot.feature) | **6/6** | Expected answers, false assumptions, JSON syntax, response time and consistency |

**Build 3 · v2.0.0 release candidate** · The table records a local regression run. The workflow badge tracks `main`. [See which suites run in CI](#github-actions).

## Follow one test from cart to checkout

A backpack costs **$29.99** and a bike light costs **$9.99**. SauceDemo shows **$3.20** in tax. Would a test catch a checkout page that shows the correct total but the wrong tax?

```gherkin
Scenario: Verify checkout order summary and price calculation
  When the user adds checkout products using test case "TC_CHECKOUT_002"
  And the user opens the shopping cart
  And the user proceeds to checkout
  And the user submits checkout information using test case "TC_CHECKOUT_002"
  Then the checkout order summary should match the expected details for "TC_CHECKOUT_002"
```

**Yes.** The test checks each product, quantity and price. It reads the displayed amounts as Python `Decimal` values, compares each amount with the expected data and independently checks the arithmetic.

| Subtotal | Tax | Expected total |
| ---: | ---: | ---: |
| $39.98 | $3.20 | **$43.18** |

[Feature](tests/ui/features/checkout.feature) → [Step definition](tests/ui/step_definitions/test_checkout_steps.py) → [CheckoutPage](tests/ui/pages/checkout_page.py) → [XPath locators](tests/ui/locators/checkout_locators.py) · [Expected values](tests/ui/test_data/checkout_data.json)

## Quick start

Use **Python 3.13** and Git. The commands below use Windows PowerShell. If you already have a checkout, start in its root directory and skip the clone.

```powershell
git clone https://github.com/dhanushkukki1995-dot/AI_QA_Automation_Framework.git
Set-Location AI_QA_Automation_Framework
```

<details>
<summary>Trying Build 3 before it merges into main?</summary>

Once the development branch is published, switch to it in your clone before continuing.

```powershell
git switch build-3/modular-framework
```

</details>

### Set up and discover the tests

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python -m pytest --collect-only -q
```

Expect **51 tests collected**. Discovery requires no browser download, API credentials or running model. [Pinned dependencies](requirements.txt) · [Pytest markers](pytest.ini)

### Watch the checkout test

Install Chromium and run the example above in a visible browser. This test uses the public SauceDemo application.

```powershell
python -m playwright install chromium
python -m pytest tests/ui/step_definitions/test_checkout_steps.py -k price_calculation --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headed --video off --keep-artifacts
```

## Run all three suites

Run each command separately from the repository root. Each suite uses its own application settings. The commands preserve previous logs, screenshots and videos.

### UI · Playwright

```powershell
python -m pytest tests/ui --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headless --video retain-on-failure -n 3 --keep-artifacts
```

[Login · 7](tests/ui/features/login.feature) · [Inventory · 3](tests/ui/features/inventory.feature) · [Cart · 3](tests/ui/features/cart.feature) · [Checkout · 3](tests/ui/features/checkout.feature) · [Logout · 1](tests/ui/features/logout.feature)

For Firefox or WebKit, install the matching Playwright browser and change `--browser`. Use `-n 0` to debug sequentially.

### API · Requests and JSON Schema

Copy the example only if you need a new local file. Set `DUMMYJSON_QA_USERNAME` and `DUMMYJSON_QA_PASSWORD` in `.env` before running authentication tests. Keep credentials out of Git.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

```powershell
python -m pytest tests/api --domain ecommerce --application dummyjson --environment qa -n 2 --keep-artifacts
```

[Authentication · 5](tests/api/features/ecommerce/dummyjson/auth.feature) · [Products · 11](tests/api/features/ecommerce/dummyjson/product.feature) · [Users · 12](tests/api/features/ecommerce/dummyjson/user.feature)

DummyJSON simulates writes. A successful create or update response does not guarantee a later GET will return that change.

### AI · Ollama and Llama 3.2

Start [Ollama](https://ollama.com/) locally. The [AI configuration](config/domains/ai.json) targets `http://localhost:11434`. Run sequentially so concurrent prompts do not compete for the same model.

```powershell
ollama pull llama3.2:3b
python -m pytest tests/ai --domain ai --application ollama --environment qa -n 0 --keep-artifacts
```

<details>
<summary><strong>What does a passing AI test actually prove?</strong></summary>

| Test | Assertion |
| --- | --- |
| TC_AI_001–003 | The reply contains the expected text, ignoring case. |
| TC_AI_004 | Python can parse the reply as JSON. The check does not verify the requested colours or array length. |
| TC_AI_005 | Ollama reports a generation duration above zero and at most 60 seconds. |
| TC_AI_006 | Each of three replies contains the expected answer. The wording may vary. |

These checks can catch regressions in specific prompts. A reply can contain the expected words and still be factually wrong.

[Prompts and thresholds](tests/ai/test_data/chatbot_data.json) · [Evaluator implementation](tests/ai/evaluators/response_evaluator.py)

</details>

## Inside the framework

Each suite keeps its features, steps, fixtures and test data together. Shared code handles configuration, logging, exception handling and reports.

```mermaid
flowchart LR
    A[Gherkin scenarios] --> B[pytest-bdd steps]
    B --> C[Page objects]
    B --> D[API services]
    B --> E[Ollama client]
    C --> F[Playwright assertions]
    D --> G[Response and schema checks]
    E --> H[LLM response checks]
    F --> I[HTML report]
    G --> I
    H --> I
```

| Task | Start here |
| --- | --- |
| Change a browser interaction | [Pages](tests/ui/pages/) · [Locators](tests/ui/locators/) · [BasePage](tests/ui/base/base_page.py) |
| Reuse a login or cart step | [Shared UI steps](tests/ui/conftest.py) · [UI step definitions](tests/ui/step_definitions/) |
| Trace an API request | [Steps](tests/api/step_definitions/ecommerce/dummyjson/) · [Services](tests/api/services/ecommerce/dummyjson/) · [Endpoints](tests/api/endpoints/ecommerce/dummyjson_endpoints.py) · [Schemas](tests/api/schemas/ecommerce/dummyjson/) |
| Change a model check | [AI steps](tests/ai/step_definitions/test_chatbot_steps.py) · [Client](tests/ai/clients/ollama_client.py) · [Evaluator](tests/ai/evaluators/response_evaluator.py) |
| Configure a run | [Domains](config/domains/) · [Shared fixtures](conftest.py) · [Data loader](core/utilities/test_data_manager.py) |
| Trace a failure | [Exception handling](core/exceptions/) · [Reporting hooks](hooks/reporting_hooks.py) · [HTML renderer](core/reporting/html_reporter.py) |

## Execution reports

Open the HTML path printed at the end of a run. Each invocation produces one report, even when multiple pytest-xdist workers run tests in parallel. Running all three commands produces three reports.

```text
reports/<domain>/<application>/<environment>/<execution_id>/execution_report.html
```

**Open the newest report** from PowerShell.

```powershell
$latest = Get-ChildItem reports -Recurse -Filter execution_report.html | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($latest) { Invoke-Item $latest.FullName }
```

Expand a failed scenario to review its steps and exception details. For UI failures, check the screenshot and retained video when available. Worker logs live under `logs/`. Review evidence for sensitive information before sharing.

> **Keep your evidence.** Without `--keep-artifacts`, the controller clears earlier logs, screenshots and videos before execution. Avoid running separate pytest sessions simultaneously in the same checkout.

## GitHub Actions

[Open the pipeline](https://github.com/dhanushkukki1995-dot/AI_QA_Automation_Framework/actions/workflows/automation.yml) · [Inspect the workflow](.github/workflows/automation.yml)

| Trigger | Suites after Ruff passes | Scenarios |
| --- | --- | ---: |
| Push to `main` or same-repository PR targeting `main` | UI + API | 45 |
| Fork PR targeting `main` | UI only | 17 |
| Manual run with AI enabled | UI + API + AI | **51** |
| Manual run with AI disabled | UI + API | 45 |

For a full run, go to **Actions → AI QA Automation Pipeline → Run workflow**. Select the branch, enable **Execute Ollama AI automation** and check the commit SHA. The Ubuntu runner starts its own Ollama service and downloads the model.

Configure the two DummyJSON variables as repository secrets for the API job. Fork PRs skip that job. Download the available `ui-execution-artifacts`, `api-execution-artifacts` and `ai-execution-artifacts` from the run summary within seven days.

<details>
<summary>Local quality checks and release history</summary>

Run the full local checks, then reproduce the narrower CI selection if needed.

```powershell
python -m ruff check . --no-cache
python -m ruff check . --select E9,F401,F811,F821,F841
```

| Build | Milestone | Recorded result |
| --- | --- | --- |
| 3 | Moved UI, API and AI into suite-specific folders with shared infrastructure | 51 local passes |
| 2 | Added inventory, cart, checkout and logout | 51 local passes |
| 1 | Introduced the hybrid pipeline and parallel execution | 41 passes in manual GitHub Actions run #4 |

</details>

---

**Dhanush Ramesh** · Senior QA Engineer · [GitHub](https://github.com/dhanushkukki1995-dot) · [Back to top](#ai-qa-automation-framework)
