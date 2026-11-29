import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path
from load import load_metadata, discharges
from features import discharge_features, add_impedance

ROOT = Path(__file__).resolve().parent.parent
index = {p.name: p for p in (ROOT / "data" / "raw").rglob("*.csv")}

md = load_metadata()
dis = add_impedance(discharges(md), md).sort_values(["battery_id", "n"])

rows = []
for r in dis.itertuples():
    p = index.get(r.filename)
    if p is None:
        print("missing file:", r.filename); continue
    f = discharge_features(pd.read_csv(p))
    rows.append({"battery_id": r.battery_id, "n": r.n, "uid": r.uid, "capacity": r.Capacity,**f, "Re": r.Re_last, "Rct": r.Rct_last})

feat = pd.DataFrame(rows)
feat.to_csv(ROOT / "results" / "features.csv", index=False)
print(feat.groupby("battery_id").size())
print(feat.isna().sum())

cols = ["duration", "t_3v5", "temp_mean", "v_at_600s", "Re", "Rct"]
fig, axes = plt.subplots(3, 2, figsize=(10, 9), sharex=True)
for ax, c in zip(axes.ravel(), cols):
    for b, g in feat.groupby("battery_id"):
        ax.plot(g["n"], g[c], label=b)
    ax.set_ylabel(c)
for ax in axes[-1]: ax.set_xlabel("Discharge number")
axes[0, 0].legend(fontsize=7)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "features.png", dpi=150)