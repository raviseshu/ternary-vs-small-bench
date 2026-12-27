import argparse
import ast
import json
import os
import time
from pathlib import Path

import requests
import yaml


def load_config(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def load_suite(path: Path) -> list:
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return rows


def pick_model(cfg: dict, requested: str | None) -> dict:
    models = cfg.get("models", [])
    if requested:
        for m in models:
            if m.get("name") == requested:
                return m
    if not models:
        raise SystemExit("No models defined in config")
    return models[0]


def check_answer(category: str, text: str) -> bool | None:
    """Lightweight deterministic checks; None when not applicable."""
    if not text:
        return False
    if category == "json":
        try:
            json.loads(text)
            return True
        except json.JSONDecodeError:
            return False
    if category in ("python", "coding"):
        try:
            ast.parse(text)
            return True
        except SyntaxError:
            return False
    return None


def run_prompt(api: dict, model_cfg: dict, prompt: str, category: str | None = None) -> dict:
    url = api["base_url"].rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    api_key = api.get("api_key") or os.environ.get(api.get("api_key_env", ""), "")
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model_cfg.get("api_model", model_cfg.get("name")),
        "messages": [{"role": "user", "content": prompt}],
        "stream": True,
        "max_tokens": model_cfg.get("max_tokens", 512),
    }

    start = time.time()
    ttft_ms = None
    content_parts: list[str] = []
    token_count = 0
    status = None
    error = None

    try:
        with requests.post(url, headers=headers, json=payload, stream=True, timeout=api.get("timeout_sec", 120)) as resp:
            status = resp.status_code
            if status != 200:
                error = f"HTTP {status}: {resp.text[:200]}"
            else:
                for line in resp.iter_lines():
                    if not line:
                        continue
                    text = line.decode("utf-8", errors="replace")
                    if not text.startswith("data:"):
                        continue
                    data = text[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        delta = json.loads(data)["choices"][0].get("delta", {})
                    except (KeyError, IndexError, json.JSONDecodeError):
                        continue
                    piece = delta.get("content") or ""
                    if piece:
                        if ttft_ms is None:
                            ttft_ms = (time.time() - start) * 1000
                        content_parts.append(piece)
                        token_count += max(1, len(piece.split()))
    except requests.RequestException as exc:
        error = str(exc)

    elapsed = max(time.time() - start, 1e-9)
    answer = "".join(content_parts)
    category = None

    return {
        "model": model_cfg.get("name"),
        "ttft_ms": None if ttft_ms is None else round(ttft_ms),
        "tok_per_sec": None if token_count == 0 else round(token_count / elapsed, 2),
        "answer": answer,
        "status": status,
        "error": error,
        "peak_rss_gb": "N/A",
        "pass_at_1_code_json": check_answer(category or "", answer),
    }


def main():
    parser = argparse.ArgumentParser(description="Run benchmark prompts via an OpenAI-compatible API.")
    parser.add_argument("--config", default="configs/models.yaml", help="Path to models.yaml config")
    parser.add_argument("--suite", default="data/eval_suite.jsonl", help="Path to eval_suite.jsonl")
    parser.add_argument("--output", default="results/latest_run.json", help="Output JSON file")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    api = cfg.get("api", {})
    if not api.get("base_url"):
        raise SystemExit("configs/models.yaml is missing api.base_url")

    rows = load_suite(Path(args.suite))
    results = []
    for row in rows:
        model_cfg = pick_model(cfg, row.get("model"))
        entry = run_prompt(api, model_cfg, row["prompt"], row.get("category"))
        entry["category"] = row.get("category")
        entry["prompt"] = row["prompt"]
        results.append(entry)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w", encoding="utf-8") as f:
        json.dump({"latest_run": results}, f, indent=2)

    print(f"Ran {len(results)} prompts -> {output}")


if __name__ == "__main__":
    main()
