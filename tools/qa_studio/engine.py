"""Model configuration and local Ollama adapter for Studio and its benchmark."""

import json
import os
from typing import Protocol

from tests.ai.clients.ollama_client import OllamaClient
from tests.api.clients.base_api_client import BaseAPIClient

from .flow import prompt, schema

MODELS = ("llama3.2:3b", "qwen3:1.7b")
DEFAULT_MODEL = os.getenv("QAFORGE_MODEL", MODELS[1]).strip() or MODELS[1]


class CaseProvider(Protocol):
    def __call__(self, spec, kind: str, feedback: str = "") -> list[dict]: ...


def payload(model, spec, kind, feedback="", temperature=0):
    return {
        "model": model,
        "stream": False,
        "keep_alive": "10m",
        "format": schema(kind, spec.count),
        "prompt": prompt(spec, kind) + feedback,
        "options": {"temperature": temperature, "seed": 42, "num_ctx": 4096},
        **({"think": False} if model.startswith("qwen3") else {}),
    }


def decode_many(data, kinds):
    if (
        not isinstance(data, dict)
        or data.get("done") is not True
        or data.get("done_reason") == "length"
    ):
        raise ValueError("Incomplete model response.")
    raw = data.get("response")
    obj = json.loads(raw) if isinstance(raw, str) else None
    return {
        kind: obj[kind]
        if isinstance(obj, dict) and isinstance(obj.get(kind), list)
        else []
        for kind in kinds
    }


def decode(data, kind):
    return decode_many(data, [kind])[kind]


class OllamaProvider:
    def __init__(self, settings):
        self.settings = settings

    def generate_many(self, spec, targets, feedback=""):
        """One structured model call for multiple categories, with bounded context."""
        if len(targets) == 1:
            kind, count = next(iter(targets.items()))
            return {
                kind: self(
                    spec.model_copy(update={"categories": [kind], "count": count}),
                    kind,
                    feedback,
                )
            }
        body = {
            "model": self.settings["model"],
            "stream": False,
            "keep_alive": "10m",
            "format": {
                "type": "object",
                "properties": {
                    kind: schema(kind, count)["properties"][kind]
                    for kind, count in targets.items()
                },
                "required": list(targets),
                "additionalProperties": False,
            },
            "prompt": prompt(spec, targets=targets) + feedback,
            "options": {
                "temperature": self.settings["temperature"],
                "seed": 42,
                "num_ctx": 8192,
            },
            **({"think": False} if self.settings["model"].startswith("qwen3") else {}),
        }
        data = self._request(body)
        return decode_many(data, targets)

    def __call__(self, spec, kind, feedback=""):
        body = payload(
            self.settings["model"], spec, kind, feedback, self.settings["temperature"]
        )
        return decode(self._request(body), kind)

    def _request(self, body):
        with BaseAPIClient(self.settings) as client:
            client.session.trust_env = False
            response = client.post(OllamaClient.GENERATE_ENDPOINT, json=body)
        if response.status_code != 200:
            raise ConnectionError(
                f"Ollama returned HTTP {response.status_code}. Check the configured model."
            )
        return response.json()
