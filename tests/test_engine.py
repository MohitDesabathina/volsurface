import pytest
from engine import *

def test_fourier():
    prices=heston()
    np.testing.assert_allclose(prices,heston(300),atol=1e-9,rtol=0)
    assert (np.diff(prices)<0).all()
    np.testing.assert_allclose(black(invert(prices)),prices,atol=1e-11)

def test_inversion():
    calls=black(.2)
    assert calls[3,10]==pytest.approx(.07965567455)
    assert np.max(abs(invert(calls)-.2))<1e-9
    for bad in [np.nan,0.,1.,-.01]:
        with pytest.raises(ValueError):
            invert(np.full_like(calls,bad))

def test_dupire_and_flags():
    vol=np.full((6,21),.2)
    d=diagnostics(vol)
    assert d['local'][3][10]==pytest.approx(.2)
    assert np.allclose(d['forward'],.2)
    assert d['butterfly']==d['calendar']==0
    vol[2,10]=.7
    d=diagnostics(vol)
    assert d['calendar'] and d['butterfly'] and d['forward'][2][10] is None

