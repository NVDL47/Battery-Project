import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor

ROOT = Path(__file__).resolve().parent.parent
FEATURES = "signal_rel"
HELD_OUT = "B0006"
CRITERION = 0.10
YMAX = 120

P = pd.read_csv(ROOT / "results" / "loo_predictions.csv")
ds = pd.read_csv(ROOT / "results" / "dataset.csv")

lifetime = (ds["N"] + ds["RUL"]).groupby(ds["battery_id"]).first().mean()
limit = CRITERION * lifetime
print(f"typical lifetime = {lifetime:.1f} cycles, criterion = MAE < {limit:.1f} cycles")

P["abs_err"] = (P["pred"] - P["RUL"]).abs()
curves = [("baseline", "capacity line"), ("ridge", FEATURES), ("forest", FEATURES)]
fig, axes = plt.subplots(1, 3, figsize=(14, 4), sharey=True)
for ax, (m, f) in zip(axes, curves):
    sub = P[(P.model == m) & (P.features == f)]
    per = sub.pivot_table(index="N", columns="battery_id", values="abs_err")
    mean = per.mean(axis=1)
    for b in per.columns:
        ax.plot(per.index, per[b], lw=0.8, alpha=0.7, label=b)
    ax.plot(mean.index, mean, "k", lw=2.5, label="mean")
    ax.axhline(limit, color="r", ls="--", lw=1)
    ax.set_title(m); ax.set_xlabel("Observation point N"); ax.set_ylim(0, YMAX)
    ok = (mean < limit)[::-1].cummin()[::-1]
    first = ok[ok].index.min() if ok.any() else None
    print(f"{m:9s}: smallest N with mean MAE below the limit from then on: {first}")
axes[0].set_ylabel("MAE (cycles)"); axes[0].legend(fontsize=7)
fig.tight_layout(); fig.savefig(ROOT / "figures" / "mae_vs_N.png", dpi=150)

fig, ax = plt.subplots(figsize=(5, 5))
for m, f in curves:
    s = P[(P.model == m) & (P.features == f) & (P.battery_id == HELD_OUT)]
    ax.scatter(s.RUL, s.pred, s=20, label=m)
lim = [0, ax.get_xlim()[1]]
ax.plot(lim, lim, "k--", lw=1)
ax.set_xlabel("True RUL (cycles)"); ax.set_ylabel("Predicted RUL"); ax.set_title(f"held-out {HELD_OUT}"); ax.legend()
fig.tight_layout(); fig.savefig(ROOT / "figures" / "pred_vs_true_heldout.png", dpi=150)

SIG = ["duration", "t_3v5", "temp_mean", "v_at_600s"]
cols = [c + "_rel" for c in SIG] + ["Re", "Rct", "N"]
groups = {"duration": ["duration_rel"], "t_3v5": ["t_3v5_rel"], "temp_mean": ["temp_mean_rel"], "v_at_600s": ["v_at_600s_rel"], "impedance (Re+Rct)": ["Re", "Rct"], "N": ["N"]}
X, y, g = ds[cols].to_numpy(), ds["RUL"].to_numpy(), ds["battery_id"].to_numpy()
imps = []
for tr, te in LeaveOneGroupOut().split(X, y, g):
    pipe = make_pipeline(StandardScaler(), RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=0)).fit(X[tr], y[tr])
    imps.append(pipe[-1].feature_importances_)
imp = pd.Series(np.mean(imps, axis=0), index=cols)
grouped = pd.Series({k: imp[v].sum() for k, v in groups.items()}).sort_values()
print(grouped.round(3))
fig, ax = plt.subplots(figsize=(6, 3.5))
grouped.plot.barh(ax=ax); ax.set_xlabel("Forest importance (sum per feature)")
fig.tight_layout(); fig.savefig(ROOT / "figures" / "forest_importance.png", dpi=150)

print("\nmean MAE per N (primary feature set), and how many batteries contribute")
Pm = P[(P.model == "baseline") | (P.features == FEATURES)]
tab = Pm.pivot_table(index="N", columns="model", values="abs_err")
tab["n_batteries"] = Pm[Pm.model == "ridge"].groupby("N").battery_id.nunique()
print(tab.round(1).to_string())
common = tab[tab.n_batteries == tab.n_batteries.max()]
print("N <= %d (all %d batteries present): mean MAE over these N" % (common.index.max(), tab.n_batteries.max()))
print(common[["baseline", "ridge", "forest"]].mean().round(1).to_string())