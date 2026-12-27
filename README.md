# ⚡ Ternary-vs-Small: Benchmarking 27B Ternary Quantization on Consumer RAM

A reproducible, API-first benchmarking suite comparing **aggressively compressed ternary (~1.58-bit) 27B models** against **native small models (`Q4_K_M` / `Q8_0`)** on everyday 8 GB–16 GB RAM laptops with no dedicated GPU.

> **API-first:** inference runs against an OpenAI-compatible endpoint (e.g., OpenAI, a hosted provider, or a local API server). No GGUF files are downloaded to the machine — results reflect provider-side latency and throughput.

## Why this project?

With ternary and sub-2-bit GGUF builds squeezing 27B-parameter models into ~6 GB of disk/RAM, builders face a new architectural question: *Should I run a tiny native model at higher precision (`4B @ Q4_K_M`), or an ultra-compressed giant (`27B @ ~1.58-bit`)?* This repo measures the real-world trade-offs in **memory footprint, KV-cache overhead, tokens/sec, coding accuracy, and numerical precision**.

## 🎯 What This Repo Benchmarks

| Model Class | Example | Quantization | Weight Footprint | Best Suited For |
|---|---|---|---|---|
| **Ultra-Light Native** | `Qwen2.5-0.5B` / `SmolLM2` | `Q4_K_M` / `Q8_0` | ~300–550 MB | Fast offline drafting, edge agents, 8 GB RAM |
| **Mid-Size Native** | `Qwen3.5-4B` | `Q4_K_M` | ~3.0–4.0 GB | Balanced coding, strict JSON, low latency |
| **Ternary Giant** | `Qwen3.8-27B` (e.g., *Loyal 6GB*) | `~1.58-bit` (`{-1,0,+1}`) | ~6.16 GB | Broad world knowledge, creative synthesis |

## 🏗️ Benchmark Architecture

```
Prompt Suite (data/eval_suite.jsonl)
   • Exact math & reasoning   • Python / SQL syntax
   • Long-context recall      • Creative prose & nuance
└────────────────────┬─────────────────────┘
                      ▼
 llama.cpp / API Runner (OpenAI-compatible)
   • Standardized context / token limits
   • Streaming TTFT + tok/s measurement
   • Latency profiler per prompt
└────────────────────┬─────────────────────┘
                      ▼
 Scoring & Comparison Report
   • Latency (TTFT & tok/s)   • Peak RAM (weights + KV)
   • Pass@1 code/JSON checks  • Markdown summary table
```

## 📂 Project Structure

```
README.md
LICENSE
requirements.txt
configs/
    └── models.yaml                # Model paths, quant flags, and context caps
data/
    └── eval_suite.jsonl           # Standardized prompts (code, math, logic, prose)
scripts/
    ├── run_benchmark.py           # Runs prompts via OpenAI-compatible API & logs latency
    ├── generate_report.py         # Builds side-by-side Markdown comparison tables
    └── generate_charts.py         # Matplotlib bar charts (peak RSS, TTFT, tok/s)
results/
    └── sample_report.md           # Output benchmark summary
```

## ⚡ Quick Start

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/raviseshu/ternary-vs-small-bench.git
cd ternary-vs-small-bench

python -m venv .venv
source .venv/bin/activate      # Windows PowerShell
pip install -r requirements.txt
```

### 1. Install Dependencies
```bash
python -m venv .venv
source .venv/bin/activate      # Windows PowerShell
pip install -r requirements.txt
```

### 2. Configure the API Endpoint
Edit `configs/models.yaml`. Set `api.base_url` to your OpenAI-compatible endpoint and point `api.api_key_env` at the env var holding your key (or set an `api_key` directly):

```yaml
api:
  base_url: "https://api.openai.com/v1"
  api_key_env: "OPENAI_API_KEY"
  timeout_sec: 120

models:
  - name: "qwen3.5-4b-q4_k_m"
    api_model: "gpt-4o-mini"
    max_tokens: 512

  - name: "qwen3.8-27b-ternary-6gb"
    api_model: "gpt-4o"
    max_tokens: 1024

  - name: "qwen3.8-27b-q2_k"
    api_model: "gpt-4o"
    max_tokens: 1024

  - name: "qwen3.8-27b-iq2_xs"
    api_model: "gpt-4o"
    max_tokens: 1024
```

Set your key, e.g. `export OPENAI_API_KEY="..."` (or `$env:OPENAI_API_KEY="..."` in PowerShell). No GGUF files or local inference server are required.

### 3. Run the Benchmark Suite
```bash
python scripts/run_benchmark.py \
  --config configs/models.yaml \
  --suite data/eval_suite.jsonl \
  --output results/latest_run.json
```

### 4. Generate the Comparison Report
```bash
python scripts/generate_report.py \
  --input results/latest_run.json \
  --output results/sample_report.md
```

### 5. Generate Charts (optional)
```bash
python scripts/generate_charts.py
```

## 📊 Metrics Tracked

1. **Time-to-First-Token (TTFT):** Wall-clock latency to the first streamed token, in milliseconds.
2. **Generation Speed (tok/s):** Approximate tokens produced per second of generation.
3. **Syntax & Schema Pass Rate:** Lightweight deterministic check — JSON parse for JSON tasks, `ast.parse` for Python/code tasks.
4. **Reasoning vs. Recall:** Side-by-side results across the prompt suite.

## 💡 Practical Rules of Thumb

* API-backed inference removes local memory/quantization constraints.
* Latency and throughput reflect network + provider-side inference.
* Pass rate is a lightweight deterministic check (JSON parse or Python syntax).

## 🗺️ Roadmap

- [x] Configurable YAML runner for API-based benchmarks
- [x] TTFT / decode speed tracking
- [x] Deterministic JSON/code syntax validators
- [x] Add `Q2_K` / `IQ2_XS` intermediate quantization baselines
- [x] Automated chart generator (matplotlib) for Substack/blog posts

## 🔧 Generated Files

- `requirements.txt`
- `configs/models.yaml`
- `data/eval_suite.jsonl`
- `scripts/run_benchmark.py`
- `scripts/generate_report.py`
- `scripts/generate_charts.py`
- `results/sample_report.md`
- `results/charts.png` (generated after running `generate_charts.py`)
- `LICENSE`
