"""Paired arithmetic/Gaussian cohort expansion, retaining raw observations and all slots."""
import argparse,json,math
from random import Random
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .v718 import load,clean
from .v725 import fluxes,zscore
SEED=736031

def worker(job):
    i,n,use_danco=job; m=load(); rows=[]
    if use_danco:
        from .v740_danco import enable
        danco=enable(m)
    else:danco=None
    for j,(name,raw) in enumerate(fluxes(n).items()):
        x=zscore(raw); d=np.diff(x); scale=1.4826*np.median(np.abs(d-np.median(d)))/math.sqrt(2)
        seed=SEED+1009*i+j
        for mode,arr in [('arithmetic',x),('gaussian',x+np.random.default_rng(seed).normal(0,scale,len(x)))]:
            tr=m._rolling_estimator_trajectories(arr,48,3); est=m.apply_estimators(arr)
            tests={k:m._four_noise_tests(v,seed+10007*l) for l,(k,v) in enumerate(tr.items())}
            for t in tests.values():
                q=t['step1_white_noise_q5']; q['audit_status']='nonfinite_statistic_or_null' if q['status']=='ok' and not all(math.isfinite(q.get(k,float('nan'))) for k in ('statistic','p_value','null_q025','null_q975')) else q['status']
            assert len(est)==len(tests)==29 and all(len(t)==4 for t in tests.values())
            rows.append(clean(dict(orbit=i,start=str(n),seed=seed,flux=name,mode=mode,raw=raw,normalized=arr,scale=scale,estimates=est,rolling=tr,tests=tests,danco_status=dict(danco.status) if danco else {"disabled":True})))
    return rows

def run(paths=24,workers=4,out='results/v736.jsonl',use_danco=False):
    rng=Random(SEED); jobs=[(i,rng.getrandbits(512)|1|(1<<511),use_danco) for i in range(paths)]
    with ProcessPoolExecutor(max_workers=workers) as pool,open(out,'w') as f:
        for rows in pool.map(worker,jobs):
            for row in rows:f.write(json.dumps(row,allow_nan=False)+'\n')
            f.flush();print('completed orbit',rows[0]['orbit'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--paths',type=int,default=24);p.add_argument('--workers',type=int,default=4);p.add_argument('--danco',action='store_true');a=p.parse_args();run(a.paths,a.workers,out='results/v736_danco.jsonl' if a.danco else 'results/v736.jsonl',use_danco=a.danco)
