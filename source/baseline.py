import numpy as np
from step4 import THRESH

WINDOW = 10
RUL_CAP = 200

def baseline_rul(cap, N, window=WINDOW, thresh=THRESH):
    """Fit a line to the capacities of discharges N-window+1 .. N (only the past),
    find where it reaches thresh*c0 and return that cycle minus N (not below 0).
    Returns (prediction, slope)."""
    c0 = cap[:3].mean()
    n = np.arange(N - window + 1, N + 1)
    y = cap[N - window:N]
    slope, intercept = np.polyfit(n, y, 1)
    if slope >= 0:
        return float(RUL_CAP), slope
    n_cross = (thresh * c0 - intercept) / slope
    return float(np.clip(n_cross - N, 0.0, RUL_CAP)), slope