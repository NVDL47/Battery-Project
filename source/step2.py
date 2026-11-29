import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

fig, axes = plt.subplots(3, 1, sharex=True, figsize=(7, 8))
for name in ["05122", "05734"]:
    path = ROOT / "data" / "sample" / f"{name}.csv"
    if not path.exists():
        print(name, "not found, skipping"); continue
    d = pd.read_csv(path)
    t = d["Time"].to_numpy()
    i = d["Current_measured"].to_numpy()
    dur = np.ptp(t[i < -0.5])
    print(f"{name}: rows={len(d)}, median dt={np.median(np.diff(t)):.2f} s, "f"duration={dur:.0f} s")
    print("   Current_load first/median:", d["Current_load"].iloc[0], d["Current_load"].median(), "| Current_measured median (discharge):", np.median(i[i < -0.5]))
    print("   last voltage:", d["Voltage_measured"].iloc[-3:].round(3).tolist(), "last time:", t[-1])
    for ax, col, lab in zip(axes, ["Voltage_measured", "Current_measured", "Temperature_measured"], ["Voltage (V)", "Current (A)", "Temperature (°C)"]):
        ax.plot(t, d[col], label=name); ax.set_ylabel(lab)
axes[-1].set_xlabel("Time (s)"); axes[0].legend()
fig.savefig(ROOT / "figures" / "two_discharges.png", dpi=150)