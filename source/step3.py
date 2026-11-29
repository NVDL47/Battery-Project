import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from pathlib import Path
from load import load_metadata, discharges
from capacity import capacity_ah

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
BATTERY = "B0005"

index = {p.name: p for p in RAW.rglob("*.csv")}

dis = discharges(load_metadata())
dis = dis[dis["battery_id"] == BATTERY]

rows = []
for r in dis.itertuples():
    p = index.get(r.filename)
    if p is None:
        print("missing file:", r.filename); continue
    d = pd.read_csv(p)
    c = capacity_ah(d["Time"].to_numpy(), d["Current_measured"].to_numpy())
    rows.append((r.n, r.filename, c, r.Capacity))

res = pd.DataFrame(rows, columns=["n", "filename", "cap_int", "cap_meta"])
res["rel_err"] = (res["cap_int"] - res["cap_meta"]) / res["cap_meta"]
res.to_csv(ROOT / "results" / f"capacity_check_{BATTERY}.csv", index=False)
print(f"{len(res)} discharges of {BATTERY}")
print("relative error: mean %.3f%%, max abs %.3f%%" % (100 * res.rel_err.mean(), 100 * res.rel_err.abs().max()))

fig, ax = plt.subplots()
ax.scatter(res.cap_meta, res.cap_int, s=10)
lim = [res.cap_meta.min(), res.cap_meta.max()]
ax.plot(lim, lim, "k--", lw=1, label="y = x")
ax.set_xlabel("Metadata capacity (Ah)"); ax.set_ylabel("Integrated capacity (Ah)")
ax.set_title(BATTERY); ax.legend()
fig.savefig(ROOT / "figures" / f"capacity_check_{BATTERY}.png", dpi=150)