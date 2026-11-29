import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
from load import load_metadata, discharges
from step4 import eol_cycle
from baseline import baseline_rul, RUL_CAP

ROOT = Path(__file__).resolve().parent.parent
ds = pd.read_csv(ROOT / "results" / "dataset.csv")
dis = discharges(load_metadata())
caps = {b: g.sort_values("n")["Capacity"].to_numpy() for b, g in dis.groupby("battery_id")}

ds["pred_baseline"], ds["slope"] = zip(*[baseline_rul(caps[b], N) for b, N in zip(ds.battery_id, ds.N)])
ds["abs_err"] = (ds.pred_baseline - ds.RUL).abs()
ds[["battery_id", "N", "RUL", "pred_baseline", "slope"]].to_csv(ROOT / "results" / "baseline.csv", index=False)
print("rows with slope >= 0 (prediction set to the cap):", int((ds.slope >= 0).sum()), "of", len(ds))
print(ds.groupby("battery_id").abs_err.agg(["mean", "median"]).round(1))

fig, axes = plt.subplots(2, 2, figsize=(9, 8))
for ax, (b, g) in zip(axes.ravel(), ds.groupby("battery_id")):
    ax.scatter(g.RUL, g.pred_baseline, s=18)
    lim = [0, max(g.RUL.max(), g.pred_baseline.max()) * 1.05]
    ax.plot(lim, lim, "k--", lw=1)
    ax.set_title(b); ax.set_xlabel("True RUL (cycles)"); ax.set_ylabel("Baseline prediction")
fig.tight_layout()
fig.savefig(ROOT / "figures" / "baseline_pred_vs_true.png", dpi=150)