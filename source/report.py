import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def md_table(df):
    """Minimal markdown table (avoids needing the tabulate package)."""
    cols = [df.index.name or ""] + [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for idx, row in df.iterrows():
        lines.append("| " + " | ".join([str(idx)] + [f"{v:.1f}" if isinstance(v, float) else str(v) for v in row]) + " |")
    return "\n".join(lines)

M = pd.read_csv(ROOT / "results" / "loo_metrics.csv")
ds = pd.read_csv(ROOT / "results" / "dataset.csv")

eol = (ds["N"] + ds["RUL"]).groupby(ds["battery_id"]).first().rename("EOL cycle").to_frame()
rows_per = ds.groupby("battery_id").size().rename("dataset rows").to_frame()

per_battery = M.pivot_table(index=["model", "features"], columns="battery", values="test_mae")
per_battery["mean"] = per_battery.mean(axis=1)
overall = M.groupby(["model", "features"])[["train_mae", "test_mae", "train_rmse", "test_rmse"]].mean()

text = f"""# Summary of results

Generated automatically from the files in `results/`.

## End of life and dataset size

{md_table(eol.join(rows_per))}

## Test MAE per held-out battery (cycles)

{md_table(per_battery.reset_index().assign(key=lambda t: t["model"] + " / " + t["features"]).set_index("key").drop(columns=["model", "features"]))}

## Training and test scores, mean over held-out batteries (cycles)

{md_table(overall.reset_index().assign(key=lambda t: t["model"] + " / " + t["features"]).set_index("key").drop(columns=["model", "features"]))}

## Figures

- `figures/capacity_vs_cycle.png`
- `figures/eol.png`
- `figures/features.png`
- `figures/baseline_pred_vs_true.png`
- `figures/mae_vs_N.png`
- `figures/pred_vs_true_heldout.png`
- `figures/forest_importance.png`
"""
out = ROOT / "report" / "results_summary.md"
out.parent.mkdir(exist_ok=True)
out.write_text(text)
print("wrote", out)