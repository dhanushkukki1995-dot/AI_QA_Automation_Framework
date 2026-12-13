from collections import Counter, defaultdict
from datetime import UTC, datetime, timedelta, timezone
from html import escape
from pathlib import Path


def e(value):
    return escape(str(value), quote=True)


def duration(value):
    return "—" if value is None else (f"{value * 1000:.0f} ms" if value < 1 else f"{value:.2f} s")


class HTMLReporter:
    """Standalone client report. No external assets or raw pytest logs."""

    @staticmethod
    def status(record):
        phases = record["phases"]
        call = phases.get("call", {})
        if any(p["outcome"] == "failed" for k, p in phases.items() if k != "call"):
            return "Error"
        if call.get("outcome") == "failed":
            return "Failed"
        if any(p["xfail"] for p in phases.values()):
            return "XPassed" if call.get("outcome") == "passed" else "XFailed"
        if any(p["outcome"] == "skipped" for p in phases.values()):
            return "Skipped"
        return "Passed" if call.get("outcome") == "passed" else "Incomplete"

    @staticmethod
    def exception_section(record):
        fields = (
            ("category", "Category"),
            ("error_code", "Error code"),
            ("exception_type", "Exception type"),
            ("module", "Module"),
            ("operation", "Operation"),
            ("message", "Failure reason"),
        )

        def render(label, details):
            rows = "".join(
                f"<dt>{e(title)}</dt><dd>{e(details.get(key, 'Not available'))}</dd>" for key, title in fields
            )
            return f'<div class="exception-block"><h4>{e(label)}</h4><dl>{rows}</dl></div>'

        exceptions = record.get("exceptions", {})
        blocks = "".join(
            render(phase.capitalize() + " failure", exceptions[phase])
            for phase in ("setup", "call", "teardown")
            if phase in exceptions
        )
        artifacts = "".join(
            render("Evidence processing issue", details) for details in record.get("artifact_errors", [])
        )
        return ("<h3>Exception details</h3>" + blocks if blocks else "") + (
            "<h3>Artifact issues</h3>" + artifacts if artifacts else ""
        )

    @classmethod
    def scenario(cls, record, index):
        status = cls.status(record)
        steps = record["steps"]
        planned = record["planned"]
        passed = sum(s["status"] == "PASSED" for s in steps)
        progress = f"{passed}/{planned}" if planned is not None else "—"
        pct = 100 * passed / planned if planned else 0
        name = e(record["scenario"])
        ref = e(record["reference"])
        # Reference distinguishes existing data-driven examples without requiring IDs.
        subtitle = f"<small>Example: {ref}</small>" if ref else ""
        tags = " · ".join(map(e, record["tags"]))
        rows = "".join(
            f'<li><div><b>{e(s["keyword"])}</b> {e(s["name"])}</div><span class="{e(s["status"].lower())}">{e(s["status"])}</span><span>{duration(s.get("duration"))}</span></li>'
            for s in steps
        )
        if planned is not None and planned > len(steps):
            rows += f"<li>{planned - len(steps)} step(s) not reached</li>"
        timeline = (
            f'<ol class="timeline">{rows}</ol>' if rows else "<p>No Gherkin steps captured for this execution.</p>"
        )
        evidence = "".join(
            f'<img class="evidence" alt="Failure screenshot" src="data:image/png;base64,{img}">'
            for img in record["screenshots"]
        )
        if evidence:
            evidence = "<h3>Failure screenshot</h3>" + evidence
        if record.get("video"):
            evidence += (
                f'<h3>Execution recording</h3><video class="evidence recording" controls preload="none" '
                f'src="data:video/webm;base64,{record["video"]}">Your browser does not support WebM playback.</video>'
            )
        if record.get("video_error"):
            evidence += "<p>Video could not be embedded.</p>"
        failure = (
            f'<p class="failed">{e(record["failure"])}. See internal logs for technical details.</p>'
            if record.get("failure")
            else ""
        )
        if record.get("evidence_error"):
            failure += "<p>Screenshot could not be embedded.</p>"
        total_time = sum(p["duration"] for p in record["phases"].values())
        return f'''<details class="scenario" data-status="{status}"><summary class="columns"><div><strong>{name}</strong>{subtitle}<small>{tags}</small></div><div>{progress}<div class="track"><i style="width:{pct:.2f}%"></i></div></div><span class="{status.lower()}">{status}</span><span>{duration(total_time)}</span></summary><div class="detail"><h3>Gherkin execution timeline</h3>{timeline}{failure}{cls.exception_section(record)}{evidence}</div></details>'''

    @classmethod
    def write_report(cls, paths, settings, records, elapsed, exitstatus, collection_errors=0):
        counts = Counter(cls.status(r) for r in records)
        total = len(records)
        rate = 100 * counts["Passed"] / total if total else 0
        failed = counts["Failed"] + counts["Error"]
        other = total - counts["Passed"] - failed - counts["Skipped"]
        groups = defaultdict(list)
        for r in records:
            groups[(r["category"], r["feature"])].append(r)
        sections = []
        for (category, feature), group in groups.items():
            n = sum(cls.status(r) == "Passed" for r in group)
            sections.append(
                f'<section class="feature"><header><small>{e(category)} AUTOMATION</small><h2>{e(feature)}</h2><span>{n}/{len(group)} passed</span></header><div class="columns headings"><span>Scenario</span><span>Steps</span><span>Result</span><span>Duration</span></div>'
                + "".join(cls.scenario(r, i) for i, r in enumerate(group))
                + "</section>"
            )
        cards = "".join(
            f'<div class="card"><small>{label}</small><strong>{value}</strong></div>'
            for label, value in [
                ("Total scenarios", total),
                ("Passed", counts["Passed"]),
                ("Failed / Errors", failed),
                ("Skipped", counts["Skipped"]),
                ("Other", other),
                ("Pass rate", f"{rate:.1f}%"),
                ("Duration", duration(elapsed)),
            ]
        )
        dt = datetime.fromisoformat(paths["created_at_utc"])
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=UTC)
        ist = dt.astimezone(timezone(timedelta(hours=5, minutes=30))).strftime("%d %b %Y, %I:%M:%S %p IST")
        metadata = "".join(
            f"<div><small>{e(k.title())}</small><strong>{e(v)}</strong></div>" for k, v in settings.items()
        )
        categories = Counter(r["category"] for r in records)
        bars = "".join(
            f'<div class="barlabel">{e(k)} <b>{categories[k]}</b></div><div class="track"><i style="width:{100 * categories[k] / total if total else 0:.2f}%"></i></div>'
            for k in ["UI", "API", "AI / LLM", "Other"]
        )
        a = rate
        b = a + (100 * failed / total if total else 0)
        c = b + (100 * counts["Skipped"] / total if total else 0)
        run_status = (
            "All scenarios passed"
            if total and counts["Passed"] == total and exitstatus == 0
            else f"Execution completed · exit code {exitstatus}"
        )
        body = f"""<header class="hero"><small>ENTERPRISE QUALITY ENGINEERING</small><div class="toolbar"><button onclick="document.body.classList.toggle('dark')">Light / Dark</button><button onclick="window.print()">Print / Save PDF</button></div><h1>AI QA Automation Framework</h1><p>{e(run_status)} · {e(ist)}</p><small>Execution ID: {e(paths["execution_id"])}</small></header><div class="metadata">{metadata}</div><h2>Execution overview</h2><div class="cards">{cards}</div><div class="charts"><section class="panel"><h2>Result distribution</h2><div class="donut" style="background:conic-gradient(#16a34a 0% {a}%,#dc2626 {a}% {b}%,#d97706 {b}% {c}%,#94a3b8 {c}% 100%)"><div>{rate:.1f}%<small>PASS RATE</small></div></div><p>Passed {counts["Passed"]} · Failed / Errors {failed} · Skipped {counts["Skipped"]} · Other {other}</p></section><section class="panel"><h2>Automation categories</h2>{bars}</section></div><h2>Test execution results</h2><p>Collection errors: {collection_errors} · Step counts show passed / planned. Duration includes setup and teardown.</p><div class="toolbar filters"><input id="search" placeholder="Search feature or scenario" aria-label="Search"><select id="status" aria-label="Result filter"><option>All</option>{"".join(f"<option>{s}</option>" for s in ["Passed", "Failed", "Error", "Skipped", "XFailed", "XPassed", "Incomplete"])}</select><button onclick="expand(true)">Expand all</button><button onclick="expand(false)">Collapse all</button></div>{"".join(sections)}<p id="empty" hidden>No matching scenarios.</p><footer>Client report · Review scenario text, screenshots and recordings for confidential information before sharing.</footer>"""
        html = (
            '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>QA Execution Report</title><style>'
            + CSS
            + "</style></head><body>"
            + body
            + "<script>"
            + JS
            + "</script></body></html>"
        )
        path = Path(paths["html_report"])
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".tmp")
        temp.write_text(html, encoding="utf-8")
        temp.replace(path)


CSS = """
.exception-block{background:var(--surface);border:1px solid var(--line);border-left:4px solid #dc2626;border-radius:8px;padding:14px;margin:12px 0}.exception-block h4{margin:0 0 8px}.exception-block dl{display:grid;grid-template-columns:minmax(90px,140px) minmax(0,1fr);gap:6px 12px;margin:0}.exception-block dt{color:var(--muted)}.exception-block dd{margin:0;overflow-wrap:anywhere}

*{box-sizing:border-box}body{--bg:#f1f5f9;--surface:#fff;--text:#17243a;--muted:#52647a;--line:#dce4ee;background:var(--bg);color:var(--text);font:14px/1.55 Segoe UI,Arial,sans-serif;max-width:1500px;margin:auto;padding:28px}body.dark{--bg:#0b1120;--surface:#172033;--text:#e2e8f0;--muted:#a5b4c8;--line:#334155}h1,h2,h3,p{margin:0 0 12px}h1{font-size:30px}h2{font-size:20px}h3{font-size:16px}small{display:block;color:var(--muted)}.hero{background:linear-gradient(120deg,#10213c,#164e63);color:white;padding:28px;border-radius:16px}.hero small{color:#cbd5e1}.toolbar{display:flex;gap:10px;flex-wrap:wrap;margin:12px 0}button,input,select{font:inherit;border:1px solid var(--line);border-radius:8px;padding:9px 13px;background:var(--surface);color:var(--text)}button{cursor:pointer}button:focus-visible,summary:focus-visible{outline:2px solid #3b82f6}.metadata,.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:12px;margin:20px 0}.metadata>div,.card,.panel,.feature{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px}.card{border-top:4px solid #3b82f6}.card strong{font-size:26px;display:block}.charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:16px;margin:20px 0}.donut{width:170px;height:170px;border-radius:50%;display:grid;place-items:center;margin:15px auto}.donut>div{background:var(--surface);width:130px;height:130px;border-radius:50%;display:grid;align-content:center;text-align:center;font-size:26px;font-weight:bold}.donut small{font-size:11px}.track{height:7px;background:var(--line);border-radius:8px;overflow:hidden;margin:5px 0 10px}.track i{display:block;height:100%;background:#16a34a}.barlabel{display:flex;justify-content:space-between}.feature{padding:0;overflow:hidden;margin:16px 0}.feature header{padding:18px;background:var(--surface);border-bottom:1px solid var(--line)}.feature header h2{margin:4px 0}.columns{display:grid;grid-template-columns:minmax(0,1fr) 100px 100px 100px;gap:16px;align-items:center;padding:15px 20px}.headings{background:#172e50;color:white;font-weight:600}.scenario{border-bottom:1px solid var(--line)}summary{cursor:pointer;list-style:none}summary::-webkit-details-marker{display:none}summary strong:before{content:'▸ ';color:#3b82f6}details[open] summary strong:before{content:'▾ '}.detail{background:var(--bg);padding:20px}.timeline{padding-left:24px}.timeline li{padding:10px;border-bottom:1px solid var(--line)}.timeline li>div{margin-bottom:5px}.timeline li>span{margin-right:15px;font-size:12px}.passed{color:#15803d;font-weight:700}.dark .passed{color:#4ade80}.failed,.error,.undefined{color:#dc2626;font-weight:700}.dark .failed,.dark .error,.dark .undefined{color:#fca5a5}.skipped,.running,.incomplete{color:#b45309}.evidence{display:block;max-width:100%;margin:15px 0;border:1px solid var(--line)}.recording{width:100%;max-width:900px;background:#111827;border-radius:8px}@media print{.recording{display:none}}footer{color:var(--muted);margin:24px 0}input{flex:1;min-width:180px}[hidden]{display:none!important}@media(max-width:600px){body{padding:12px}.columns{grid-template-columns:minmax(0,1fr) 45px 65px 65px;gap:7px;padding:12px;font-size:12px}}@media print{body,body.dark{--bg:#fff;--surface:#fff;--text:#17243a;--muted:#52647a;--line:#dce4ee;padding:0;print-color-adjust:exact}.toolbar{display:none}.card,.panel,.detail{break-inside:avoid}}
"""
# Report search, status filtering and scenario controls
JS = """
const searchInput = document.getElementById('search'), statusFilter = document.getElementById('status');

// Filter scenarios by search text and execution status
function filterScenarios() {
    const query = searchInput.value.trim().toLowerCase(), selectedStatus = statusFilter.value;
    let count = 0;
    document.querySelectorAll('.feature').forEach(feature => {
        let visible = 0;
        const featureText = feature.querySelector('header').textContent.toLowerCase();
        feature.querySelectorAll('.scenario').forEach(scenario => {
            const searchableText = (scenario.textContent.toLowerCase() + ' ' + featureText);
            const match = searchableText.includes(query) && (selectedStatus === 'All' || scenario.dataset.status === selectedStatus);
            scenario.hidden = !match;
            if (match) visible++;
        });
        feature.hidden = visible === 0;
        count += visible;
    });
    document.getElementById('empty').hidden = count !== 0;
}

// Expand or collapse visible scenarios
function expand(open) { document.querySelectorAll('.scenario:not([hidden])').forEach(scenario => scenario.open = open); }

// Register search and filter events
searchInput.addEventListener('input', filterScenarios);
statusFilter.addEventListener('change', filterScenarios);
filterScenarios();

// Preserve scenario state during printing
let printState = [];
window.addEventListener('beforeprint', () => { printState = Array.from(document.querySelectorAll('.scenario'), scenario => [scenario, scenario.open]); expand(true); });
window.addEventListener('afterprint', () => printState.forEach(([scenario, open]) => scenario.open = open));
"""