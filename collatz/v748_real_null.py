"""Matched permutation of valuations, realized by exact positive Collatz starts.
All 29 slots and four tests, 96-point windows. Retains complete raw trajectories.
"""
import json,math,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from random import Random
import numpy as np
from .v718 import load,clean
from .v725 import zscore
from .v727_730 import step,residue
from .v745_estimators import audit_tests
SEED=748029; PATHS=16; N=234; WINDOW=96; STRIDE=6

def path(n):
    k=[];logs=[]
    for _ in range(N):
        n,a=step(n);k.append(a);logs.append(math.log(n))
    return k,logs

def worker(job):
    i,n=job;m=load();seed=SEED+1009*i;rng=np.random.default_rng(seed);w,logs=path(n)
    perm=rng.permutation(w).tolist();R,M=residue(perm);n2=R+max(0,(n-R)//M)*M;w2,logs2=path(n2);assert w2==perm and sorted(w2)==sorted(w)
    rows=[]
    for j,(f,x0,x1) in enumerate([('valuation',w,w2),('log_size',logs,logs2)]):
        x=zscore(np.array(x0,float));a=zscore(np.array(x1,float));d=np.diff(x);scale=1.4826*np.median(np.abs(d-np.median(d)))/math.sqrt(2)
        for mode,z in [('arithmetic',x),('realized_shuffle',a),('gaussian',x+np.random.default_rng(seed+j+1).normal(0,scale,len(x)))]:
            t0=time.perf_counter();tr=m._rolling_estimator_trajectories(z,WINDOW,STRIDE);e=m.apply_estimators(z);ts=audit_tests(m,tr,seed+j)
            assert len(e)==len(tr)==len(ts)==29 and all(len(v)==24 for v in tr.values())
            rows.append(clean(dict(orbit=i,start=str(n),null_start=str(n2),seed=seed,flux=f,mode=mode,valuations=w,null_valuations=w2,raw=x0,null_raw=x1,values=z,estimates=e,rolling=tr,tests=ts,elapsed_seconds=time.perf_counter()-t0)))
    return rows

def summarize(rows):
    from scipy.stats import wilcoxon
    from .v744_audit import holm
    out={};paired={}
    for r in rows:
        d=out.setdefault(r['mode'],{'series':0,'direct_finite':0,'rolling_finite':0,'strict_valid':[0]*4,'q5_flag':0});d['series']+=1;d['direct_finite']+=sum(v is not None for v in r['estimates'].values());d['rolling_finite']+=sum(v is not None for tr in r['rolling'].values() for v in tr)
        for tests in r['tests'].values():
            for j,t in enumerate(tests.values()):d['strict_valid'][j]+=t['strict_status']=='ok'
            q=tests['step1_white_noise_q5'];d['q5_flag']+=q['strict_status']=='ok' and q['flag']
    for f in ('valuation','log_size'):
        a={r['orbit']:r for r in rows if r['flux']==f and r['mode']=='arithmetic'};b={r['orbit']:r for r in rows if r['flux']==f and r['mode']=='realized_shuffle'};names=list(next(iter(a.values()))['estimates']);p={};details={}
        for name in names:
            d=np.array([b[i]['estimates'][name]-a[i]['estimates'][name] for i in a if a[i]['estimates'][name] is not None and b[i]['estimates'][name] is not None]);details[name]={'n':len(d),'median':float(np.median(d)) if len(d) else None}
            if len(d)>=8:p[name]=float(wilcoxon(d,method='auto').pvalue) if np.any(d!=0) else 1.
        adj=holm({n:p.get(n,1.) for n in names})
        for n in names:details[n]['p_holm']=adj[n] if n in p else None
        paired[f]=details
    return dict(counts=out,paired=paired,scope='Matched finite prefix null; overlap-dependent legacy diagnostics retained, strict status requires complete finite estimator series; no asymptotic inference.')

def run(paths=PATHS,workers=4):
    rng=Random(SEED);jobs=[(i,rng.getrandbits(1024)|1|(1<<1023)) for i in range(paths)];rows=[]
    with ProcessPoolExecutor(max_workers=workers) as p,Path('results/v748_real_null.jsonl').open('w') as f:
        for rs in p.map(worker,jobs):
            for r in rs:rows.append(r);f.write(json.dumps(r,allow_nan=False)+'\n')
            f.flush();print(rs[0]['orbit'],flush=True)
    Path('results/v748_real_null_summary.json').write_text(json.dumps(summarize(rows),indent=2,allow_nan=False)+'\n')
if __name__=='__main__':run()
