"""Opt-in true DANCo backend with bounded, process-local calibration cache.
Never impute or substitute another estimator. Backend test doubles are not validation.
"""
from collections import OrderedDict,Counter
from copy import deepcopy
from contextlib import redirect_stdout
from dataclasses import dataclass
from importlib.metadata import version
import math,time,json,sys
import numpy as np

@dataclass(frozen=True)
class Config:
    dimension:int=5
    tau:int=1
    k:int=10
    seed:int=740024
    cache_size:int=16
    include_in_tlog:bool=False
    def __post_init__(self):
        if self.dimension<2 or self.tau<1 or self.k<2 or self.cache_size<0:raise ValueError('invalid DANCo configuration')

class Danco:
    def __init__(self, config=Config(), backend=None):
        self.config=config;self.cache=OrderedDict();self.status=Counter();self.times=[]
        if backend is None:
            from skdim.id import DANCo
            self.backend=DANCo;self.backend_version=version('scikit-dimension')
        else:self.backend=backend;self.backend_version='TEST_DOUBLE'
    def invalid(self,status):
        self.last_status=status
        self.status[status]+=1;return float('nan')
    def cloud(self,x):
        c=self.config;x=np.asarray(x,dtype=float)
        if x.ndim!=2 or x.shape[1]<2 or len(x)<=c.k+1:return self.invalid('insufficient')
        if not np.isfinite(x).all():return self.invalid('nonfinite')
        if np.all(x==x[0]):return self.invalid('constant')
        if len(np.unique(x,axis=0))!=len(x):return self.invalid('duplicate_points')
        key=(self.backend_version,len(x),x.shape[1],c.k,c.seed,'DANCo',True)
        hit=key in self.cache;cal=deepcopy(self.cache[key]) if hit else None
        if hit:self.cache.move_to_end(key)
        t=time.perf_counter()
        try:
            fitted=self.backend(k=c.k,D=x.shape[1],random_state=c.seed,ver='DANCo',fractal=True,calibration_data=cal).fit(x)
            val=float(fitted.dimension_)
            data=getattr(fitted,'calibration_data_',None)
            if data is None:data=getattr(fitted,'calibration_data',None)
            if c.cache_size and isinstance(data,dict) and data.get('N')==len(x) and data.get('k')==c.k and data.get('maxdim',0)>=x.shape[1]:
                self.cache[key]=deepcopy(data);self.cache.move_to_end(key)
                while len(self.cache)>c.cache_size:self.cache.popitem(last=False)
            if not math.isfinite(val) or not 0<val<=x.shape[1]+1:return self.invalid('invalid_output')
            self.last_status='ok'
            self.status['ok']+=1;return val
        except Exception as exc:
            return self.invalid('backend_error:'+type(exc).__name__)
        finally:self.times.append({'n':len(x),'dimension':x.shape[1],'hit':hit,'seconds':time.perf_counter()-t})
    def series(self,x):
        c=self.config;x=np.asarray(x,dtype=float)
        if x.ndim!=1 or len(x)-(c.dimension-1)*c.tau<=c.k+1:return self.invalid('insufficient')
        if not np.isfinite(x).all():return self.invalid('nonfinite')
        n=len(x)-(c.dimension-1)*c.tau
        return self.cloud(np.column_stack([x[i*c.tau:i*c.tau+n] for i in range(c.dimension)]))

def enable(module,config=Config(),backend=None):
    """Activate on an isolated loaded legacy module; no source rewrite.
    Keep DANCo outside the inherited T_log dimension composite by default.
    """
    estimator=Danco(config,backend)
    def est_danco_enabled(x):return estimator.series(x)
    if sum(n=='Danco' for n,_,_ in module.ESTIMATORS)!=1:raise ValueError('unexpected legacy registry')
    module.est_danco=est_danco_enabled
    module.ESTIMATORS=[(n,est_danco_enabled,config.include_in_tlog) if n=='Danco' else (n,f,d) for n,f,d in module.ESTIMATORS]
    module.UNIQUE_ESTIMATORS=module._unique_estimators()
    module.DIMENSION_NAMES={n for n,_,d in module.ESTIMATORS if d}
    module.UNIQUE_DIMENSION_NAMES={n for n,_,d in module.UNIQUE_ESTIMATORS if d}
    assert len(module.ESTIMATORS)==29
    return estimator

def benchmark(seed=740024):
    rng=np.random.default_rng(seed);cold=Danco(Config(seed=seed,cache_size=0));warm=Danco(Config(seed=seed));rows=[]
    for N in (64,128,512):
        for d in (1,2,3,5):
            for rep in range(3):
                q,_=np.linalg.qr(rng.normal(size=(5,d)));x=rng.uniform(-1,1,size=(N,d))@q.T
                a=cold.cloud(x);b=warm.cloud(x)
                rows.append({'N':N,'truth':d,'replicate':rep,'cold':a if math.isfinite(a) else None,'cached':b if math.isfinite(b) else None,'cold_status':cold.last_status,'cached_status':warm.last_status,'equal':math.isfinite(a) and math.isfinite(b) and math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)})
    return {'backend_version':warm.backend_version,'seed':seed,'rows':rows,'cold_times':cold.times,'cached_times':warm.times,'cold_status':dict(cold.status),'cached_status':dict(warm.status)}
if __name__ == '__main__':
    with redirect_stdout(sys.stderr):
        report = benchmark()
    print(json.dumps(report, indent=2, allow_nan=False))
