"""Opt-in reference DANCo adapter; missing dependency must not be disguised."""
import numpy as np

def estimate_cloud(cloud, seed=724, neighbors=10):
    from skdim.id import DANCo
    x=np.asarray(cloud,dtype=float)
    if x.ndim!=2 or not np.isfinite(x).all() or len(x)<=neighbors or len(np.unique(x,axis=0))!=len(x) or np.linalg.matrix_rank(x-x.mean(axis=0))==0:
        return float('nan')
    return float(DANCo(k=neighbors,D=x.shape[1],random_state=seed).fit(x).dimension_)

def estimate_series(x, dimension=5, tau=1, seed=724):
    x=np.asarray(x,dtype=float)
    if x.ndim!=1 or dimension<2 or tau<1 or not np.isfinite(x).all() or len(x)<(dimension-1)*tau+12:
        return float('nan')
    cloud=np.column_stack([x[i*tau:len(x)-(dimension-1-i)*tau] for i in range(dimension)])
    return estimate_cloud(cloud,seed)

def validate(seed=724):
    rng=np.random.default_rng(seed); rows=[]
    for d in (1,2,3,5):
        for rep in range(5):
            q,_=np.linalg.qr(rng.normal(size=(8,d)))
            cloud=rng.uniform(-1,1,size=(512,d))@q.T
            value=estimate_cloud(cloud,seed+rep)
            rows.append({'dimension':d,'replicate':rep,'estimate':value,'absolute_error':abs(value-d)})
    return rows

if __name__=='__main__':
    import json
    print(json.dumps(validate(),indent=2,allow_nan=False))
