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

def test_wings_and_locations():
    for trim in (0,4):
        out=analyze(trim=trim)
        for m in out["models"].values():
            assert (m["wing"] is None)==(trim==0)
            assert m["error"]**2==pytest.approx(((21-2*trim)*m["interior"]**2+2*trim*(m["wing"] or 0)**2)/21)
            assert abs(m["worst"]["error"])>=m["error"]
    v=np.full((6,21),.2)
    assert not diagnostics(v)["flags"]
    v[2,10]=.7
    flags=diagnostics(v)["flags"]
    assert any(r["kind"]=="Butterfly" and r["strike"]==1 and r["start"]==T[2] for r in flags)
    assert any(r["kind"]=="Calendar" and r["strike"]==1 and r["end"]==T[3] for r in flags)
    v[0,0]=np.nan
    with pytest.raises(ValueError):
        diagnostics(v)


def test_sparse():
    a=analyze(noise=0,trim=0)
    b=analyze(noise=25,trim=5)
    assert a['truth']==b['truth'] and b['quotes']==66
    for name,m in a['models'].items():
        assert m['error']<100
        assert 0<b['models'][name]['error']<500
        assert np.min(m['vol'])>0

def test_sabr_limit():
    assert sabr([.2,0,0],1)[10]==pytest.approx(.2)
    assert np.allclose(sabr([.2,0,0],1),.2)
