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

def invert(c):
    if not np.all(np.isfinite(c)&(c>np.maximum(1-K,0))&(c<black(5.))):
        raise ValueError("price bounds")
    lo,hi=0.,5.
    for _ in range(40):
        mid=(lo+hi)/2
        low=black(mid)<c
        lo=np.where(low,mid,lo)
        hi=np.where(low,hi,mid)
    return (lo+hi)/2

def heston(order=180):
    # Fourier probabilities under the share and cash measures.
    u,w=roots_legendre(order)
    u=(1+u)*120
    w=w*120
    def probability(shift):
        z=u-shift*1j
        b=1.8+.65*.35*1j*z
        d=np.sqrt(b*b+.35**2*(z*z+1j*z))
        g=(b-d)/(b+d)
        e=np.exp(-d*T[:,None])
        C=1.8*.04/.35**2*((b-d)*T[:,None]-2*np.log((1-g*e)/(1-g)))
        D=(b-d)/.35**2*(1-e)/(1-g*e)
        return .5+((np.exp(C+.05*D)*w/(1j*u))@np.exp(-1j*u[:,None]*X)).real/np.pi
    return probability(1)-K*probability(0)

def svi(p,t):
    a,b,r,m,s=p
    return np.sqrt((a+b*(r*(X-m)+np.hypot(X-m,s)))/t)

def ssvi(p):
    rho,eta,gamma=p[:3]
    theta=np.cumsum(p[3:])[:,None]
    z=eta*theta**(-gamma)*X
    return np.sqrt(.5*theta*(1+rho*z+np.sqrt((z+rho)**2+1-rho*rho))/T[:,None])

def sabr(p,t):
    # Hagan lognormal approximation, beta = 1.
    a,r,v=p
    z=-v*X/a
    chi=np.log((np.sqrt(1-2*r*z+z*z)+z-r)/(1-r))
    return a*np.divide(z,chi,out=np.ones_like(z),where=abs(z)>1e-8)*(1+t*(r*v*a/4+(2-3*r*r)*v*v/24))

def fit(f,y,keep,p,lo,hi):
    def residual(a):
        diff=(f(a)[...,keep]-y[...,keep]).ravel()
        # Weak regularization resolves near-equivalent raw SVI wing parameters.
        if len(a)==5:
            return np.r_[diff,.001*(a-p)]
        return diff
    res=least_squares(residual,p,bounds=(lo,hi),max_nfev=1200,x_scale="jac")
    if not res.success:
        raise ValueError("fit failed")
    return f(res.x)

def diagnostics(vol):
    vol=np.asarray(vol,dtype=float)
    if vol.shape!=(len(T),len(K)) or not np.isfinite(vol).all() or np.any(vol<=0):
        raise ValueError("Expected positive finite volatility on every grid node")
    calls=black(vol)
    slopes=np.diff(calls)/np.diff(K)
    convexity=np.diff(slopes)
    butterfly=convexity < -1e-10
    W=T[:,None]*vol**2
    dt=np.diff(W,axis=0)/np.diff(T)[:,None]
    slope=np.gradient(W,X,axis=1,edge_order=2)
    curvature=np.gradient(slope,X,axis=1,edge_order=2)
    density=(1-X*slope/(2*W))**2-.25*(.25+1/W)*slope**2+.5*curvature
    speed=np.gradient(W,T,axis=0)
    def values(a):
        return [[float(np.sqrt(v)) if v>=0 and np.isfinite(v) else None for v in row] for row in a]
    local=np.divide(speed,density,out=np.full_like(W,np.nan),where=density>1e-9)
    local[[0,-1]]=np.nan
    local[:,[0,-1]]=np.nan
    flags=[]
    for name,grid,offset in (("Butterfly",convexity,1),("Calendar",dt,0),
                              ("Increasing call",-slopes,0),("Slope below −1",slopes+1,0)):
        for i,j in np.argwhere(grid < -1e-10):
            flags.append(dict(kind=name,start=float(T[i]),end=float(T[i+int(name=="Calendar")]),
                strike=float(K[j+offset]),left=float(K[j]),
                right=float(K[j+(0 if name=="Calendar" else 1+offset)]),margin=float(grid[i,j])))
    return dict(flags=flags,butterfly=int(butterfly.sum()),calendar=int((dt < -1e-10).sum()),
                local=values(local),forward=values(dt))


@lru_cache(maxsize=1)
def reference_grid():
    grid=invert(heston())
    grid.setflags(write=False)
    return grid

def analyze(seed=15,noise=10,trim=2):
    if not isinstance(trim,int) or not 0<=trim<=5 or not 0<=noise<=25:
        raise ValueError("Invalid noise or trim")
    truth=reference_grid()
    obs=truth+np.random.default_rng(seed).normal(size=truth.shape)*noise/10000
    keep=np.abs(np.arange(21)-10)<=10-trim
    def slices(fn,p,lo,hi):
        return np.array([fit(lambda a:fn(a,t),y,keep,p,lo,hi) for t,y in zip(T,obs)])
    models={
        "SSVI":fit(ssvi,obs,keep,[-.5,1,.4,*np.diff(np.r_[0,T*.04])],
                   [-.98,.01,.01]+[1e-6]*6,[.98,5,.9]+[.3]*6),
        "SVI":slices(svi,[.004,.05,-.5,0,.15],[0,.001,-.99,-1,.005],[.5,3,.99,1,2]),
        "SABR":slices(sabr,[.2,-.6,.5],[.05,-.95,.01],[.5,.95,1.5])}
    def score(v):
        errors=1e4*(v-truth)
        def rmse(mask):
            return float(np.sqrt(np.mean(errors[:,mask]**2))) if mask.any() else None
        i,j=np.unravel_index(np.abs(errors).argmax(),errors.shape)
        return dict(vol=v.tolist(),fit=float(np.mean((v[:,keep]-obs[:,keep])**2)**.5*1e4),
            wing=rmse(~keep),interior=rmse(keep),
            worst=dict(year=float(T[i]),strike=float(K[j]),error=float(errors[i,j]),held=bool(not keep[j])),
            error=float(np.mean((v-truth)**2)**.5*1e4),**diagnostics(v))
    return dict(times=T.tolist(),strikes=K.tolist(),quotes=int(keep.sum()*6),
                truth=truth.tolist(),models={name:score(v) for name,v in models.items()})
