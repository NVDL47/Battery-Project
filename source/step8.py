import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import LeaveOneGroupOut
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor

ROOT = Path(__file__).resolve().parent.parent
ds = pd.read_csv(ROOT / "results" / "dataset.csv")
base = pd.read_csv(ROOT / "results" / "baseline.csv")[["battery_id", "N", "pred_baseline"]]
ds = ds.merge(base, on=["battery_id", "N"])

SIG = ["duration", "t_3v5", "temp_mean", "v_at_600s"]
FEATURE_SETS = {
    "signal":         SIG + ["Re", "Rct", "N"],
    "signal_rel":     [c + "_rel" for c in SIG] + ["Re", "Rct", "N"],
    "signal_rel+cap": [c + "_rel" for c in SIG] + ["Re", "Rct", "N", "cap_rel"],
}
MODELS = {
    "ridge":  lambda: make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
    "forest": lambda: make_pipeline(StandardScaler(), RandomForestRegressor(n_estimators=300, min_samples_leaf=2, random_state=0)),
}

def mae(y, p):  return float(np.mean(np.abs(y - p)))
def rmse(y, p): return float(np.sqrt(np.mean((y - p) ** 2)))

y = ds["RUL"].to_numpy(); groups = ds["battery_id"].to_numpy()
metrics, preds = [], []

for b, g in ds.groupby("battery_id"):
    metrics.append(dict(model="baseline", features="capacity line", battery=b, train_mae=np.nan, test_mae=mae(g.RUL, g.pred_baseline), train_rmse=np.nan, test_rmse=rmse(g.RUL, g.pred_baseline)))
    preds += [dict(model="baseline", features="capacity line", battery_id=b, N=n, RUL=r, pred=p)
    for n, r, p in zip(g.N, g.RUL, g.pred_baseline)]

for fs_name, cols in FEATURE_SETS.items():
    X = ds[cols].to_numpy()
    for m_name, make in MODELS.items():
        for tr, te in LeaveOneGroupOut().split(X, y, groups):
            model = make().fit(X[tr], y[tr])
            p_tr = np.clip(model.predict(X[tr]), 0, None)
            p_te = np.clip(model.predict(X[te]), 0, None)
            b = groups[te][0]
            metrics.append(dict(model=m_name, features=fs_name, battery=b, train_mae=mae(y[tr], p_tr), test_mae=mae(y[te], p_te), train_rmse=rmse(y[tr], p_tr), test_rmse=rmse(y[te], p_te)))
            preds += [dict(model=m_name, features=fs_name, battery_id=b, N=n, RUL=r, pred=p)
            for n, r, p in zip(ds.N.to_numpy()[te], y[te], p_te)]

M = pd.DataFrame(metrics); P = pd.DataFrame(preds)
M.to_csv(ROOT / "results" / "loo_metrics.csv", index=False)
P.to_csv(ROOT / "results" / "loo_predictions.csv", index=False)

pd.set_option("display.width", 200)
print(M.pivot_table(index=["model", "features"], columns="battery", values="test_mae").round(1).assign(mean=lambda t: t.mean(axis=1).round(1)))
print()
print(M.groupby(["model", "features"])[["train_mae", "test_mae", "train_rmse", "test_rmse"]].mean().round(1))