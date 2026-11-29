import numpy as np, pandas as pd, pytest
from capacity import capacity_ah
from load import load_metadata

def test_constant_current():
    t = np.linspace(0, 1800, 1801)
    i = np.full_like(t, -2.0)
    assert capacity_ah(t, i) == pytest.approx(1.0)

def test_uneven_time_step():
    t = np.array([0, 100, 700, 1000, 1800], dtype=float)
    i = np.full_like(t, -2.0)
    assert capacity_ah(t, i) == pytest.approx(1.0)

def test_real_file_matches_metadata():
    md = load_metadata()
    ref = md.loc[md["filename"] == "05122.csv", "Capacity"].iloc[0]
    d = pd.read_csv("data/sample/05122.csv")
    cap = capacity_ah(d["Time"].to_numpy(), d["Current_measured"].to_numpy())
    assert cap == pytest.approx(ref, rel=0.005)