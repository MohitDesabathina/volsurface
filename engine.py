"""Normalized calls, unit discount and zero carry."""
import numpy as np
from functools import lru_cache
from scipy.special import ndtr, roots_legendre
from scipy.optimize import least_squares

T=np.array([.25,.5,.75,1.,1.5,2.])
X=np.linspace(-.2,.2,21)
K=np.exp(X)

def black(vol):
    s=vol*np.sqrt(T[:,None])
    d=-X/s+s/2
    return ndtr(d)-K*ndtr(d-s)

