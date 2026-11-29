"""Three-way split calibration, joint score for multi-component diagnostics.
Training defines the score, calibration determines its empirical rank, holdout is untouched.
"""
import json,math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from .v750_calibration import worker,FIELDS

def fit_score(samples):
    a=np.asarray(samples,float);center=np.median(a,axis=0);scale=np.median(np.abs(a-center),axis=0)*1.4826
    scale=np.where(scale>0,scale,np.std(a,axis=0));scale=np.where(scale>0,scale,1.)
    return center,scale

def score(t,fs,params):
    if t['strict_status']!='ok':return None
    c,s=params;x=np.asarray([t[f] for f in fs],float)
    if not np.isfinite(x).all():return None
    return float(np.max(np.abs(x-c)/s))

def rank(value,ref):
    return (1+sum(x>=value for x in ref))/(len(ref)+1) if value is not None and len(ref)>=19 else None

def analyze(rows):
    details=[];groups={};names=list(rows[0]['rolling'])
    for kind in (0,1):
        fit=[r for r in rows if r['kind']==kind and r['rep']<8];cal=[r for r in rows if r['kind']==kind and (8<=r['rep']<20 or 24<=r['rep']<36)]
        test=[r for r in rows if (r['kind']==kind and 36<=r['rep']<44) or (kind==0 and r['kind']>=2)]
        assert len(fit)==8 and len(cal)==24 and sum(r['kind']==kind for r in test)==8
        for name in names:
            for j,(d,fs) in enumerate(FIELDS.items()):
                train=[[r['tests'][name][d][f] for f in fs] for r in fit if r['tests'][name][d]['strict_status']=='ok']
                params=fit_score(train) if len(train)>=5 else None
                ref=[v for r in cal if params is not None and (v:=score(r['tests'][name][d],fs,params)) is not None]
                for row in test:
                    t=row['tests'][name][d];v=score(t,fs,params) if params is not None else None;p=rank(v,ref)
                    g=groups.setdefault(str(row['kind']),{'total':[0]*4,'legacy_valid':[0]*4,'legacy_q5_flag':0,'valid':[0]*4,'flag':[0]*4});g['total'][j]+=1;g['legacy_valid'][j]+=t['strict_status']=='ok';g['valid'][j]+=p is not None;g['flag'][j]+=p is not None and p<=.05
                    if j==0:g['legacy_q5_flag']+=t['strict_status']=='ok' and t.get('flag',False)
                    details.append(dict(kind=row['kind'],rep=row['rep'],estimator=name,diagnostic=d,n_train=len(train),n_cal=len(ref),score=v,p=p,legacy_status=t['strict_status']))
    return dict(alpha=.05,fit=8,cal=24,holdout=8,scope='Per diagnostic marginal calibration under exchangeable IID paths, conditional on score training and validity. No multiple testing correction across estimators; alternative paths exploratory. Prior holdout excluded.',groups=groups,details=details)

def run(workers=4):
    rows=[json.loads(l) for l in Path('results/v750_calibration.jsonl').read_text().splitlines() if json.loads(l)['window']==96]
    jobs=[(k,r,96,6) for k in (0,1) for r in range(24,44)]
    with ProcessPoolExecutor(max_workers=workers) as pool,Path('results/v751_extra.jsonl').open('w') as f:
        for row in pool.map(worker,jobs):
            rows.append(row);f.write(json.dumps(row,allow_nan=False)+'\n');f.flush()
    out=analyze(rows);Path('results/v751_summary.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':run()
