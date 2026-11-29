"""Calibrate all four legacy diagnostics using independent, window-matched null paths."""
import json, math, argparse, time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .v718 import load,clean
from .v725 import zscore
from .v745_estimators import audit_tests,KEYS
SEED=750029
FIELDS={k:tuple(v for v in vs if v not in ('p_value','null_q025','null_q975')) for k,vs in KEYS.items()}
def p_rank(x,ref):
    if x is None or not math.isfinite(x) or not ref:return None
    return min(1.,2*min(1+sum(v<=x for v in ref),1+sum(v>=x for v in ref))/(len(ref)+1))
def worker(job):
    kind,rep,w,s=job;m=load();seed=int(np.random.SeedSequence([SEED,kind,rep,w,s]).generate_state(1)[0]);rng=np.random.default_rng(seed);n=w+23*s
    if kind==0:x=rng.normal(size=n)
    elif kind==1:x=rng.geometric(.5,size=n).astype(float)
    elif kind==2:
        x=rng.normal(size=n+256)
        for i in range(1,len(x)):x[i]+=.85*x[i-1]
        x=x[-n:]
    elif kind==3:x=np.zeros(n)
    elif kind==4:x=np.arange(n,dtype=float)
    elif kind==5:x=np.sin(2*np.pi*np.arange(n)/17)
    else:raise ValueError(kind)
    z=zscore(x);t=time.perf_counter();tr=m._rolling_estimator_trajectories(z,w,s);tests=audit_tests(m,tr,seed)
    assert len(tr)==len(tests)==29 and all(len(y)==24 for y in tr.values())
    return clean(dict(kind=kind,rep=rep,seed=seed,window=w,stride=s,raw=x,rolling=tr,tests=tests,seconds=time.perf_counter()-t))
def summarize(rows,cal):
    out={};ref={}; names=list(rows[0]['rolling'])
    for row in rows:
        if row['kind'] not in (0,1) or row['rep']>=cal or row['window']!=96:continue
        for name in names:
            for d,fs in FIELDS.items():
                t=row['tests'][name][d]
                if t['strict_status']!='ok':continue
                for f in fs:ref.setdefault((row['kind'],row['window'],row['stride'],name,d,f),[]).append(t[f])
    details=[]
    for row in rows:
        kind=row['kind']; is_cal=kind in (0,1) and row['rep']<cal and row['window']==96
        key=f"{kind}/{row['window']}/{row['stride']}/{'cal' if is_cal else 'test'}"
        s=out.setdefault(key,dict(paths=0,estimator_finite=0,estimator_total=0,legacy_valid=[0]*4,legacy_q5_flag=0,calibrated_valid=[0]*4,calibrated_flag=[0]*4,constant_raw=0));s['paths']+=1;s['constant_raw']+=len(set(row['raw']))==1
        for name in names:
            ys=row['rolling'][name];s['estimator_finite']+=sum(y is not None for y in ys);s['estimator_total']+=len(ys)
            for j,(d,fs) in enumerate(FIELDS.items()):
                t=row['tests'][name][d];ok=t['strict_status']=='ok';s['legacy_valid'][j]+=ok
                if j==0:s['legacy_q5_flag']+=ok and t.get('flag',False)
                if is_cal:continue
                ps={};ns={}
                for f in fs:
                    rr=ref.get((1 if kind==1 else 0,row['window'],row['stride'],name,d,f),[]);ns[f]=len(rr)
                    ps[f]=p_rank(t.get(f),rr) if ok and len(rr)>=19 else None
                p=min(1.,len(fs)*min(ps.values())) if all(v is not None for v in ps.values()) else None
                s['calibrated_valid'][j]+=p is not None;s['calibrated_flag'][j]+=p is not None and p<=.20
                details.append(dict(kind=kind,rep=row['rep'],window=row['window'],stride=row['stride'],estimator=name,diagnostic=d,p=p,component_p=ps,n_ref=ns,status=t['strict_status']))
    return dict(calibration_paths_per_null=cal,alpha=.20,scope='Independent holdout; two-sided conservative ranks; within-diagnostic Bonferroni; no across-estimator inference. Gaussian reference for alternatives. Legacy retained; calibration requires complete finite trajectories. Pilot alpha .20, coarse rank resolution.',groups=out,details=details)
def run(cal=20,test=4,workers=4):
    # Reuse only the original IID overlap paths as independent calibration draws.
    rows=[]
    for line in Path('results/v745_controls.jsonl').read_text().splitlines():
        row=json.loads(line)
        if row['layout']=='overlap':
            row['kind']=0 if row['mode']=='normal' else 1;rows.append(row)
    assert len(rows)==16 and cal>=8
    jobs=[(k,r,96,6) for k in (0,1) for r in range(8,cal+test)]+[(k,r,96,6) for k in (2,3,4,5) for r in range(2 if k in (2,5) else 1)]
    jobs += [(k,0,w,6) for k in (0,1,3,4) for w in (48,128)]
    with ProcessPoolExecutor(max_workers=workers) as pool,Path('results/v750_calibration.jsonl').open('w') as f:
        for row in rows:f.write(json.dumps(row,allow_nan=False)+'\n')
        for row in pool.map(worker,jobs):
            rows.append(row);f.write(json.dumps(row,allow_nan=False)+'\n');f.flush();print(len(rows),16+len(jobs),row['kind'],row['rep'],row['window'],flush=True)
    Path('results/v750_summary.json').write_text(json.dumps(summarize(rows,cal),indent=2,allow_nan=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cal',type=int,default=20);p.add_argument('--test',type=int,default=4);p.add_argument('--workers',type=int,default=4);a=p.parse_args();run(a.cal,a.test,a.workers)
