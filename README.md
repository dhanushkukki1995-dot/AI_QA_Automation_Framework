![Build 3 local regression with 51 of 51 scenarios passing](docs/assets/qa-overview.png)

# AI QA Automation Framework

[![AI QA Automation Pipeline](https://github.com/dhanushkukki1995-dot/AI_QA_Automation_Framework/actions/workflows/automation.yml/badge.svg?branch=main)](https://github.com/dhanushkukki1995-dot/AI_QA_Automation_Framework/actions/workflows/automation.yml)

**Build 4 · QAForge AI** | [Design scenarios](#qaforge-ai) · [Review a generated feature](tools/qa_studio/examples/acceptance/business_score.feature)

The banner records the Build 3 local regression. Build 4 adds test design tools alongside the 51 existing automation scenarios.

[Architecture](#4-framework-architecture) · [Installation](#11-installation-and-setup) · [Run tests](#12-test-execution) · [Reports](#13-execution-reporting) · [Regression results](#14-local-regression-results) · [GitHub Actions](#15-cicd-integration)

| Explore a suite | Start with a real test | Follow the implementation |
| --- | --- | --- |
| **[UI · 17 scenarios](tests/ui/)** | [Check the checkout total](tests/ui/features/checkout.feature) | [Checkout page](tests/ui/pages/checkout_page.py) |
| **[API · 28 scenarios](tests/api/)** | [Reject an unauthenticated request](tests/api/features/ecommerce/dummyjson/auth.feature) | [Authentication service](tests/api/services/ecommerce/dummyjson/auth_service.py) |
| **[AI · 6 scenarios](tests/ai/)** | [Check a chatbot response](tests/ai/features/chatbot.feature) | [Response evaluator](tests/ai/evaluators/response_evaluator.py) |

## 1. Project Overview

A scalable, modular and reusable hybrid automation framework designed to support UI, API and AI/LLM testing using Python and Behavior Driven Development (BDD).

The framework integrates traditional software testing and AI response validation into a unified automation solution with centralized configuration, external test data, exception handling, logging, parallel execution and HTML reporting.

## QAForge AI

QAForge helps a tester turn a requirement into reviewable scenarios. The [AI regression suite](#9-ai--llm-automation) has a separate job. It tests chatbot responses against expectations.

![QAForge AI cart review showing three selected quantities in one Gherkin Scenario Outline](docs/assets/qaforge-cart.png)

The [cart requirement](tools/qa_studio/examples/acceptance/cart_automatic.txt) accepts quantities from 1 to 10. The preview shows three positive cases in a single outline. Each row can be reviewed and selected separately.

### Try a scoring rule

An exam awards four marks for a correct answer and deducts one for an incorrect answer. With eight correct answers and two incorrect answers, the expected score is **30**. Change the input counts and the same rule supplies the next two expected results.

[View the input](tools/qa_studio/examples/acceptance/business_score.txt) · [Inspect the generated feature](tools/qa_studio/examples/acceptance/business_score.feature) · [Explore all examples](tools/qa_studio/examples/acceptance)

### Start the studio

From the repository root, activate the virtual environment described in [Installation](#11-installation-and-setup). Install the dependencies and start the studio.

```powershell
python -m pip install -r requirements.txt -r tools/qa_studio/requirements.txt
python -m tools.qa_studio
```

Open [QAForge on localhost](http://127.0.0.1:8765). This formula example runs locally in Python. For model-generated drafts, start Ollama and run `ollama pull qwen3:1.7b`. The [studio guide](tools/qa_studio/README.md) covers Llama, model comparison and cache settings.

1. Paste the four lines below into **Requirement**.
2. Select **Positive** only, set the target to **3**, and generate.
3. Review the outline and its three example rows. Select all three cases and download the Gherkin file.

```text
Formula: score = correct answers * 4 - incorrect answers * 1
Example: correct answers = 8; incorrect answers = 2
Example: correct answers = 6; incorrect answers = 4
Example: correct answers = 4; incorrect answers = 6
```

<details>
<summary>See the scoring example in QAForge AI and compare the exported outline</summary>

![QAForge AI in dark mode showing a calculated score of 30 for eight correct and two incorrect answers](docs/assets/qaforge-score.png)

Both screenshots show runs that used local Python rules. The header identifies the configured model, and the results bar shows zero model calls.

```gherkin
Feature: Score calculation

  # Evidence: Formula: score = correct answers * 4 - incorrect answers * 1
  @positive
  Scenario Outline: Calculate score with correct answers = <correct_answers>, incorrect answers = <incorrect_answers>
    Given the score calculation is available
    When the user calculates the score with correct answers = <correct_answers>, incorrect answers = <incorrect_answers>
    Then the score should be <score>
    And the calculation is (<correct_answers>) * 4 - (<incorrect_answers>) * 1 = <score>

    Examples:
      | correct_answers | incorrect_answers | score |
      | 8               | 2                 | 30    |
      | 6               | 4                 | 20    |
      | 4               | 6                 | 10    |
```

</details>

### How a requirement becomes a test

```mermaid
flowchart TD
    A["Paste text or upload PDF, DOCX or TXT"] --> B["Choose categories and target"]
    B --> C{"Complete cache match?"}
    C -->|Yes| G["Review and edit scenarios"]
    C -->|No| D["Extract rules and examples"]
    D --> E["Python calculations and supported rules"]
    D --> F["Local Ollama for remaining cases"]
    E --> V["Check steps, duplicates and supported calculations"]
    F --> V
    V --> G
    G --> H["Select cases and preview Gherkin"]
    H --> I["Download Gherkin, Excel, CSV or JSON"]
```

Choose positive, negative, boundary or edge coverage, with up to three cases per category. A target is a request for distinct cases. Review any shortfall and confirm assumptions against the requirement. Compatible rows can share one Scenario Outline. Each Examples row represents one case.

**Before automation**, match the exported steps to existing pytest-bdd definitions or implement the missing steps. Download edits before leaving. Local history stores the original drafts. Use sample data without credentials or personal information.

### Check the generator

```powershell
python -m unittest discover -s tools/qa_generator -t . -p "*checks.py"
python -m unittest discover -s tools/qa_studio -t . -p "*checks.py"
python -m tools.qa_studio.acceptance
```

| Build 4 check | Recorded result | Scope |
| --- | ---: | --- |
| Generator unit tests | 13 passed | Command-line generator and wording |
| Studio unit tests | 66 passed | Studio behaviour, including simulated model responses |
| Offline acceptance | 75 examples across 9 inputs | Generation and export checks |

Run `python -m tools.qa_studio.acceptance --live` with Ollama available to evaluate real model responses. Review the generated features under `reports/qaforge/`. Run the [51 framework scenarios](#12-test-execution) separately.

## 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Playwright | UI automation |
| Requests | API automation |
| Pytest | Test execution |
| Pytest-BDD | Behavior Driven Development |
| pytest-xdist | Parallel execution |
| Gherkin | Feature and scenario definition |
| Ollama | Local and CI runner LLM execution |
| Llama 3.2 (3B) | AI model |
| JSON | Configuration and test data |
| JSON Schema | API response schema validation |
| Ruff | Code quality checks |
| Git | Version control |
| GitHub Actions | Automated CI/CD and artifact publishing |
| VS Code | Development environment |

## 3. Applications Under Test

| Module | Application | Test Cases |
|---|---|---:|
| UI Automation | SauceDemo | 17 |
| API Automation | DummyJSON | 28 |
| AI Automation | Ollama | 6 |
| **Total** | | **51** |

```mermaid
pie showData
    title How the 51 scenarios are distributed
    "API" : 28
    "UI" : 17
    "AI and LLM" : 6
```

Build 3 groups each suite under `tests/`. For a first run, follow [Setup](#11-installation-and-setup) and [Test execution](#12-test-execution). See [CI/CD](#15-cicd-integration) for the manual Ollama run.

## 4. Framework Architecture

Each Gherkin step calls a Python method. Follow one column to see where the test interacts with the application and where the result goes.

```mermaid
flowchart TB
    A["Gherkin features"] --> B["pytest-bdd step definitions"]
    C["JSON test data"] --> B
    B --> U["UI · Page objects"]
    B --> P["API · Services"]
    B --> L["AI · Ollama client"]
    U --> V["Playwright and XPath"]
    P --> Q["Requests and endpoints"]
    L --> M["Llama 3.2 via Ollama"]
    V --> W["Browser assertions"]
    Q --> R["Response and schema checks"]
    M --> N["Response evaluator"]
    W --> H["Pytest reporting hooks"]
    R --> H
    N --> H
    H --> I["HTML execution report"]
    classDef ui fill:#d9faf2,stroke:#139879,color:#103d36
    classDef api fill:#deeeff,stroke:#4488d4,color:#163960
    classDef ai fill:#ece5ff,stroke:#8e6bd5,color:#412871
    class U,V,W ui
    class P,Q,R api
    class L,M,N ai
```

### UI Automation Flow

Feature File → Step Definition → Page Method → Locator → Application

### API Automation Flow

Feature File → Step Definition → Service Method → API Client → API Endpoint

### AI Automation Flow

Feature File → Step Definition → Ollama Client → LLM Response → Response Evaluator

All automation modules use centralized configuration, external test data, logging, exception handling and execution reporting.

## 5. Project Structure

```text
AI_QA_Automation_Framework/
├── tests/
│   ├── ui/    (features, step_definitions, pages, locators, base, test_data)
│   ├── api/   (features, step_definitions, services, clients, endpoints, schemas, validators, test_data)
│   └── ai/    (features, step_definitions, clients, evaluators, test_data)
├── tools/
│   ├── qa_generator/  (command-line generator and shared fields)
│   └── qa_studio/     (QAForge AI, examples, checks and web interface)
├── config/    (domains, settings)
├── core/      (exceptions, logging, reporting, utilities)
├── hooks/
├── .github/workflows/
├── .vscode/
├── conftest.py
├── pytest.ini
└── requirements.txt
```

Each suite owns its conftest.py. UI shares login and cart steps there. Root fixtures manage browser and HTTP sessions, logging and reports. Ollama reuses the API suite's HTTP client.

Start at `tests/ui/features/login.feature`. Follow a step to `tests/ui/step_definitions/test_login_steps.py`, then follow LoginPage to LoginLocators. The logical data path `ui/login_data.json` resolves to `tests/ui/test_data/login_data.json`. API files keep their ecommerce/dummyjson subfolders.

Run each suite separately with its own application settings (section 12). A single collection command can discover all suites.

## 6. Key Framework Features

- Hybrid UI, API and AI automation.
- Behavior Driven Development using Gherkin.
- Page Object Model for UI automation.
- Reusable API service and client layers.
- Reusable AI client and response evaluator.
- Centralized environment configuration.
- External JSON-based test data.
- Thin BDD step definitions.
- Cross-browser execution support.
- Headed and headless UI execution.
- API authentication and schema validation.
- Centralized exception handling.
- Secure environment variable management.
- Execution logging.
- Custom HTML execution reports.
- Screenshot capture on UI failures.
- Configurable UI video recording.
- IDE navigation across framework layers.
- Modular and extensible architecture.
- Configurable parallel execution using pytest-xdist.
- Independent browser instances and per-test browser contexts and API clients.
- Worker-specific execution logs.
- Consolidated HTML reporting across parallel workers.
- Parallel-safe screenshot and video capture.
- Controller-managed artifact cleanup.
- Sequential and parallel execution support.
- GitHub-hosted CI/CD with independent UI, API and AI jobs.
- Secure CI credential injection and downloadable execution artifacts.

## 7. UI Automation

Application: https://www.saucedemo.com/

UI automation is implemented using Playwright and the Page Object Model.

| UI Module | Test Cases | Coverage |
|---|---:|---|
| Login | 7 | Successful login, invalid credentials, missing fields and locked user |
| Inventory | 3 | Product listing, product details and price sorting |
| Cart | 3 | Single product, multiple products and product removal |
| Checkout | 3 | Required field validation, order summary and order completion |
| Logout | 1 | Successful logout |
| **Total** | **17** | |

UI scenarios use reusable page methods, dedicated XPath locators, shared BDD steps and external JSON test data.

Supported browsers:

- Chromium
- Firefox
- WebKit

Total scenarios: 17

### Trace a checkout failure

Suppose a checkout page shows the right total but the wrong tax. The test checks every displayed amount against [TC_CHECKOUT_002](tests/ui/test_data/checkout_data.json) and also verifies that the subtotal plus tax equals the total. A matching final amount alone cannot pass the test.

| Backpack | Bike light | Subtotal | Tax | Expected total |
| ---: | ---: | ---: | ---: | ---: |
| $29.99 | $9.99 | $39.98 | $3.20 | **$43.18** |

[Feature](tests/ui/features/checkout.feature) → [Step definition](tests/ui/step_definitions/test_checkout_steps.py) → [Page method](tests/ui/pages/checkout_page.py) → [XPath locators](tests/ui/locators/checkout_locators.py)

After setup, watch this single scenario in Chromium.

```powershell
python -m pytest tests/ui/step_definitions/test_checkout_steps.py -k price_calculation --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headed --video off --keep-artifacts
```

## 8. API Automation

Application: https://dummyjson.com/

API automation is implemented using Python Requests with reusable service classes, endpoint constants and response validators.

| API Module | Test Cases |
|---|---:|
| Authentication | 5 |
| Products | 11 |
| Users | 12 |
| **Total** | **28** |

Test coverage includes:

- GET, POST, PUT, PATCH and DELETE operations.
- Authentication and token refresh.
- Positive and negative scenarios.
- HTTP status code validation.
- JSON response validation.
- JSON schema validation.
- Pagination, filtering and search.
- Response time validation.

DummyJSON simulates write operations without permanently modifying its underlying data.

### Follow a product request

```mermaid
sequenceDiagram
    participant Step as BDD step
    participant Service as ProductService
    participant Client as BaseAPIClient
    participant API as DummyJSON
    participant Check as ResponseValidator
    Step->>Service: Retrieve product by ID
    Service->>Client: GET product endpoint
    Client->>API: HTTP request
    API-->>Client: Status code and JSON
    Client-->>Service: Response
    Service-->>Step: Response
    Step->>Service: Validate against test data
    Service->>Check: Check status, fields and configured schema
    Check-->>Service: Return or raise a validation error
```

[Product steps](tests/api/step_definitions/ecommerce/dummyjson/test_product_steps.py) · [Service](tests/api/services/ecommerce/dummyjson/product_service.py) · [Endpoints](tests/api/endpoints/ecommerce/dummyjson_endpoints.py) · [Product schema](tests/api/schemas/ecommerce/dummyjson/product_schema.json)

## 9. AI / LLM Automation

Application: Ollama

Model: llama3.2:3b

Endpoint: http://localhost:11434/api/generate

AI automation directly communicates with Ollama using API requests. Ollama runs on the local machine for local execution and on the GitHub-hosted runner for CI execution.

| Test Case | Validation |
|---|---|
| TC_AI_001 | Factual accuracy |
| TC_AI_002 | Mathematical accuracy |
| TC_AI_003 | False assumption handling |
| TC_AI_004 | JSON response format |
| TC_AI_005 | Response performance |
| TC_AI_006 | Response consistency |

### Example BDD Scenario

```gherkin
Scenario Outline: Verify AI response accuracy
  Given AI test data "<test_case_id>"
  When the user submits a prompt to the AI chatbot
  Then the AI response should contain the expected answer

  Examples:
    | test_case_id |
    | TC_AI_001    |
```

### Example AI Validation

| Parameter | Value |
|---|---|
| Prompt | What is the capital of India? |
| Expected Answer | New Delhi |
| Validation | Expected content is present in the AI response |

The current implementation uses deterministic assertions for basic response validation. JSON validation checks syntax, consistency checks expected content across responses, and the performance scenario uses a 60-second threshold. Model responses themselves are not guaranteed deterministic. The framework does not claim comprehensive semantic accuracy or hallucination detection.

Total scenarios: 6

### How to interpret the AI results

| Example | What passes | What still needs review |
| --- | --- | --- |
| Expected answer | The reply contains the expected text, ignoring case. | A longer reply could contradict that text. |
| JSON output | Python can parse the reply as JSON. | The prompt requests three colours. The check does not enforce the count or colour names. |
| Consistency | Each of three replies contains the expected answer. | Wording may vary across runs. |
| Performance | Ollama reports a positive duration of at most 60 seconds. | This measures model-reported duration for one prompt, not load capacity. |

[Prompts and thresholds](tests/ai/test_data/chatbot_data.json) · [Steps](tests/ai/step_definitions/test_chatbot_steps.py) · [Ollama client](tests/ai/clients/ollama_client.py) · [Evaluation rules](tests/ai/evaluators/response_evaluator.py)

## 10. Prerequisites

- Python 3.13
- Git
- Visual Studio Code
- Ollama (for local AI execution; installed automatically in CI)
- Internet connectivity for public UI and API applications

## 11. Installation and Setup

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install project dependencies:

```powershell
python -m pip install -r requirements.txt
python -m pip check
```

### Pinned Direct Dependencies

| Package | Version |
|---|---|
| pytest | 9.2.0 |
| pytest-bdd | 9.0.1 |
| pytest-xdist | 3.9.0 |
| playwright | 1.65.3 |
| requests | 2.34.2 |
| jsonschema | 4.26.0 |
| pytest-html | 4.2.0 |
| python-dotenv | 1.2.4 |
| ruff | 0.17.7 |

Direct dependencies are pinned in `requirements.txt`; transitive dependencies are not individually locked. The installed environment passed `pip check`.

Install Playwright browsers:

```powershell
python -m playwright install
```

Download the Ollama model:

```powershell
ollama pull llama3.2:3b
```

Ensure Ollama is running before executing AI tests.

Create the local environment configuration (if `.env` does not already exist):

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Configure `DUMMYJSON_QA_USERNAME` and `DUMMYJSON_QA_PASSWORD` in the local `.env` file.

Never commit credentials or secrets to version control.

## 12. Test Execution

### UI Automation — Headed Mode

```powershell
python -m pytest tests/ui --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headed --video off
```

### UI Automation — Headless Mode

```powershell
python -m pytest tests/ui --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headless --video off
```

### API Automation

```powershell
python -m pytest tests/api --domain ecommerce --application dummyjson --environment qa --mode headless --video off
```

### AI Automation

```powershell
python -m pytest tests/ai --domain ai --application ollama --environment qa --mode headless --video off
```

### Test Collection

```powershell
python -m pytest --collect-only -q
```

### Code Quality Validation

Run the full local check without creating a cache.

```powershell
python -m ruff check . --no-cache
```

To reproduce the narrower GitHub Actions check, run the following command.

```powershell
python -m ruff check . --select E9,F401,F811,F821,F841
```

### Parallel Test Execution

Sequential execution remains the default. Use `-n` to specify the number of pytest-xdist workers; `-n 0` explicitly selects sequential execution.

| Automation Type | Recommended Workers | Test Scenarios |
|---|---:|---:|
| UI | 3 | 17 |
| API | 2 | 28 |
| AI/LLM | Sequential | 6 |
| **Total** | | **51** |

Run the following commands separately, in order, to execute the full regression while preserving artifacts between modules.

**UI — Parallel execution**

```powershell
python -m pytest tests/ui --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headless --video retain-on-failure -n 3
```

**API — Parallel execution**

```powershell
python -m pytest tests/api --domain ecommerce --application dummyjson --environment qa --mode headless --video off -n 2 --keep-artifacts
```

**AI/LLM — Sequential execution**

```powershell
python -m pytest tests/ai --domain ai --application ollama --environment qa --mode headless --video off -n 0 --keep-artifacts
```

Worker counts are recommendations, not hardcoded restrictions. AI tests run sequentially to minimize local model resource contention.

## 13. Execution Reporting

The framework generates custom HTML execution reports containing:

- Execution summary.
- Passed and failed scenarios.
- BDD scenario and step details.
- Execution duration.
- Exception and failure information.
- UI failure screenshots.
- UI video evidence when enabled.

Report directory structure:

```text
reports/
└── domain/
    └── application/
        └── environment/
            └── execution_id/
                └── execution_report.html
```

### Parallel Reporting and Logging

Workers maintain independent execution records and transfer them to the pytest controller at session completion. The controller merges the records and generates one consolidated HTML report per invocation.

Worker-specific log files are stored under `logs/<domain>/<application>/<environment>/` with filenames such as `execution_gw0_<timestamp>_<uuid>.log`. Sequential execution uses the worker identifier `main`.

The controller clears previous screenshots, videos and logs before execution by default. Workers skip cleanup. Use `--keep-artifacts` to preserve previous evidence.

### How parallel results become one report

```mermaid
flowchart LR
    A["UI run · 17 scenarios"] --> B["Worker gw0"]
    A --> C["Worker gw1"]
    A --> D["Worker gw2"]
    B --> E["Pytest controller"]
    C --> E
    D --> E
    E --> F["One UI report"]
```

Each suite command creates its own report. Running UI, API and AI separately produces three reports. To open the most recent one in PowerShell, run the following from the project root.

```powershell
$latest = Get-ChildItem reports -Recurse -Filter execution_report.html | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if ($latest) { Invoke-Item $latest.FullName }
```

### Known Limitations

- Public API response times may vary with network and service availability.
- Unexpected worker termination may result in incomplete report records.
- Simultaneous independent pytest sessions sharing artifact directories are not supported.
- AI/LLM sequential execution is recommended for local resource management.
- No controlled sequential-versus-parallel performance benchmark has been completed.

## 14. Local Regression Results

### Build 3 local regression

| Suite | Application | Passed | Failed |
|---|---|---:|---:|
| UI | SauceDemo | 17 | 0 |
| API | DummyJSON | 28 | 0 |
| AI/LLM | Ollama | 6 | 0 |
| **Total** | | **51** | **0** |

The local run covers all three suites after the folder migration and cleanup. The workflow badge at the top tracks `main`. Check the branch run separately before merging.

### Build 2 — Final Local Regression (15 December 2026)

| Module | Workers | Total | Passed | Failed | Duration |
|---|---:|---:|---:|---:|---:|
| UI Automation | 3 | 17 | 17 | 0 | 14.31 s |
| API Automation | 2 | 28 | 28 | 0 | 11.17 s |
| AI/LLM Automation | Sequential | 6 | 6 | 0 | 23.50 s |
| **Total** | | **51** | **51** | **0** | **48.98 s** |

**Pass rate: 100%.** No errors or skipped scenarios were reported. UI ran in Chromium headed mode with failure video retention; API and AI ran headless with video disabled. Durations are the sum of three separately reported executions, not a single wall-clock measurement. Results were verified from the local HTML reports.

### Build 1 — Historical Local Validation

### Confirmed Baseline Before Parallel Execution Changes

| Module | Total | Passed | Failed |
|---|---:|---:|---:|
| UI Automation | 7 | 7 | 0 |
| API Automation | 28 | 28 | 0 |
| AI Automation | 6 | 6 | 0 |
| **Total** | **41** | **41** | **0** |

**Baseline Pass Rate: 100%**

### Parallel Execution Validation

| Module | Workers | Result |
|---|---:|---|
| UI Automation | 3 | 7/7 passed in 7.79 seconds (headed, video off) |
| API Automation | 3 | 26/28 passed; two HTTPS timeouts |
| API Automation (rerun) | 2 | 28/28 passed, confirmed by user |
| Parallel failure evidence | 3 | Temporary validation completed, confirmed by user |

The exact cause of the initial API timeouts remains unconfirmed. No timeout or automatic retry changes were introduced. The final post-parallel local combined regression was not separately confirmed; the complete cloud regression subsequently passed (Section 15).

## 15. CI/CD Integration

GitHub Actions executes the framework on GitHub-hosted Ubuntu runners using Python 3.13. The workflow is defined in `.github/workflows/automation.yml`. No self-hosted runner or running local laptop is required.

### Workflow Architecture

```mermaid
flowchart TD
    A["Push to main, PR to main or manual run"] --> B[Code quality validation]
    B --> Q["QAForge · unit and offline acceptance checks"]
    Q --> R["Example exports and summary"]
    B --> C["UI · Chromium · 3 workers"]
    B -->|Except fork PRs| D["API · DummyJSON · 2 workers"]
    B -->|Manual with run_ai enabled| E["AI · Ollama · sequential"]
    C --> F[UI artifacts]
    D --> G[API artifacts]
    E --> H[AI artifacts]
```

Each job installs the root requirements. The QAForge job also installs the studio dependencies. Ruff must pass before the automation jobs start. Jobs run in independent runner environments and can execute concurrently.

### Triggers

| Trigger | Ruff | UI | API | AI | QAForge |
|---|---|---|---|---|---|
| Push to main | Yes | Yes | Yes | No | Yes |
| Same-repository pull request to main | Yes | Yes | Yes | No | Yes |
| Fork pull request to main | Yes | Yes | No | No | Yes |
| Manual, run_ai enabled | Yes | Yes | Yes | Yes | Yes |
| Manual, run_ai disabled | Yes | Yes | Yes | No | Yes |

QAForge runs unit tests and nine offline acceptance examples without repository secrets or model downloads. The manual AI job exercises the six chatbot scenarios. To check real-model generation in QAForge, run `python -m tools.qa_studio.acceptance --live` separately.

AI is manual initially to limit repeated model installation and runner usage. GitHub-hosted execution in a private repository consumes the account's Actions allowance.

### Action Versions and Runtime

| Action | Version |
|---|---|
| actions/checkout | v5 |
| actions/setup-python | v6 |
| actions/upload-artifact | v6 |

These upgraded actions support Node.js 24. The workflow uses major-version references, not immutable commit SHA pins.

### Secure Credential Configuration

In the repository, navigate to **Settings → Secrets and variables → Actions → New repository secret** and configure:

| Secret name | Purpose |
|---|---|
| DUMMYJSON_QA_USERNAME | DummyJSON authentication username |
| DUMMYJSON_QA_PASSWORD | DummyJSON authentication password |

Credentials are injected only into the API test execution step. The API job is skipped for fork pull requests. Workflow token permissions are restricted to `contents: read`. Do not commit `.env` or print credentials in logs. Only trusted contributors should be permitted to modify workflows that access secrets.

### Job Execution Strategy

| Job | Execution | Timeout |
|---|---|---:|
| Code quality | Ruff selected checks | 10 minutes |
| QAForge | Generator and studio unit tests, offline acceptance | 15 minutes |
| UI | Chromium headless, 3 workers, retain failure video | 15 minutes |
| API | Requests, 2 workers | 15 minutes |
| AI | Ollama, sequential | 30 minutes |

The UI job installs Chromium and its Linux dependencies. The API job uses repository secrets. The AI job installs Ollama, starts and checks its local HTTP service, pulls `llama3.2:3b`, verifies the model and runs six AI scenarios. The endpoint is local to the runner (`http://localhost:11434`), not the developer's machine. No paid LLM API key is required. The installer and model tag are not immutable version locks.

### Manual Full Regression

1. Open the repository's Actions tab.
2. Select **AI QA Automation Pipeline**.
3. Click **Run workflow** and select the branch you want to verify.
4. Enable **Execute Ollama AI automation** (`run_ai`).
5. Run the workflow and inspect each job's test output.

### CI Reports and Artifacts

| Artifact package | Contents |
|---|---|
| qaforge-acceptance | Requirements, Gherkin, JSON, CSV, Excel and summary.txt |
| ui-execution-artifacts | HTML report, logs and available screenshots/videos |
| api-execution-artifacts | HTML report and logs |
| ai-execution-artifacts | HTML report and logs |

Artifact upload is attempted even after test failures. Retention is seven days. Open the workflow run's Summary, download the ZIP packages, extract them and open `execution_report.html` for each regression suite. For QAForge, start with `summary.txt`. Failure screenshots and videos may be absent when all tests pass. Build 1 pipeline #4 verified worker logs and consolidated BDD reports.

### Verify Build 4 before merging

1. Open a pull request from `build-4/ai-test-case-generator` into `main` in this repository. Check the QAForge job and its acceptance summary alongside the 17 UI and 28 API scenarios. The AI job is skipped on pull requests.
2. Under **Actions → AI QA Automation Pipeline → Run workflow**, select the development branch and enable **Execute Ollama AI automation**.
3. Check the commit SHA and confirm all 51 scenarios pass in the manual run. Download the UI, API and AI artifacts and inspect each HTML report before merging.

### Verified Build 1 CI/CD Results

| Pipeline | Trigger | Result |
|---|---|---|
| #1 | Push | UI 7/7 and API 28/28 passed; AI intentionally skipped |
| #2 | Manual | All 41 passed; Node.js 20 deprecation warnings |
| #3 | Push | Code quality, UI and API jobs succeeded after action upgrades; AI skipped |
| #4 | Manual | All 41 passed; zero warnings; three artifact packages verified |

Build 1 final cloud regression (pipeline #4):

| Module | Total | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| UI | 7 | 7 | 0 | 0 |
| API | 28 | 28 | 0 | 0 |
| AI/LLM | 6 | 6 | 0 | 0 |
| **Total** | **41** | **41** | **0** | **0** |

**Pass rate: 100%. Warnings: 0.** Results and artifact contents were confirmed by the project owner. This is a verified run, not a guarantee of future public-service availability or model behavior. Pull-request triggers are configured but have not been separately demonstrated in the recorded runs.

## 16. Future Enhancements

- AI chatbot UI automation.
- Extended AI response evaluation.
- Prompt injection and security testing.
- Additional AI model support.
- Further application and end-to-end workflow coverage.

## 17. Author

**Dhanush Ramesh**

Senior QA Engineer

[GitHub profile](https://github.com/dhanushkukki1995-dot) · [Back to top](#ai-qa-automation-framework)
