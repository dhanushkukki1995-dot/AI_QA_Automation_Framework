# AI QA Automation Framework

[![AI QA Automation Pipeline](https://github.com/dhanushkukki1995-dot/AI_QA_Automation_Framework/actions/workflows/automation.yml/badge.svg?branch=main)](https://github.com/dhanushkukki1995-dot/AI_QA_Automation_Framework/actions/workflows/automation.yml)

**Build 2 — target v1.1.0** | 51 scenarios | Local regression: 51 passed | Build 2 cloud verification pending

## 1. Project Overview

A scalable, modular and reusable hybrid automation framework designed to support UI, API and AI/LLM testing using Python and Behavior Driven Development (BDD).

The framework integrates traditional software testing and AI response validation into a unified automation solution with centralized configuration, external test data, exception handling, logging, parallel execution and HTML reporting.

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

All 51 Build 2 scenarios passed in local regression on 15 December 2026. Build 1 passed all 41 scenarios in GitHub Actions (pipeline #4). Build 2 cloud verification is pending. See Sections 14 and 15 for validation history.

## 4. Framework Architecture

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
├── .github/workflows/
│   └── automation.yml
├── .vscode/
├── ai/
│   ├── clients/
│   └── evaluators/
├── api/
│   ├── clients/
│   ├── endpoints/
│   ├── schemas/
│   ├── services/
│   └── validators/
├── config/
│   ├── domains/
│   └── settings/
├── core/
│   ├── exceptions/
│   ├── logging/
│   ├── reporting/
│   └── utilities/
├── features/
│   ├── ai/
│   ├── api/
│   └── ui/
│       ├── login.feature
│       ├── inventory.feature
│       ├── cart.feature
│       ├── checkout.feature
│       └── logout.feature
├── hooks/
├── step_definitions/
│   ├── ai/
│   ├── api/
│   └── ui/
│       ├── conftest.py
│       ├── test_login_steps.py
│       ├── test_inventory_steps.py
│       ├── test_cart_steps.py
│       ├── test_checkout_steps.py
│       └── test_logout_steps.py
├── test_data/
│   ├── ai/
│   ├── api/
│   └── ui/
│       ├── login_data.json
│       ├── inventory_data.json
│       ├── cart_data.json
│       ├── checkout_data.json
│       └── logout_data.json
├── ui/
│   ├── base/
│   ├── locators/
│   │   ├── login_locators.py
│   │   ├── inventory_locators.py
│   │   ├── cart_locators.py
│   │   └── checkout_locators.py
│   └── pages/
│       ├── login_page.py
│       ├── inventory_page.py
│       ├── cart_page.py
│       └── checkout_page.py
├── .env.example
├── .gitignore
├── conftest.py
├── pytest.ini
├── requirements.txt
└── README.md
```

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
Copy-Item .env.example .env
```

Configure `DUMMYJSON_QA_USERNAME` and `DUMMYJSON_QA_PASSWORD` in the local `.env` file.

Never commit credentials or secrets to version control.

## 12. Test Execution

### UI Automation — Headed Mode

```powershell
python -m pytest step_definitions/ui --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headed --video off
```

### UI Automation — Headless Mode

```powershell
python -m pytest step_definitions/ui --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headless --video off
```

### API Automation

```powershell
python -m pytest step_definitions/api --domain ecommerce --application dummyjson --environment qa --mode headless --video off
```

### AI Automation

```powershell
python -m pytest step_definitions/ai --domain ai --application ollama --environment qa --mode headless --video off
```

### Test Collection

```powershell
python -m pytest --collect-only -q
```

### Code Quality Validation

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
python -m pytest step_definitions/ui --domain ecommerce --application saucedemo --environment qa --browser chromium --mode headless --video retain-on-failure -n 3
```

**API — Parallel execution**

```powershell
python -m pytest step_definitions/api --domain ecommerce --application dummyjson --environment qa --mode headless --video off -n 2 --keep-artifacts
```

**AI/LLM — Sequential execution**

```powershell
python -m pytest step_definitions/ai --domain ai --application ollama --environment qa --mode headless --video off -n 0 --keep-artifacts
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

### Known Limitations

- Public API response times may vary with network and service availability.
- Unexpected worker termination may result in incomplete report records.
- Simultaneous independent pytest sessions sharing artifact directories are not supported.
- AI/LLM sequential execution is recommended for local resource management.
- No controlled sequential-versus-parallel performance benchmark has been completed.

## 14. Local Regression Results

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
    A[Push / Pull request / Manual trigger] --> B[Code quality validation]
    B --> C[UI: Chromium, 3 workers]
    B --> D[API: DummyJSON, 2 workers]
    B --> E[AI: Ollama, sequential, manual only]
    C --> F[UI artifacts]
    D --> G[API artifacts]
    E --> H[AI artifacts]
```

Each job checks out the repository, configures Python and installs the pinned direct dependencies. Ruff must pass before the automation jobs start. Jobs run in independent runner environments and can execute concurrently.

### Triggers

| Trigger | Ruff | UI | API | AI |
|---|---|---|---|---|
| Push to main | Yes | Yes | Yes | No |
| Same-repository pull request to main | Yes | Yes | Yes | No |
| Fork pull request to main | Yes | Yes | No | No |
| Manual, run_ai enabled | Yes | Yes | Yes | Yes |
| Manual, run_ai disabled | Yes | Yes | Yes | No |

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
| UI | Chromium headless, 3 workers, retain failure video | 15 minutes |
| API | Requests, 2 workers | 15 minutes |
| AI | Ollama, sequential | 30 minutes |

The UI job installs Chromium and its Linux dependencies. The API job uses repository secrets. The AI job installs Ollama, starts and checks its local HTTP service, pulls `llama3.2:3b`, verifies the model and runs six AI scenarios. The endpoint is local to the runner (`http://localhost:11434`), not the developer's machine. No paid LLM API key is required. The installer and model tag are not immutable version locks.

### Manual Full Regression

1. Open the repository's Actions tab.
2. Select **AI QA Automation Pipeline**.
3. Click **Run workflow** and select `main`.
4. Enable **Execute Ollama AI automation** (`run_ai`).
5. Run the workflow and inspect each job's test output.

### CI Reports and Artifacts

| Artifact package | Contents |
|---|---|
| ui-execution-artifacts | HTML report, logs and available screenshots/videos |
| api-execution-artifacts | HTML report and logs |
| ai-execution-artifacts | HTML report and logs |

Artifact upload is attempted even after test failures. Retention is seven days. Open the workflow run's Summary, download the ZIP packages, extract them and open `execution_report.html` in a browser. Failure screenshots and videos may be absent when all tests pass. Worker-specific logs and consolidated BDD reports were verified in the final cloud run.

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

### Build 1 Release Status

Target release: `v1.0.0` — hybrid UI, API and AI automation with parallel execution and GitHub Actions CI/CD. Final cloud regression and artifact verification are complete. Release publication has not been confirmed.

### Build 2 Release Status

Target release: `v1.1.0` — expanded SauceDemo coverage for inventory, cart, checkout and logout. All 51 local scenarios passed. GitHub Actions verification and release publication are pending. Repository visibility has not been confirmed; badge and run details may require authorized access.

## 16. Future Enhancements

- AI chatbot UI automation.
- Extended AI response evaluation.
- Prompt injection and security testing.
- Additional AI model support.
- Further application and end-to-end workflow coverage.

## 17. Author

**Dhanush Ramesh**

Senior QA Engineer
