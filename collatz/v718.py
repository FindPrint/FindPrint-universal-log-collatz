"""Frozen-cohort pilot using untouched v7.13 estimators and noise tests."""
from pathlib import Path
import importlib.util,sys,json,math,csv,hashlib,platform,os
from concurrent.futures import ProcessPoolExecutor
from .v716 import odd_step
from .v717 import cylinder_start
import numpy as np
BASE=Path(__file__).resolve().parents[1]
LEGACY=BASE/'legacy/UNIVERSAL_LOG_v7.13.0_universal_collatz.py'
N=320; WINDOW=96; STRIDE=8; MC=50; SEED=1729

def load():
    spec=importlib.util.spec_from_file_location('universal_log_legacy',LEGACY)
    m=importlib.util.module_from_spec(spec); sys.modules[spec.name]=m; spec.loader.exec_module(m); return m

def make_data():
    starts=[]
    for name,bits in [('calibration_orbit',1024),('validation_orbit',1536)]:
        n=(1<<bits)-1
        for _ in range(bits-1): n,_=odd_step(n)
        starts.append((name,n))
    rng=np.random.default_rng(SEED)
    ks=rng.geometric(.5,size=N).tolist(); n=cylinder_start(ks,128)
    starts.extend([('geometric_cylinder_null',n),('fixed_point_control',1)])
    cohorts={}; raw=[]
    for name,n in starts:
        n0=n; K=0; peak=n; correction=0.0; data=[]
        for i in range(1,N+1):
            prev=n; n,k=odd_step(n); K+=k; peak=max(peak,n)
            logn=math.log(n); log0=math.log(n0)
            log_arg=-math.log(3)-math.log(prev)
            corr=math.log1p(math.exp(log_arg)); correction+=corr
            log_corr=log_arg if log_arg < -36 else math.log(corr)
            mult=i*math.log(3)-K*math.log(2); real=logn-log0
            assert abs(real-mult-correction)<1e-9
            row={'log_size':logn,'valuation':k,'cumulative_valuation':K,'multiplicative_drift':mult,
                 'instant_correction':log_corr,'real_drift':real,'log_peak':math.log(peak),'log_distance':abs(real)}
            raw.append({'cohort':name,'step':i,'n_before':str(prev),'n_after':str(n),'k':k,'K':K,**row,'instant_correction':corr if corr>0 else None,'correction_log':log_corr,'correction_float':corr if corr>0 else None,'correction_exact_denominator':str(3*prev)});data.append(row)
        if name=='geometric_cylinder_null': assert [r['valuation'] for r in data]==ks
        cohorts[name]={k:[r[k] for r in data] for k in data[0]}
    return cohorts,raw

def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,(list,tuple,np.ndarray)):return [clean(v) for v in x]
    if isinstance(x,(np.floating,float)):return float(x) if math.isfinite(x) else None
    if isinstance(x,np.integer):return int(x)
    if isinstance(x,np.bool_):return bool(x)
    return x

def work(job):
    cohort,flux,values,seed=job; m=load(); x=np.array(values,dtype=float)
    scale_log=None
    if flux=='instant_correction':
        scale_log=float(np.max(x)); x=np.exp(x-scale_log)  # positive scaling leaves z-score invariant
    constant=bool(np.all(x==x[0])); std=float(np.std(x)); z=np.zeros_like(x) if constant else (x-np.mean(x))/std
    if not np.isfinite(z).all(): raise ValueError('nonfinite normalization')
    tr=m._rolling_estimator_trajectories(z,WINDOW,STRIDE)
    tests={name:m._four_noise_tests(arr,seed+1009*i) for i,(name,arr) in enumerate(tr.items())}
    mc=m.monte_carlo_estimators(z,n_paths=MC,seed=seed,window=WINDOW)
    assert len(tr)==len(tests)==len(mc['estimators'])==29 and all(len(t)==4 for t in tests.values())
    for t in tests.values():
        q=t['step1_white_noise_q5']
        if q['status']=='ok' and not all(math.isfinite(q.get(key,float('nan'))) for key in ('statistic','p_value','null_q025','null_q975')):
            q['audit_status']='nonfinite_statistic_or_null'; q['original_status']=q['status']
        else: q['audit_status']=q['status']
    return clean({'cohort':cohort,'flux':flux,'seed':seed,'constant_axis':constant,'correction_scale_log':scale_log,'raw_mean':float(np.mean(x)), 'raw_std':std,'zscore':z,
                  'estimators':m.apply_estimators(z),'rolling':tr,'tests':tests,'mc':mc})

def run(workers=2):
    cohorts,raw=make_data(); out=BASE/'results'
    with (out/'v718_raw.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(raw[0]));w.writeheader();w.writerows(raw)
    jobs=[(name,flux,vals,SEED+10007*i+101*j) for i,(name,flows) in enumerate(cohorts.items()) for j,(flux,vals) in enumerate(flows.items())]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results=[]
        for row in pool.map(work,jobs):
            results.append(row); print(row['cohort'],row['flux'],flush=True)
            (out/'v718_partial.json').write_text(json.dumps(results,allow_nan=False))
    summary={'version':'7.18.0-pilot','N':N,'window':WINDOW,'stride':STRIDE,'MC_paths_per_flux':MC,'seed':SEED,'python':platform.python_version(),'numpy':np.__version__,
             'legacy_sha256':hashlib.sha256(LEGACY.read_bytes()).hexdigest(),'cohorts':len(cohorts),'fluxes_per_cohort':8,'calls':len(results),'estimator_slots':29*len(results),
             'noise_test_slots':4*29*len(results),'mc_estimator_evaluations':29*MC*len(results),'valid_full_estimates':sum(v is not None for r in results for v in r['estimators'].values()),
             'valid_mc_slots':sum(v['n_valid']>0 for r in results for v in r['mc']['estimators'].values()),'valid_mc_evaluations':sum(v['n_valid'] for r in results for v in r['mc']['estimators'].values()),'noise_status_counts':{},'results':results}
    for r in results:
        for t in r['tests'].values():
            for name,v in t.items():
                st=v.get('audit_status',v['status']); d=summary['noise_status_counts'].setdefault(name,{});d[st]=d.get(st,0)+1
    (out/'v718.json').write_text(json.dumps(summary,indent=2,allow_nan=False));(out/'v718_partial.json').unlink()
if __name__=='__main__': run(int(os.environ.get('COLLATZ_WORKERS','2')))
