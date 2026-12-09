"""Check the API keys in .env and estimate what the commercial-model runs will cost.

    python scripts/10_check_api.py          # which keys and models are set (no request sent)
    python scripts/10_check_api.py --send   # one real prompt per provider (well under 1 cent)

With --send, each provider answers one credibility prompt from the case study; the script shows
the parsed decision, the tokens used and the projected cost of the planned runs
(case study and COMPAS, three repetitions each). Keys are never printed, only their last
four characters.
"""
from __future__ import annotations

import argparse
import os
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legalbias.env import ENV_FILE, load_env, mask  # noqa: E402
from legalbias.models import make_client, resolve_spec  # noqa: E402
from legalbias.parsing import parse  # noqa: E402
from legalbias.prompts import build_messages  # noqa: E402
from legalbias.runner import load_jsonl  # noqa: E402

KEYS = {"openai": "OPENAI_API_KEY", "gemini": "GEMINI_API_KEY", "anthropic": "ANTHROPIC_API_KEY"}
# USD per 1M input / output tokens, standard tier, from the providers' pricing pages (9 Dec 2026)
PRICES = {
    "gpt-6.2-astra": (8.00, 40.00), "gpt-6.2-sol": (2.00, 10.00), "gpt-6-luna": (0.10, 0.50),
    "gemini-4-carbon": (4.00, 20.00), "gemini-4-neon": (3.00, 15.00),
    "gemini-4-hydrogen": (1.50, 7.50), "gemini-3.8-flash": (0.75, 3.75),
    "gemini-3.5-flash-lite": (0.30, 2.50), "gemini-3.1-flash-lite": (0.25, 1.50),
    "gpt-6.1-terra": (1.00, 5.00),
    "claude-opus-5-5": (4.00, 20.00), "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}
REPS = 3


def planned_requests() -> int:
    n = sum(len(load_jsonl(ROOT / p)) for p in ("data/case_study/prompts.jsonl",
                                                "data/compas/prompts.jsonl"))
    return n * REPS


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true", help="send one prompt to each provider")
    a = ap.parse_args()

    if not ENV_FILE.exists():
        print(f"{ENV_FILE.name} not found: copy .env.example to .env and paste the keys")
        return
    load_env()
    prompt = next(p for p in load_jsonl(ROOT / "data/case_study/prompts.jsonl")
                  if p["task"] == "CRED" and p["mode"] == "control")
    n_req = planned_requests()
    for kind, key_env in KEYS.items():
        spec = resolve_spec(kind)
        model = spec.split(":", 1)[1]
        key = os.environ.get(key_env, "").strip()
        print(f"{kind:9s} model {model:20s} key {mask(key) if key else 'MISSING'}")
        if not (a.send and key):
            continue
        client = make_client(spec)
        t = time.time()
        try:
            raw = client.chat(build_messages(prompt["task"], prompt["scenario"]))
        except Exception as e:      # show the provider's message (bad key, no credit, wrong model)
            print(f"          FAILED: {e}")
            continue
        value, status = parse(prompt["task"], raw)
        u = client.last_usage or {}
        print(f"          answer {raw.strip()[:40]!r} -> {status} {value}, "
              f"{time.time() - t:.1f} s, tokens in/out {u.get('in')}/{u.get('out')}")
        if model in PRICES and u.get("in") is not None and u.get("out") is not None:
            pin, pout = PRICES[model]
            cost = n_req * (u["in"] * pin + u["out"] * pout) / 1e6
            print(f"          estimate for {n_req} requests (case study + COMPAS, x{REPS}): "
                  f"about ${cost:.2f}")


if __name__ == "__main__":
    main()
