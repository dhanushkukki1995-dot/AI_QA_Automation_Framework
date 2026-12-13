# AI QA Automation Framework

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
| Ollama | Local LLM execution |
| Llama 3.2 (3B) | AI model |
| JSON | Configuration and test data |
| JSON Schema | API response schema validation |
| Ruff | Code quality checks |
| Git | Version control |
| GitHub Actions | CI/CD integration — planned |
| VS Code | Development environment |

## 3. Applications Under Test

| Module | Application | Test Cases |
|---|---|---:|
| UI Automation | SauceDemo | 7 |
| API Automation | DummyJSON | 28 |
| AI Automation | Ollama | 6 |
| **Total** | | **41** |

All 41 test cases passed in the confirmed local regression before parallel execution changes. See Section 14 for subsequent validation status.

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
├── hooks/
├── step_definitions/
│   ├── ai/
│   ├── api/
│   └── ui/
├── test_data/
│   ├── ai/
│   ├── api/
│   └── ui/
├── tests/
├── ui/
│   ├── base/
│   ├── locators/
│   └── pages/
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

## 7. UI Automation

Application: https://www.saucedemo.com/

UI automation is implemented using Playwright and the Page Object Model.

Test coverage:

- Successful login.
- Unsuccessful login.
- Invalid credentials.
- Login field validation.

Supported browsers:

- Chromium
- Firefox
- WebKit

Total scenarios: 7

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

AI automation directly communicates with a locally running LLM using API requests.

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

The current implementation uses deterministic assertions for basic response validation. It does not claim comprehensive semantic accuracy or hallucination detection.

Total scenarios: 6

## 10. Prerequisites

- Python 3.13
- Git
- Visual Studio Code
- Ollama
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

Configure the required environment variables in the local `.env` file.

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
| UI | 3 | 7 |
| API | 2 | 28 |
| AI/LLM | Sequential | 6 |
| **Total** | | **41** |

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

The exact cause of the initial API timeouts remains unconfirmed. No timeout or automatic retry changes were introduced. Final combined regression confirmation after parallel execution changes is pending.

## 15. CI/CD Integration

GitHub Actions integration is planned to support automated test execution and report artifact publishing.

CI/CD configuration and execution instructions will be updated after successful implementation.

## 16. Future Enhancements

- GitHub Actions CI/CD integration.
- AI chatbot UI automation.
- Extended AI response evaluation.
- Prompt injection and security testing.
- Additional AI model support.
- Expanded application coverage.

## 17. Author

**Dhanush Ramesh**

Senior QA Engineer

Focus Areas: Software Quality Assurance, UI Automation, API Automation and AI/LLM Testing.
