import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
from load import load_metadata, discharges

ROOT = Path(__file__).resolve().parent.parent
THRESH = 0.8
GUARD = 2

def eol_cycle(cap, thresh=THRESH, guard=GUARD):
    """Discharge number of the first of `guard` consecutive cycles below thresh*c0.
    Returns (c0, eol) with eol = None if the battery never gets there."""
    c0 = cap[:3].mean()
    below = cap < thresh * c0
    for k in range(len(cap) - guard + 1):
        if below[k:k + guard].all():
            return c0, k + 1
    return c0, None

if __name__ == "__main__":
    dis = discharges(load_metadata())
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True)
    for ax, (b, g) in zip(axes.ravel(), dis.groupby("battery_id")):
        cap = g["Capacity"].to_numpy(); n = g["n"].to_numpy()
        c0, eol = eol_cycle(cap)
        naive = int(n[np.argmax(cap < THRESH * c0)]) if (cap < THRESH * c0).any() else None
        under14 = (cap < 1.4).any()
        print(f"{b}: c0={c0:.3f} Ah, 80%={THRESH*c0:.3f}, EOL(guard)={eol}, "f"naive first dip={naive}, last cycle={n[-1]}, crosses 1.4 Ah: {under14}")
        ax.plot(n, cap)
        ax.axhline(THRESH * c0, color="r", ls="--", label="80% of c0")
        ax.axhline(1.4, color="gray", ls=":", label="1.4 Ah")
        if eol: 
            ax.axvline(eol, color="k", lw=1, label=f"EOL = {eol}")
        ax.set_title(b); ax.set_ylabel("Capacity (Ah)"); ax.legend(fontsize=7)
    for ax in axes[1]: 
        ax.set_xlabel("Discharge number")
    fig.tight_layout()
    fig.savefig(ROOT / "figures" / "eol.png", dpi=150)