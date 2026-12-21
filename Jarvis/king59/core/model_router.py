"""Provider router for cloud AI APIs and a local Ollama fallback.

Secrets are supplied at runtime and are never written to source files.
Supports OpenAI-compatible APIs, Anthropic Messages, Gemini generateContent,
and local Ollama chat. The router tries enabled cloud providers in priority
order, then the configured local model.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Iterable


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    model: str
    api_key: str = ""
    base_url: str = ""
    enabled: bool = True
    timeout: float = 45.0


@dataclass
class ProviderResult:
    provider: str
    model: str
    text: str
    online: bool
    attempts: list[dict[str, str]] = field(default_factory=list)


class ProviderError(RuntimeError):
    """Raised when no configured provider can complete a request."""


DEFAULT_ENDPOINTS = {
    "openai": "https://api.openai.com/v1",
    "grok": "https://api.x.ai/v1",
    "deepseek": "https://api.deepseek.com/v1",
    "claude": "https://api.anthropic.com/v1",
    "gemini": "https://generativelanguage.googleapis.com/v1beta",
    "ollama": "http://127.0.0.1:11434",
}


class ModelRouter:
    """Routes prompts to enabled cloud providers, then to local Ollama."""

    def __init__(
        self,
        providers: Iterable[ProviderConfig],
        offline: ProviderConfig | None = None,
    ) -> None:
        self.providers = [p for p in providers if p.enabled]
        self.offline = offline or ProviderConfig(
            name="ollama", model="llama3.2", base_url=DEFAULT_ENDPOINTS["ollama"]
        )

    @staticmethod
    def _post(url: str, payload: dict[str, Any], headers: dict[str, str],
              timeout: float) -> dict[str, Any]:
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(url, data=data, headers={
            "Content-Type": "application/json", **headers
        }, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise ProviderError(f"HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise ProviderError(str(exc)) from exc
        try:
            result = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ProviderError("Provider returned invalid JSON.") from exc
        if not isinstance(result, dict):
            raise ProviderError("Provider returned an unexpected response.")
        return result

    @staticmethod
    def _openai_compatible(config: ProviderConfig, prompt: str,
                           history: list[dict[str, str]]) -> str:
        base = (config.base_url or DEFAULT_ENDPOINTS[config.name.lower()]).rstrip("/")
        messages = [{"role": "system", "content": "You are JARVIS, a helpful desktop assistant. Never claim an action was performed unless a tool confirms it."}]
        messages.extend(history)
        messages.append({"role": "user", "content": prompt})
        data = ModelRouter._post(
            base + "/chat/completions",
            {"model": config.model, "messages": messages, "temperature": 0.4},
            {"Authorization": "Bearer " + config.api_key},
            config.timeout,
        )
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("Missing chat completion text.") from exc
        if not isinstance(text, str) or not text.strip():
            raise ProviderError("Provider returned an empty answer.")
        return text.strip()

    @staticmethod
    def _anthropic(config: ProviderConfig, prompt: str,
                   history: list[dict[str, str]]) -> str:
        base = (config.base_url or DEFAULT_ENDPOINTS["claude"]).rstrip("/")
        messages = [{"role": item["role"], "content": item["content"]}
                    for item in history if item.get("role") in ("user", "assistant")]
        messages.append({"role": "user", "content": prompt})
        data = ModelRouter._post(
            base + "/messages",
            {"model": config.model, "max_tokens": 1200,
             "system": "You are JARVIS, a helpful desktop assistant.",
             "messages": messages},
            {"x-api-key": config.api_key, "anthropic-version": "2023-06-01"},
            config.timeout,
        )
        try:
            blocks = data["content"]
            answer = "".join(x.get("text", "") for x in blocks if x.get("type") == "text")
        except (KeyError, TypeError) as exc:
            raise ProviderError("Missing Anthropic message text.") from exc
        if not answer.strip():
            raise ProviderError("Provider returned an empty answer.")
        return answer.strip()

    @staticmethod
    def _gemini(config: ProviderConfig, prompt: str,
                history: list[dict[str, str]]) -> str:
        base = (config.base_url or DEFAULT_ENDPOINTS["gemini"]).rstrip("/")
        contents = []
        for item in history:
            role = item.get("role")
            if role in ("user", "assistant"):
                contents.append({"role": "model" if role == "assistant" else "user",
                                 "parts": [{"text": item.get("content", "")}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})
        url = f"{base}/models/{config.model}:generateContent?key={config.api_key}"
        data = ModelRouter._post(
            url, {"contents": contents},
            {}, config.timeout,
        )
        try:
            answer = "".join(part.get("text", "")
                             for part in data["candidates"][0]["content"]["parts"])
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("Missing Gemini response text.") from exc
        if not answer.strip():
            raise ProviderError("Provider returned an empty answer.")
        return answer.strip()

    @staticmethod
    def _ollama(config: ProviderConfig, prompt: str,
                history: list[dict[str, str]]) -> str:
        base = (config.base_url or DEFAULT_ENDPOINTS["ollama"]).rstrip("/")
        messages = [{"role": item["role"], "content": item["content"]}
                    for item in history if item.get("role") in ("user", "assistant")]
        messages.append({"role": "user", "content": prompt})
        data = ModelRouter._post(
            base + "/api/chat",
            {"model": config.model, "messages": messages, "stream": False},
            {}, config.timeout,
        )
        try:
            answer = data["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise ProviderError("Missing Ollama response text.") from exc
        if not isinstance(answer, str) or not answer.strip():
            raise ProviderError("Local model returned an empty answer.")
        return answer.strip()

    def _ask_provider(self, config: ProviderConfig, prompt: str,
                      history: list[dict[str, str]]) -> str:
        name = config.name.lower()
        if name in ("openai", "grok", "deepseek"):
            if not config.api_key:
                raise ProviderError("API key is not configured.")
            return self._openai_compatible(config, prompt, history)
        if name == "claude":
            if not config.api_key:
                raise ProviderError("API key is not configured.")
            return self._anthropic(config, prompt, history)
        if name == "gemini":
            if not config.api_key:
                raise ProviderError("API key is not configured.")
            return self._gemini(config, prompt, history)
        if name == "ollama":
            return self._ollama(config, prompt, history)
        raise ProviderError(f"Unsupported provider: {config.name}")

    def chat(self, prompt: str, history: list[dict[str, str]] | None = None,
             *, allow_offline: bool = True) -> ProviderResult:
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must not be empty.")
        conversation = history or []
        failures: list[dict[str, str]] = []
        for config in self.providers:
            try:
                answer = self._ask_provider(config, prompt.strip(), conversation)
                return ProviderResult(config.name, config.model, answer, True, failures)
            except ProviderError as exc:
                failures.append({"provider": config.name, "error": str(exc)})
        if allow_offline:
            try:
                answer = self._ollama(self.offline, prompt.strip(), conversation)
                return ProviderResult(self.offline.name, self.offline.model,
                                      answer, False, failures)
            except ProviderError as exc:
                failures.append({"provider": self.offline.name, "error": str(exc)})
        summary = "; ".join(f"{item['provider']}: {item['error']}" for item in failures)
        raise ProviderError("All AI providers failed. " + summary)

    def test_connection(self, config: ProviderConfig) -> tuple[bool, str]:
        try:
            answer = self._ask_provider(config, "Reply with the word connected.",
                                        [])
            return True, answer
        except ProviderError as exc:
            return False, str(exc)
