"""128 paired independent starts; raw values, all 29 direct estimators, shuffled control."""
import json,math,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from random import Random
import numpy as np
from .v718 import load,clean
from .v725 import fluxes,zscore
from .v744_audit import holm
from scipy.stats import wilcoxon
SEED=746029; PATHS=128

def worker(job):
    i,n=job;m=load();rows=[]
    for j,(f,raw) in enumerate(fluxes(n).items()):
        x=zscore(raw);seed=SEED+1009*i+j;d=np.diff(x);scale=1.4826*np.median(np.abs(d-np.median(d)))/math.sqrt(2)
        for mode,y in [('arithmetic',x),('shuffle',np.random.default_rng(seed+1).permutation(x)),('gaussian',x+np.random.default_rng(seed).normal(0,scale,len(x)))]:
            t=time.perf_counter();e=m.apply_estimators(y);assert len(e)==29
            rows.append(clean(dict(orbit=i,start=str(n),flux=f,mode=mode,seed=seed,scale=scale,raw=raw,values=y,estimates=e,elapsed_seconds=time.perf_counter()-t)))
    return rows

def summarize(rows):
    names=list(rows[0]['estimates']);out={}
    for f in ('valuation','log_size'):
        a={r['orbit']:r for r in rows if r['flux']==f and r['mode']=='arithmetic'};out[f]={}
        for mode in ('shuffle','gaussian'):
            b={r['orbit']:r for r in rows if r['flux']==f and r['mode']==mode};assert a.keys()==b.keys();p={};d={}
            for n in names:
                x=np.array([b[i]['estimates'][n]-a[i]['estimates'][n] for i in a if a[i]['estimates'][n] is not None and b[i]['estimates'][n] is not None]);d[n]={'paired_n':len(x),'median_delta':float(np.median(x)) if len(x) else None}
                if len(x)>=16:p[n]=float(wilcoxon(x,method='auto').pvalue) if np.any(x!=0) else 1.
            adj=holm({n:p.get(n,1.) for n in names})
            for n in names:d[n].update(p_raw=p.get(n),p_holm=adj[n] if n in p else None)
            out[f][mode]=d
    return out

def run(paths=PATHS,workers=4):
    rng=Random(SEED);jobs=[(i,rng.getrandbits(1024)|1|(1<<1023)) for i in range(paths)];rows=[]
    with ProcessPoolExecutor(max_workers=workers) as p,Path('results/v746_cohorts.jsonl').open('w') as f:
        for rs in p.map(worker,jobs):
            for r in rs:rows.append(r);f.write(json.dumps(r,allow_nan=False)+'\n')
            if rs[0]['orbit']%16==0:print(rs[0]['orbit'],flush=True)
    Path('results/v746_cohorts_summary.json').write_text(json.dumps(summarize(rows),indent=2,allow_nan=False)+'\n')
if __name__=='__main__':run()
