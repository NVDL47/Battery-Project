import numpy as np
import pandas as pd
from scipy.signal import medfilt

I_MIN = -0.5
V_TARGET = 3.5
T_FIXED = 600.0

def discharge_features(d):
    """Features of one discharge, defined by time or voltage, never by row index.
    Times are counted from the first sample of the discharge phase."""
    t = d["Time"].to_numpy()
    v = medfilt(d["Voltage_measured"].to_numpy(), 5)
    i = d["Current_measured"].to_numpy()
    T = d["Temperature_measured"].to_numpy()
    m = i < I_MIN
    t0 = t[m][0]
    tt, vv = t[m] - t0, v[m]

    k = np.argmax(vv <= V_TARGET)
    if vv[k] > V_TARGET:
        t35 = np.nan
    else:
        t35 = np.interp(V_TARGET, [vv[k], vv[k - 1]], [tt[k], tt[k - 1]]) if k > 0 else tt[0]
    return {
        "duration": tt[-1],
        "t_3v5": t35,
        "temp_mean": T[m].mean(),
        "v_at_600s": np.interp(T_FIXED, tt, vv),
    }

def add_impedance(dis_md, all_md):
    """Latest Re and Rct measured before each discharge, carried forward by uid."""
    imp = all_md[all_md["type"] == "impedance"][["battery_id", "uid", "Re", "Rct"]]
    out = []
    for b, g in dis_md.groupby("battery_id"):
        gi = imp[imp["battery_id"] == b].dropna(subset=["Re", "Rct"]).sort_values("uid")
        merged = pd.merge_asof(g.sort_values("uid"), gi[["uid", "Re", "Rct"]].rename(columns={"Re": "Re_last", "Rct": "Rct_last"}), on="uid", direction="backward")
        out.append(merged)
    return pd.concat(out)