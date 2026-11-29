import numpy as np
import pandas as pd
from pathlib import Path
from load import load_metadata, discharges
from step4 import eol_cycle

ROOT = Path(__file__).resolve().parent.parent
SIGNAL = ["duration", "t_3v5", "temp_mean", "v_at_600s"]
N_START, STEP = 20, 10
LAST_K = 3

def build(feat, caps):
    """One row per (battery, N). A row may only use cycles with n <= N."""
    rows = []
    for b, g in feat.groupby("battery_id"):
        g = g.sort_values("n")
        cap = caps[b]
        c0, eol = eol_cycle(cap)
        for N in range(N_START, eol, STEP):
            past = g[g["n"] <= N]
            last, first = past.tail(LAST_K), past.head(LAST_K)
            row = {"battery_id": b, "N": N, "RUL": eol - N}
            for c in SIGNAL:
                row[c] = last[c].mean()
                row[c + "_rel"] = last[c].mean() / first[c].mean()
            row["Re"], row["Rct"] = past["Re"].iloc[-1], past["Rct"].iloc[-1]
            row["cap_last3"] = cap[N - LAST_K:N].mean()
            row["cap_rel"] = row["cap_last3"] / c0
            rows.append(row)
    return pd.DataFrame(rows)

if __name__ == "__main__":
    feat = pd.read_csv(ROOT / "results" / "features.csv")
    dis = discharges(load_metadata())
    caps = {b: g.sort_values("n")["Capacity"].to_numpy() for b, g in dis.groupby("battery_id")}
    ds = build(feat, caps)
    ds.to_csv(ROOT / "results" / "dataset.csv", index=False)
    print(ds.groupby("battery_id").size())
    print(ds.isna().sum()[lambda s: s > 0])