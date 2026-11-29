import matplotlib.pyplot as plt
from load import load_metadata, discharges

md = load_metadata()
print(md.columns.tolist())
print(md.groupby(["battery_id", "type"]).size().unstack())
dis = discharges(md)
print(dis["Capacity"].isna().groupby(dis["battery_id"]).sum())

fig, ax = plt.subplots()
for b, g in dis.groupby("battery_id"):
    ax.plot(g["n"], g["Capacity"], label=b)
ax.set_xlabel("Discharge number"); ax.set_ylabel("Capacity (Ah)"); ax.legend()
fig.savefig("figures/capacity_vs_cycle.png", dpi=150)