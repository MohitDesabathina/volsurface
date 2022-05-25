import pytest
from engine import *

def test_fourier():
    prices=heston()
    np.testing.assert_allclose(prices,heston(300),atol=1e-9,rtol=0)
    assert (np.diff(prices)<0).all()
    np.testing.assert_allclose(black(invert(prices)),prices,atol=1e-11)

