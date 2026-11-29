"""Estimator-by-estimator synthetic benchmark; timing is descriptive, unshared callable costs."""
import json,time,math
from pathlib import Path
import numpy as np
from .v718 import load,clean
from .v725 import zscore
SEED=752029
KINDS=('zero','constant','ramp','reverse_ramp','sine','normal','geometric','ar1','brownian','logistic')
# For ideal delay-cloud supports only; not a common target for all 29 estimators.
DIMS={'CorrelationD2':2,'GrassbergerProcaccia':4,'InformationD1':2,'LevinaBickel':2,'TwoNN':2,'PCA_Participation':3,'LocalPCA':5}
def signal(kind,n,rep):
    rng=np.random.default_rng(np.random.SeedSequence([SEED,KINDS.index(kind),rep]));i=np.arange(n,dtype=float)
    if kind=='zero':return i*0
    if kind=='constant':return i*0+7
    if kind=='ramp':return i
    if kind=='reverse_ramp':return -i
    if kind=='sine':return np.sin(i*math.sqrt(2)+rep)
    if kind=='normal':return rng.normal(size=n)
    if kind=='geometric':return rng.geometric(.5,size=n).astype(float)
    if kind=='brownian':return rng.normal(size=n).cumsum()
    if kind=='ar1':
        x=rng.normal(size=n+256)
        for j in range(1,len(x)):x[j]+=.85*x[j-1]
        return x[-n:]
    if kind=='logistic':
        x=float(rng.uniform(.1,.9));a=[]
        for j in range(n+256):
            x=4*x*(1-x)
            if j>=256:a.append(x)
        return np.array(a)
    raise ValueError(kind)
def run():
    m=load();rows=[]
    for kind in KINDS:
        for rep in range(4):
            for n in (48,96,128,256,512):
                raw=signal(kind,n,rep);z=zscore(raw);values=m.apply_estimators(z);times={};direct={}
                for name,fn,_ in m.ESTIMATORS:
                    t=time.perf_counter()
                    try:v=float(fn(z))
                    except Exception:v=float('nan')
                    times[name]=time.perf_counter()-t;direct[name]=v
                rows.append(clean(dict(kind=kind,rep=rep,n=n,raw=raw,values=values,direct=direct,times=times,constant=bool(np.all(raw==raw[0])),monotone=bool(np.all(np.diff(raw)>=0) or np.all(np.diff(raw)<=0)))))
    names=list(rows[0]['values']);summary={}
    for name in names:
        groups={}
        for kind in KINDS:
            for n in (48,96,128,256,512):
                rr=[r for r in rows if r['kind']==kind and r['n']==n];v=[r['values'][name] for r in rr if r['values'][name] is not None]
                groups[f'{kind}/{n}']=dict(n=len(v),median=float(np.median(v)) if v else None,min=min(v) if v else None,max=max(v) if v else None,median_seconds=float(np.median([r['times'][name] for r in rr])))
        summary[name]=groups
    # No shared target for graph roughness, participation ratios, entropy proxies, Lyapunov etc.
    dimension={}
    for name,d in DIMS.items():
        dimension[name]={}
        for kind,target in [('ramp',1),('normal',d),('sine',1)]:
            v=[r['values'][name] for r in rows if r['kind']==kind and r['n']==512 and r['values'][name] is not None]
            dimension[name][kind]=dict(ideal_support_dimension=target,n=len(v),median=float(np.median(v)) if v else None,above_embedding=sum(a>d+1e-8 for a in v))
    out=dict(seed=SEED,series=len(rows),estimator_slots=len(rows)*29,finite=sum(v is not None for r in rows for v in r['values'].values()),summary=summary,dimension=dimension,scope='Delay-cloud support dimension is not the same estimand as PCA effective rank or fixed-bin entropy. Timings direct call without shared graph cache; deterministic constant/ramp replicates are not independent.')
    Path('results/v752_755.jsonl').write_text(''.join(json.dumps(r,allow_nan=False)+'\n' for r in rows));Path('results/v752_755_summary.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':run()
