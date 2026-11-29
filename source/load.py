import pandas as pd

BATTERIES = ["B0005", "B0006", "B0007", "B0018"]

def load_metadata(path="data/raw/metadata.csv"):
    md = pd.read_csv(path)
    for c in ["Capacity", "Re", "Rct"]:
        md[c] = pd.to_numeric(md[c], errors="coerce")
    md = md[md["battery_id"].isin(BATTERIES)].sort_values("uid").reset_index(drop=True)
    return md

def discharges(md):
    d = md[md["type"] == "discharge"].copy()
    d["n"] = d.groupby("battery_id").cumcount() + 1
    return d