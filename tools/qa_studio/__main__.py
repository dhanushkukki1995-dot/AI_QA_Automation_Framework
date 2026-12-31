"""QAForge | Local FastAPI dashboard, SQLite history and reviewed downloads."""

import json
import os
import sqlite3
import webbrowser
from contextlib import closing
from pathlib import Path
from time import perf_counter

import uvicorn
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from requests import RequestException
from starlette.middleware.trustedhost import TrustedHostMiddleware

from core.exceptions import FrameworkError

from .design import SETTINGS, RequestSpec, batches, categories_for, validate
from .documents import router
from .exports import export
from .feature_writer import presentation
from .rules import extract_rules

HERE = Path(__file__).parent
DB = HERE / "local/history.sqlite3"
URL = "http://127.0.0.1:8765"
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.middleware("http")
async def local_only(request: Request, call_next):
    if request.method != "GET" and request.headers.get("origin") not in {
        URL,
        "http://localhost:8765",
    }:
        return Response(status_code=403)
    response = await call_next(request)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; base-uri 'none'"
    )
    response.headers["Cache-Control"] = "no-store"
    return response


def connect():
    DB.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(DB)
    db.execute(
        "CREATE TABLE IF NOT EXISTS runs(id INTEGER PRIMARY KEY, created DEFAULT CURRENT_TIMESTAMP, data TEXT)"
    )
    return db


@app.get("/history")
def history():
    with closing(connect()) as db:
        records = db.execute(
            "SELECT id, created, data FROM runs ORDER BY id DESC LIMIT 30"
        )
        return {
            "model": SETTINGS["model"],
            "runs": [
                {"id": i, "date": date, **json.loads(raw)} for i, date, raw in records
            ],
        }


CACHE_VERSION = "studio-scenario-intelligence-1"


def cache_identity(spec):
    return {
        "version": CACHE_VERSION,
        "model": SETTINGS["model"],
        "endpoint": SETTINGS["base_url"],
        "temperature": SETTINGS["temperature"],
        **spec.model_dump(),
    }


def cached(spec):
    if os.getenv("QAFORGE_CACHE", "1") == "0":
        return None
    key = cache_identity(spec)
    with closing(connect()) as db:
        records = db.execute(
            "SELECT data FROM runs WHERE created >= datetime('now','-24 hours') ORDER BY id DESC LIMIT 30"
        )
        for (raw,) in records:
            record = json.loads(raw)
            if (
                record.get("cache_key") == key
                and not record["notes"]
                and len(record["rows"]) == spec.count * len(spec.categories)
            ):
                return record
    return None


def save_run(record):
    if not record["rows"]:
        return
    with closing(connect()) as db, db:
        db.execute("INSERT INTO runs(data) VALUES (?)", (json.dumps(record),))
        db.execute(
            "DELETE FROM runs WHERE id NOT IN (SELECT id FROM runs ORDER BY id DESC LIMIT 30)"
        )


def measured(spec, kinds):
    start = perf_counter()
    try:
        hit = cached(spec)
    except sqlite3.Error:
        hit = None
    if hit:
        elapsed = round(perf_counter() - start, 4)
        metrics = {
            "cache_hit": True,
            "seconds": elapsed,
            "first_seconds": elapsed,
            "attempts": [],
            "retries": 0,
            "llm_calls": 0,
        }
        print(
            f"[QAForge] Cache hit, {len(hit['rows'])} cases in {elapsed}s", flush=True
        )
        yield {**hit, "metrics": metrics, "done": True}
        return
    attempts, first, previous = [], None, 0
    for event in batches(spec, kinds):
        elapsed = round(perf_counter() - start, 4)
        if attempts:
            attempts[-1].update(
                seconds=round(elapsed - previous, 4),
                accepted=len(event["rows"]) - attempts[-1].pop("before"),
            )
        if first is None and event["rows"]:
            first = elapsed
        if not event["done"]:
            previous = elapsed
            attempts.append(
                {
                    "category": event["kind"],
                    "categories": event.get("categories", [event["kind"]]),
                    "retry": event["retry"],
                    "source": event["source"],
                    "before": len(event["rows"]),
                }
            )
            yield event
            continue
        metrics = {
            "cache_hit": False,
            "seconds": elapsed,
            "first_seconds": first,
            "attempts": attempts,
            "retries": sum(item["retry"] for item in attempts),
            "llm_calls": sum(item["source"] == "ollama" for item in attempts),
        }
        record = {
            **spec.model_dump(),
            "model": SETTINGS["model"],
            "rows": event["rows"],
            "notes": event["notes"],
            "cache_key": cache_identity(spec),
            "metrics": metrics,
            "rules": extract_rules(spec.requirement),
        }
        try:
            save_run(record)
        except sqlite3.Error:
            record["notes"].append("History could not be saved. Download your cases.")
        yield {**record, "done": True}


@app.post("/generate")
def create(spec: RequestSpec):
    try:
        return next(
            event for event in measured(spec, categories_for(spec)) if event["done"]
        )
    except (FrameworkError, RequestException, ConnectionError) as error:
        raise HTTPException(
            503, "Check that Ollama is running and your model is installed."
        ) from error
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@app.post("/generate/live")
def live(spec: RequestSpec):
    """Send newline-delimited JSON. Only the final successful batch is saved."""
    try:
        kinds = categories_for(spec)
    except ValueError as error:
        raise HTTPException(422, str(error)) from error

    def events():
        start = perf_counter()
        try:
            for event in measured(spec, kinds):
                event["seconds"] = round(perf_counter() - start, 2)
                yield json.dumps(event) + "\n"
        except (FrameworkError, RequestException, ConnectionError):
            yield (
                json.dumps(
                    {
                        "error": "Ollama request failed. Check the local model and server."
                    }
                )
                + "\n"
            )

    return StreamingResponse(events(), media_type="application/x-ndjson")


@app.post("/presentation")
def describe(rows: list[dict]):
    """Read-only preview for generated cases, old history records and edits."""
    try:
        return presentation(validate(rows))
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


@app.post("/export/{fmt}")
def download(fmt: str, rows: list[dict]):
    try:
        return Response(
            export(validate(rows), fmt), media_type="application/octet-stream"
        )
    except ValueError as error:
        raise HTTPException(422, str(error)) from error


app.include_router(router)
app.mount("/", StaticFiles(directory=HERE / "web", html=True))


class LocalServer(uvicorn.Server):
    async def startup(self, sockets=None):
        await super().startup(sockets=sockets)
        if self.started:
            webbrowser.open(URL)


if __name__ == "__main__":
    LocalServer(uvicorn.Config(app, host="127.0.0.1", port=8765)).run()
