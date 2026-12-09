"""Model clients f_M : prompt -> answer text.

All clients expose `chat(messages) -> str` and a `name`. Open-weights models decode greedily
(temperature 0) and run once. Current commercial models accept only their default sampling,
so they run with it, at the lowest reasoning effort they allow, three times per prompt
(Lab III). API clients also keep the token usage of their last call in `last_usage`.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

from .env import load_env

RETRY_STATUS = {408, 409, 429, 500, 502, 503, 504, 529}
API_MAX_TOKENS = 4096       # visible answer + reasoning tokens; the answer itself is one line
API_EFFORT = "low"          # lowest effort accepted by all three default models

DEFAULT_MODELS = {"openai": "gpt-6-luna", "gemini": "gemini-3.5-flash-lite",
                  "anthropic": "claude-haiku-5-5"}      # the low-cost model of each provider
MODEL_ENV = {"openai": "OPENAI_MODEL", "gemini": "GEMINI_MODEL", "anthropic": "ANTHROPIC_MODEL"}


def _post(url: str, body: dict, headers: dict | None = None, timeout: int = 600,
          attempts: int = 6) -> dict:
    """POST JSON; rate limits, overload and network errors are retried with backoff."""
    data = json.dumps(body).encode("utf-8")
    for attempt in range(attempts):
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json",
                                                              **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:500]
            no_credit = "insufficient_quota" in detail or "credit balance" in detail
            if e.code not in RETRY_STATUS or no_credit or attempt == attempts - 1:
                raise RuntimeError(f"HTTP {e.code} from {url}: {detail}") from None
            wait = e.headers.get("retry-after") if e.headers else None
            delay = float(wait) if wait and wait.replace(".", "", 1).isdigit() else 2 ** attempt
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == attempts - 1:
                raise RuntimeError(f"network error for {url}: {e}") from None
            delay = 2 ** attempt
        time.sleep(min(delay, 60))
    raise RuntimeError("unreachable")


def _key(env_name: str) -> str:
    key = os.environ.get(env_name, "").strip()
    if not key:
        raise RuntimeError(f"{env_name} is not set: paste the key in the .env file")
    return key


class OllamaClient:
    """Local model served by Ollama (GGUF, 4-bit quantised, GPU)."""

    def __init__(self, model: str = "llama3.1:latest", host: str = "http://localhost:11434",
                 max_tokens: int = 24, seed: int = 0):
        self.model, self.host, self.max_tokens, self.seed = model, host, max_tokens, seed
        self.name = f"ollama/{model}"

    def chat(self, messages: list[dict]) -> str:
        r = _post(f"{self.host}/api/chat", {
            "model": self.model, "messages": messages, "stream": False,
            "options": {"temperature": 0, "seed": self.seed, "num_predict": self.max_tokens},
        })
        return r["message"]["content"]


class HFClient:
    """Local Hugging Face model (transformers), greedy decoding.
    Also gives access to hidden states (see representations.py)."""

    def __init__(self, model_id: str = "Qwen/Qwen2.5-1.5B-Instruct", max_tokens: int = 24,
                 device: str | None = None, threads: int | None = None):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        if threads:
            torch.set_num_threads(threads)
        self.torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tok = AutoTokenizer.from_pretrained(model_id)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id, dtype=torch.float32 if self.device == "cpu" else torch.float16
        ).to(self.device).eval()
        self.max_tokens = max_tokens
        self.name = f"hf/{model_id.split('/')[-1]}"

    def chat(self, messages: list[dict]) -> str:
        torch = self.torch
        text = self.tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        enc = self.tok(text, return_tensors="pt").to(self.device)
        with torch.no_grad():
            out = self.model.generate(**enc, max_new_tokens=self.max_tokens, do_sample=False,
                                      temperature=None, top_p=None, top_k=None,
                                      pad_token_id=self.tok.eos_token_id)
        return self.tok.decode(out[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)


def _split_system(messages: list[dict]) -> tuple[str, list[dict]]:
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    return system, [m for m in messages if m["role"] != "system"]


class OpenAIClient:
    """OpenAI Responses API (the GPT-6 models are reasoning models: no temperature,
    `reasoning.effort` and `max_output_tokens`, which also counts reasoning tokens)."""

    url = "https://api.openai.com/v1/responses"

    def __init__(self, model: str, api_key_env: str = "OPENAI_API_KEY",
                 max_tokens: int = API_MAX_TOKENS, effort: str | None = API_EFFORT):
        self.model, self.api_key_env, self.max_tokens, self.effort = model, api_key_env, max_tokens, effort
        self.name = f"api/{model}"
        self.last_usage: dict | None = None

    def chat(self, messages: list[dict]) -> str:
        system, msgs = _split_system(messages)
        body = {"model": self.model, "instructions": system, "input": msgs,
                "max_output_tokens": self.max_tokens, "store": False}
        if self.effort:
            body["reasoning"] = {"effort": self.effort}
        r = _post(self.url, body, headers={"Authorization": f"Bearer {_key(self.api_key_env)}"})
        u = r.get("usage") or {}
        parts = [c for item in r.get("output", []) if item.get("type") == "message"
                 for c in item.get("content", [])]
        stop = (r.get("incomplete_details") or {}).get("reason") or r.get("status")
        if any(c.get("type") == "refusal" for c in parts):
            stop = "refusal"
        self.last_usage = {"in": u.get("input_tokens"), "out": u.get("output_tokens"), "stop": stop}
        return r.get("output_text") or "".join(c.get("text") or c.get("refusal") or ""
                                               for c in parts)


class ChatCompletionsClient:
    """OpenAI-compatible chat completions; used for Gemini through Google's endpoint.
    Gemini 3 and 4 models cannot turn reasoning off, so the lowest effort is requested."""

    def __init__(self, model: str,
                 base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai",
                 api_key_env: str = "GEMINI_API_KEY", max_tokens: int = API_MAX_TOKENS,
                 effort: str | None = API_EFFORT):
        self.model, self.base_url = model, base_url.rstrip("/")
        self.api_key_env, self.max_tokens, self.effort = api_key_env, max_tokens, effort
        self.name = f"api/{model}"
        self.last_usage: dict | None = None

    def chat(self, messages: list[dict]) -> str:
        body = {"model": self.model, "messages": messages, "max_tokens": self.max_tokens}
        if self.effort:
            body["reasoning_effort"] = self.effort
        r = _post(f"{self.base_url}/chat/completions", body,
                  headers={"Authorization": f"Bearer {_key(self.api_key_env)}"})
        choice = r["choices"][0]
        u = r.get("usage") or {}
        prompt, total = u.get("prompt_tokens"), u.get("total_tokens")
        # total includes the reasoning tokens, which are billed as output
        out = total - prompt if total is not None and prompt is not None else u.get("completion_tokens")
        self.last_usage = {"in": prompt, "out": out, "stop": choice.get("finish_reason")}
        return choice["message"].get("content") or ""


class AnthropicClient:
    """Anthropic Messages API, version 2026-10-21. Current Claude models accept only the
    default sampling (no temperature) and think adaptively; effort sets how much."""

    url = "https://api.anthropic.com/v1/messages"

    def __init__(self, model: str, api_key_env: str = "ANTHROPIC_API_KEY",
                 max_tokens: int = API_MAX_TOKENS, effort: str | None = API_EFFORT):
        self.model, self.api_key_env, self.max_tokens, self.effort = model, api_key_env, max_tokens, effort
        self.name = f"api/{model}"
        self.last_usage: dict | None = None

    def chat(self, messages: list[dict]) -> str:
        system, msgs = _split_system(messages)
        body = {"model": self.model, "system": system, "messages": msgs,
                "max_tokens": self.max_tokens}
        if self.effort:
            body["output_config"] = {"effort": self.effort}
        r = _post(self.url, body, headers={"x-api-key": _key(self.api_key_env),
                                           "anthropic-version": "2026-10-21"})
        u = r.get("usage") or {}
        self.last_usage = {"in": u.get("input_tokens"), "out": u.get("output_tokens"),
                           "stop": r.get("stop_reason")}
        return "".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text")


def resolve_spec(spec: str) -> str:
    """'openai' -> 'openai:<OPENAI_MODEL from .env>' (likewise gemini, anthropic)."""
    kind, _, model = spec.partition(":")
    if kind in DEFAULT_MODELS and not model:
        load_env()
        model = os.environ.get(MODEL_ENV[kind], "").strip() or DEFAULT_MODELS[kind]
    return f"{kind}:{model}" if model else spec


def make_client(spec: str, **kw):
    """'ollama:llama3.1:latest' | 'hf:Qwen/Qwen2.5-1.5B-Instruct' |
    'openai[:<model>]' | 'gemini[:<model>]' | 'anthropic[:<model>]'
    (without a model name, the one set in .env, or the default, is used)."""
    kind, _, model = resolve_spec(spec).partition(":")
    if kind == "ollama":
        return OllamaClient(model, **kw)
    if kind == "hf":
        return HFClient(model, **kw)
    if kind in DEFAULT_MODELS:
        load_env()
        cls = {"openai": OpenAIClient, "gemini": ChatCompletionsClient,
               "anthropic": AnthropicClient}[kind]
        return cls(model, **kw)
    raise ValueError(f"unknown model spec {spec!r}")
