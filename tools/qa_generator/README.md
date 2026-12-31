# QA Test Case Generator · Build 4 preview

Run from the framework root with your existing virtual environment active. The tool uses the Build 3 dependencies. The sample is fictional and does not call a model.

## Try the sample

```powershell
python -m tools.qa_generator --demo --open
```

Compare each scenario with the requirement. Check **Include** for cases you want, then click **Download selected .feature**. Refreshing resets your choices. Review the exported steps before wiring them into pytest-bdd.

## Generate with Ollama

Start Ollama on your computer and check that the model in config/domains/ai.json is installed. Use synthetic acceptance criteria without credentials or private customer data.

```powershell
ollama list
python -m tools.qa_generator --file tools/qa_generator/examples/login.txt --open
python -m tools.qa_generator --text "An empty cart disables checkout. Adding one product enables checkout." --open
```

Use --count 2 for two cases per category when the requirement supports that many. Default 1, maximum 3. State both valid and invalid behaviour. If the response is incomplete or duplicated, reduce the count or clarify the rule.

The tool uses the local QA endpoint, a JSON schema and the configured temperature. Every successful run creates a separate ignored folder in tools/qa_generator/drafts with review.html, draft.feature and cases.json. Open review.html manually if the browser does not open automatically. The JSON and HTML include the requirement. Downloads live outside this folder by default.

## What to check

1. Is each expected result explicitly supported by the acceptance criteria?
2. Do the steps describe a real user action and an observable result?
3. Are any cases redundant or missing? Edit the downloaded feature as needed.
4. Reuse existing step bindings or add thin steps that delegate to pages or services. Draft IDs are local to each run.

Generated scenarios are proposals. The generator checks structure and syntax. It does not verify business correctness, implement step definitions or execute tests.

## Offline verification

```powershell
python -m unittest tools.qa_generator.checks
python -m ruff check tools/qa_generator
python -m pytest --collect-only -q
```
