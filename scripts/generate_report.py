import json
from pathlib import Path


def main():
    input_path = Path("results/latest_run.json")
    output_path = Path("results/sample_report.md")

    data = {}
    if input_path.exists():
        with open(input_path, encoding="utf-8") as f:
            data = json.load(f)

    rows = data.get("latest_run", []) if isinstance(data, dict) else data

    lines = [
        "# Benchmark Comparison Report",
        "",
        "## Summary Table",
        "",
        "| Model | TTFT (ms) | Tok/S | Answer (truncated) | Pass Rate |",
        "|---|---|---|---|---|",
    ]

    for row in rows[:2]:
        name = row.get("model", "unknown")
        ttft = row.get("ttft_ms", "N/A")
        tok = row.get("tok_per_sec", "N/A")
        answer = (row.get("answer") or "")[:60].replace("\n", " ")
        status = "N/A" if row.get("pass_at_1_code_json") is None else ("Pass" if row["pass_at_1_code_json"] else "Fail")
        lines.append(f"| {name} | {ttft} | {tok} | {answer}... | {status} |")

    lines += [
        "",
        "## Observations",
        "",
        "- API-backed inference removes local memory/quantization constraints.",
        "- Latency and throughput reflect network + provider-side inference.",
        "- Pass rate is a lightweight deterministic check (JSON parse or Python syntax).",
    ]

    output_path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
