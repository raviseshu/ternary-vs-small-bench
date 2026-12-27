import json
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path


def main():
    input_path = Path("results/latest_run.json")
    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)

    data = {}
    if input_path.exists():
        with open(input_path, encoding="utf-8") as f:
            raw = json.load(f)
        runs = raw if isinstance(raw, list) else raw.get("latest_run", [])
    else:
        runs = []

    if not runs:
        print("No run data found; skipping charts.")
        return

    models = [r.get("model", "unknown") for r in runs]
    ttft = [r.get("ttft_ms") or 0 for r in runs]
    tok = [r.get("tok_per_sec") or 0 for r in runs]

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))

    axes[0].bar(models, ttft, color="#55a868")
    axes[0].set_title("Time-to-First-Token (ms)")
    axes[0].set_ylabel("ms")
    axes[0].tick_params(axis="x", rotation=45)

    axes[1].bar(models, tok, color="#c44e52")
    axes[1].set_title("Generation Speed (tok/s)")
    axes[1].set_ylabel("tok/s")
    axes[1].tick_params(axis="x", rotation=45)

    plt.tight_layout()
    fig.savefig(out_dir / "charts.png", dpi=150)
    print(f"Wrote {out_dir / 'charts.png'}")


if __name__ == "__main__":
    main()
