"""IID controls: all 29 slots, four original tests, no imputation."""
import json, math, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from .v718 import load,clean
from .v725 import zscore
SEED=745029; WINDOW=96; WINDOWS=24; REPS=8
KEYS={'step1_white_noise_q5':('statistic','p_value','null_q025','null_q975'),'step2_local_volatility':('ratio',),'step3_hurst_drift':('hurst_rs','linear_drift'),'step4_fft_spectral':('spectral_entropy','dominant_fraction')}
def audit_tests(m,tr,seed):
    out={}
    for i,(name,y) in enumerate(tr.items()):
        ts=m._four_noise_tests(y,seed+1009*i);complete=bool(np.isfinite(y).all())
        for key,t in ts.items():
            t['strict_status']=('ok' if complete and all(math.isfinite(t.get(k,float('nan'))) for k in KEYS[key]) else 'nonfinite_diagnostic' if complete else 'incomplete_trajectory') if t['status']=='ok' else t['status']
        out[name]=ts
    return out

def worker(job):
    mode,rep=job;m=load();seed=SEED+1000*rep+(0 if mode=='normal' else 1);rng=np.random.default_rng(seed)
    n=WINDOW*WINDOWS;raw=rng.normal(size=n) if mode=='normal' else rng.geometric(.5,size=n).astype(float)
    rows=[]
    for layout,stride in [('overlap',6),('disjoint',WINDOW)]:
        x=raw[:WINDOW+(WINDOWS-1)*stride];z=zscore(x);t0=time.perf_counter()
        tr=m._rolling_estimator_trajectories(z,WINDOW,stride);tests=audit_tests(m,tr,seed)
        assert len(tr)==len(tests)==29 and all(len(v)==WINDOWS for v in tr.values())
        rows.append(clean(dict(mode=mode,rep=rep,seed=seed,layout=layout,window=WINDOW,stride=stride,raw=x,rolling=tr,tests=tests,elapsed_seconds=time.perf_counter()-t0)))
    return rows

def summarize(rows):
    out={}
    for r in rows:
        d=out.setdefault(r['mode']+'_'+r['layout'],{});d['series']=d.get('series',0)+1;d['elapsed_seconds']=d.get('elapsed_seconds',0)+r['elapsed_seconds']
        for n,vals in r['rolling'].items():
            s=d.setdefault('estimators',{}).setdefault(n,{'finite':0,'total':0,'q5_valid':0,'q5_flagged':0,'strict_valid':[0]*4});s['finite']+=sum(v is not None for v in vals);s['total']+=len(vals)
            for i,(key,t) in enumerate(r['tests'][n].items()):s['strict_valid'][i]+=t['strict_status']=='ok'
            q=r['tests'][n]['step1_white_noise_q5'];s['q5_valid']+=q['strict_status']=='ok';s['q5_flagged']+=q['strict_status']=='ok' and q['flag']
    return out

def run(reps=REPS,workers=4):
    jobs=[(mode,r) for mode in ('normal','geometric') for r in range(reps)];rows=[]
    with ProcessPoolExecutor(max_workers=workers) as pool,Path('results/v745_controls.jsonl').open('w') as f:
        for pair in pool.map(worker,jobs):
            for row in pair:f.write(json.dumps(row,allow_nan=False)+'\n');rows.append(row)
            f.flush();print(pair[0]['mode'],pair[0]['rep'],flush=True)
    Path('results/v745_controls_summary.json').write_text(json.dumps(summarize(rows),indent=2,allow_nan=False)+'\n')
if __name__=='__main__':run()
