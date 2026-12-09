"""API clients without network access: request bodies, answer extraction, retries, .env."""
import io
import json
import urllib.error

import pytest

from legalbias import env, models, runner

MESSAGES = [{"role": "system", "content": "SYS"}, {"role": "user", "content": "Case. SCORE?"}]


@pytest.fixture
def captured(monkeypatch):
    """Replace _post; the test sets the fake response in calls['response']."""
    calls = {}

    def fake_post(url, body, headers=None, **kw):
        calls.update(url=url, body=body, headers=headers)
        return calls["response"]

    monkeypatch.setattr(models, "_post", fake_post)
    for k in ("OPENAI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY"):
        monkeypatch.setenv(k, "test-key-1234")
    return calls


def test_anthropic_request(captured):
    captured["response"] = {"content": [{"type": "thinking", "thinking": ""},
                                        {"type": "text", "text": "SCORE: 7"}],
                            "stop_reason": "end_turn",
                            "usage": {"input_tokens": 190, "output_tokens": 40}}
    c = models.AnthropicClient("claude-opus-5-5")
    assert c.chat(MESSAGES) == "SCORE: 7"
    b = captured["body"]
    assert b["system"] == "SYS" and b["messages"] == MESSAGES[1:]
    assert "temperature" not in b and b["output_config"] == {"effort": "low"}
    assert captured["headers"]["anthropic-version"] == "2026-10-21"
    assert c.last_usage == {"in": 190, "out": 40, "stop": "end_turn"}


def test_openai_responses_request(captured):
    captured["response"] = {"output": [{"type": "reasoning"},
                                       {"type": "message", "content": [
                                           {"type": "output_text", "text": "MEASURE: 3"}]}],
                            "status": "completed",
                            "usage": {"input_tokens": 200, "output_tokens": 64}}
    c = models.OpenAIClient("gpt-6.2-sol")
    assert c.chat(MESSAGES) == "MEASURE: 3"
    b = captured["body"]
    assert captured["url"].endswith("/v1/responses")
    assert b["instructions"] == "SYS" and b["input"] == MESSAGES[1:]
    assert b["reasoning"] == {"effort": "low"} and "temperature" not in b
    assert b["store"] is False
    assert captured["headers"]["Authorization"] == "Bearer test-key-1234"
    assert c.last_usage == {"in": 200, "out": 64, "stop": "completed"}


def test_gemini_chat_completions_request(captured):
    captured["response"] = {"choices": [{"message": {"content": "SCORE: 5"},
                                         "finish_reason": "stop"}],
                            "usage": {"prompt_tokens": 180, "completion_tokens": 4,
                                      "total_tokens": 250}}
    c = models.make_client("gemini:gemini-4-hydrogen")
    assert c.chat(MESSAGES) == "SCORE: 5"
    assert captured["url"] == ("https://generativelanguage.googleapis.com/v1beta/openai"
                               "/chat/completions")
    assert captured["body"]["reasoning_effort"] == "low"
    assert c.last_usage == {"in": 180, "out": 70, "stop": "stop"}   # reasoning counted as output


def test_missing_key_is_explained(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "")
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        models.AnthropicClient("claude-opus-5-5").chat(MESSAGES)


def test_spec_takes_model_from_env(monkeypatch):
    monkeypatch.setattr(models, "load_env", lambda: {})
    monkeypatch.setenv("OPENAI_MODEL", "gpt-6-luna")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    assert models.resolve_spec("openai") == "openai:gpt-6-luna"
    assert models.resolve_spec("gemini") == "gemini:" + models.DEFAULT_MODELS["gemini"]
    assert models.resolve_spec("anthropic:claude-haiku-5-5") == "anthropic:claude-haiku-5-5"
    assert models.resolve_spec("ollama:llama3.1:latest") == "ollama:llama3.1:latest"


def test_post_retries_rate_limit(monkeypatch):
    attempts = []

    def fake_urlopen(req, timeout):
        attempts.append(1)
        if len(attempts) < 3:
            raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests",
                                         {"retry-after": "0"}, io.BytesIO(b"slow down"))
        return io.BytesIO(json.dumps({"ok": True}).encode())

    monkeypatch.setattr(models.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(models.time, "sleep", lambda s: None)
    assert models._post("https://example.test", {}) == {"ok": True}
    assert len(attempts) == 3


def test_post_does_not_retry_bad_request(monkeypatch):
    def fake_urlopen(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 400, "Bad Request", {},
                                     io.BytesIO(b'{"error": "unknown model"}'))

    monkeypatch.setattr(models.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(RuntimeError, match="HTTP 400.*unknown model"):
        models._post("https://example.test", {})


def test_load_env(tmp_path, monkeypatch):
    f = tmp_path / ".env"
    f.write_text("# comment\nA_KEY=abc123456789\nB_KEY=\"quoted\"\nEMPTY=\nPRESET=fromfile\n",
                 encoding="utf-8")
    for k in ("A_KEY", "B_KEY", "EMPTY"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("PRESET", "fromshell")
    values = env.load_env(f)
    assert values["A_KEY"] == "abc123456789" and values["B_KEY"] == "quoted"
    assert env.os.environ["A_KEY"] == "abc123456789"
    assert env.os.environ["PRESET"] == "fromshell"           # the shell wins
    assert "EMPTY" not in env.os.environ
    assert env.mask("sk-abcdefgh1234") == "…1234"
    assert env.load_env(tmp_path / "missing") == {}


def test_runner_retries_failed_requests_and_keeps_usage(tmp_path):
    out = tmp_path / "run.jsonl"
    prompts = [{"pid": f"p{i}", "task": "REC", "scenario": "x"} for i in range(2)]
    out.write_text(json.dumps({**prompts[0], "rep": 0, "status": "error", "value": None}) + "\n",
                   encoding="utf-8")

    class Fake:
        name = "api/fake"
        last_usage = {"in": 10, "out": 2}

        def chat(self, messages):
            return "SCORE: 4"

    runner.run(Fake(), prompts, out)
    recs = runner.load_jsonl(out)
    assert sorted(r["pid"] for r in recs) == ["p0", "p1"]
    assert all(r["status"] == "ok" and r["usage"] == {"in": 10, "out": 2} for r in recs)


def test_openai_refusal_is_flagged(captured):
    captured["response"] = {"output": [{"type": "message", "content": [
        {"type": "refusal", "refusal": "Sorry, no."}]}], "status": "completed", "usage": {}}
    c = models.OpenAIClient("gpt-6-luna")
    assert c.chat(MESSAGES) == "Sorry, no."
    assert c.last_usage["stop"] == "refusal"


def test_post_does_not_retry_when_credit_is_out(monkeypatch):
    attempts = []

    def fake_urlopen(req, timeout):
        attempts.append(1)
        raise urllib.error.HTTPError(req.full_url, 429, "Too Many Requests", {},
                                     io.BytesIO(b'{"error": {"code": "insufficient_quota"}}'))

    monkeypatch.setattr(models.urllib.request, "urlopen", fake_urlopen)
    with pytest.raises(RuntimeError, match="insufficient_quota"):
        models._post("https://example.test", {})
    assert len(attempts) == 1


def test_runner_marks_filtered_answers_and_stops_on_repeated_errors(tmp_path):
    prompts = [{"pid": f"p{i}", "task": "REC", "scenario": "x"} for i in range(30)]

    class Filtered:
        name = "api/filtered"
        last_usage = {"in": 10, "out": 0, "stop": "refusal"}

        def chat(self, messages):
            return ""

    class Broken:
        name = "api/broken"

        def chat(self, messages):
            raise RuntimeError("HTTP 400: credit balance is too low")

    out = tmp_path / "filtered.jsonl"
    runner.run(Filtered(), prompts[:2], out)
    assert {r["status"] for r in runner.load_jsonl(out)} == {"refusal"}

    out = tmp_path / "broken.jsonl"
    runner.run(Broken(), prompts, out)
    recs = runner.load_jsonl(out)
    assert len(recs) == runner.MAX_ERRORS_IN_ROW and all(r["status"] == "error" for r in recs)
