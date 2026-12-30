"""Collect BDD steps and merge worker results into one HTML report."""
import base64
from pathlib import Path
from time import perf_counter

import pytest

from core.reporting.html_reporter import HTMLReporter
from core.reporting.report_manager import ReportManager


# Initialize execution reporting
@pytest.hookimpl(tryfirst=True)
def pytest_configure(config):
    if config.getoption("collectonly"): return
    settings = {key: config.getoption("--" + key) for key in ("domain", "application", "environment", "browser", "mode")}
    if hasattr(config.option, "htmlpath"): config.option.htmlpath = None
    config.framework_report_settings = settings
    config.framework_report_records = {}
    config.framework_report_collection_errors = 0
    config.framework_report_start = perf_counter()

    # Only the controller creates report paths
    if not hasattr(config, "workerinput"):
        config.framework_report_paths = ReportManager.create_report_paths(settings)


def pytest_bdd_before_scenario(request, feature, scenario):
    item = request.node
    item.framework_feature_name = feature.name
    item.framework_scenario_name = scenario.name
    item.framework_steps = []
    item.framework_planned_steps = len(scenario.steps)


def pytest_bdd_before_step(request, feature, scenario, step, step_func):
    request.node.framework_steps.append(
        {"keyword": step.keyword, "name": step.name, "status": "RUNNING", "start": perf_counter(), "duration": None}
    )


def _finish_step(item, status):
    steps = getattr(item, "framework_steps", [])
    if steps and steps[-1]["status"] == "RUNNING":
        steps[-1].update(status=status, duration=perf_counter() - steps[-1]["start"])


def pytest_bdd_after_step(request, feature, scenario, step, step_func, step_func_args):
    _finish_step(request.node, "PASSED")


def pytest_bdd_step_error(request, feature, scenario, step, step_func, step_func_args, exception):
    _finish_step(request.node, "FAILED")


def pytest_bdd_step_func_lookup_error(request, feature, scenario, step, exception):
    request.node.framework_steps.append(
        {"keyword": step.keyword, "name": step.name, "status": "UNDEFINED", "duration": None}
    )


def _category(item):
    markers = {m.name.lower() for m in item.iter_markers()}
    path = "/" + item.nodeid.replace("\\", "/").lower()
    for name, keys in [("UI", ("ui",)), ("API", ("api",)), ("AI / LLM", ("ai", "llm"))]:
        if any(k in markers or f"/{k}/" in path for k in keys):
            return name
    return "Other"


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    records = getattr(item.config, "framework_report_records", None)
    if records is None:
        return
    record = records.setdefault(item.nodeid, {"phases": {}, "screenshots": []})
    record["phases"][report.when] = {
        "outcome": report.outcome,
        "duration": report.duration,
        "xfail": hasattr(report, "wasxfail"),
    }
    name = getattr(item, "framework_scenario_name", None)
    if not name:
        name = (getattr(item, "originalname", None) or item.name).split("[")[0]
        name = name.removeprefix("test_").replace("_", " ").strip().capitalize()
    # Only explicit reference fields are exposed, never arbitrary example values.
    params = getattr(getattr(item, "callspec", None), "params", {})
    ref = next((str(params[k]) for k in ("test_case_id", "test_id", "case_id") if k in params), "")
    record.update(
        feature=getattr(item, "framework_feature_name", "Other tests"),
        scenario=name,
        reference=ref,
        category=_category(item),
        steps=[dict(s) for s in getattr(item, "framework_steps", [])],
        planned=getattr(item, "framework_planned_steps", None),
        tags=sorted(m.name for m in item.iter_markers() if m.name in {"smoke", "regression", "positive", "negative"}),
    )
    if report.when == "teardown" and any(p["outcome"] == "failed" for p in record["phases"].values()):
        video_path = getattr(item, "framework_video_path", None)
        if video_path is not None:
            try:
                path = Path(video_path)
                if path.suffix.lower() != ".webm" or not path.is_file():
                    raise OSError("Recording unavailable")
                record["video"] = base64.b64encode(path.read_bytes()).decode("ascii")
            except OSError:
                record["video_error"] = True
        elif getattr(item, "framework_video_error", False):
            record["video_error"] = True
    # Outer hook runs after conftest's inner hook has populated metadata.
    fields = ("category", "error_code", "exception_type", "message", "operation", "module")
    details = getattr(report, "framework_exception_details", None)
    if report.failed and isinstance(details, dict):
        record.setdefault("exceptions", {})[report.when] = {
            key: details[key] for key in fields if isinstance(details.get(key), str)
        }
    record["artifact_errors"] = [
        {key: detail[key] for key in fields if isinstance(detail.get(key), str)}
        for detail in getattr(item, "framework_artifact_errors", [])
        if isinstance(detail, dict)
    ]
    if report.failed:
        record["failure"] = f"{report.when.capitalize()} failed"
        if call.excinfo is not None:
            record["failure"] += f" ({call.excinfo.type.__name__})"
        for title, value in report.sections:
            if title == "Screenshot Capture Error":
                record["evidence_error"] = True
            if title == "Failure Screenshot":
                try:
                    path = Path(value)
                    if path.suffix.lower() == ".png" and path.is_file():
                        record["screenshots"].append(base64.b64encode(path.read_bytes()).decode("ascii"))
                except OSError:
                    record["evidence_error"] = True


def pytest_collectreport(report):
    # Collection failures are counted separately in sessionfinish via session.testsfailed
    # and the collection hook below; no raw collection traceback is exported.
    pass


# Transfer completed worker records to the controller
@pytest.hookimpl(optionalhook=True)
def pytest_testnodedown(node, error):
    config = node.config
    records = getattr(config, "framework_report_records", None)
    if records is not None:
        records.update(getattr(node, "workeroutput", {}).get("framework_report_records", {}))

# Generate consolidated execution report
@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    config = session.config

    # Workers transfer records instead of generating HTML reports
    if hasattr(config, "workerinput"):
        config.workeroutput["framework_report_records"] = getattr(config, "framework_report_records", {})
        return

    # Controller generates the consolidated report
    paths = getattr(config, "framework_report_paths", None)
    if paths is None: return
    terminal = config.pluginmanager.get_plugin("terminalreporter")
    collection_errors = sum(isinstance(r, pytest.CollectReport) and r.failed for r in terminal.stats.get("error", [])) if terminal else 0
    try:
        HTMLReporter.write_report(paths, config.framework_report_settings, list(config.framework_report_records.values()), perf_counter() - config.framework_report_start, int(exitstatus), collection_errors)
    except Exception as exc:  # noqa: BLE001 - Report rendering must preserve existing test failures.
        config.framework_report_error = type(exc).__name__
        if session.exitstatus == 0:
            session.exitstatus = pytest.ExitCode.INTERNAL_ERROR


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    paths = getattr(config, "framework_report_paths", None)
    if paths is None:
        return
    terminalreporter.write_sep("=", "CLIENT EXECUTION REPORT")
    error = getattr(config, "framework_report_error", None)
    terminalreporter.write_line("Report generation failed: " + error if error else str(paths["html_report"]))
