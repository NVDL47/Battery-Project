import numpy as np
from scipy.integrate import trapezoid

def capacity_ah(t, i):
    m = i < -0.5
    return trapezoid(-i[m], t[m]) / 3600