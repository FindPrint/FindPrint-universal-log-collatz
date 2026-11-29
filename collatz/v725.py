"""Small paired pilot: legacy 29 slots, four noise diagnostics per path."""
import json, math
from random import Random
from pathlib import Path
import numpy as np
from .v718 import load,clean
from .v727_730 import step
SEED=725029; N=128; WINDOW=48; STRIDE=3; PATHS=8

def fluxes(n):
    vals=[]; logs=[]
    for _ in range(N):
        n,k=step(n); vals.append(k); logs.append(math.log(n))
    return {'valuation':np.array(vals,dtype=float),'log_size':np.array(logs)}

def zscore(x):
    return np.zeros_like(x) if np.all(x==x[0]) else (x-x.mean())/x.std()

def run():
    m=load(); rng=Random(SEED); start=rng.getrandbits(512)|1|(1<<511); baseline=fluxes(start); rows=[]
    for i in range(PATHS):
        seed=SEED+i+1; arith_start=rng.getrandbits(512)|1|(1<<511); arith=fluxes(arith_start)
        for j,(name,raw) in enumerate(baseline.items()):
            x=zscore(raw); dif=np.diff(x); scale=1.4826*np.median(np.abs(dif-np.median(dif)))/math.sqrt(2)
            gauss=x+np.random.default_rng(seed+100*j).normal(0,scale,size=N)
            for mode,arr in [('arithmetic',zscore(arith[name])),('gaussian',gauss)]:
                tr=m._rolling_estimator_trajectories(arr,WINDOW,STRIDE)
                tests={k:m._four_noise_tests(v,seed+1009*l) for l,(k,v) in enumerate(tr.items())}
                for t in tests.values():
                    q=t['step1_white_noise_q5']; q['audit_status']='nonfinite_statistic_or_null' if q['status']=='ok' and not all(math.isfinite(q.get(k,float('nan'))) for k in ('statistic','p_value','null_q025','null_q975')) else q['status']
                est=m.apply_estimators(arr); assert len(est)==len(tests)==29 and all(len(t)==4 for t in tests.values())
                rows.append(clean({'path':i,'mode':mode,'flux':name,'seed':seed,'arithmetic_start':str(arith_start),'gaussian_base_start':str(start),'values':arr,'estimates':est,'rolling':tr,'tests':tests}))
                print(i,name,mode,flush=True)
    stats={}
    for row in rows:
        s=stats.setdefault(row['mode'],{'paths_fluxes':0,'finite_estimates':0,'diagnostic_slots':0,'statuses':{}}); s['paths_fluxes']+=1;s['finite_estimates']+=sum(v is not None for v in row['estimates'].values())
        for ts in row['tests'].values():
            for k,t in ts.items():
                st=t.get('audit_status',t['status']);d=s['statuses'].setdefault(k,{});d[st]=d.get(st,0)+1;s['diagnostic_slots']+=1
    return {'seed':SEED,'N':N,'window':WINDOW,'stride':STRIDE,'paths_per_model':PATHS,'stats':stats,'rows':rows,'scope':'Pilot only. Gaussian perturbation of normalized baseline and independently generated arithmetic paths; distributions answer different questions. Danco unavailable in legacy, no imputation.'}

if __name__=='__main__':
    out=run(); Path('results/v725.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n');print(out['stats'])
