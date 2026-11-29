"""Portable replay of the v7.51 calibration from archived raw JSONL (NumPy only)."""
import argparse,json
from pathlib import Path
import numpy as np
FIELDS={
 'step1_white_noise_q5':('statistic',),
 'step2_local_volatility':('ratio',),
 'step3_hurst_drift':('hurst_rs','linear_drift'),
 'step4_fft_spectral':('spectral_entropy','dominant_fraction')}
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

def replay(rows):
    groups={};names=list(rows[0]['rolling']);assert len(names)==29
    for kind in (0,1):
        fit=[r for r in rows if r['kind']==kind and r['rep']<8]
        cal=[r for r in rows if r['kind']==kind and (8<=r['rep']<20 or 24<=r['rep']<36)]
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
    return groups

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('files',nargs='+',type=Path);p.add_argument('--expected',type=Path);a=p.parse_args()
    rows=[json.loads(l) for f in a.files for l in f.read_text().splitlines()];groups=replay([r for r in rows if r['window']==96])
    if a.expected:assert groups==json.loads(a.expected.read_text())['groups']
    print(json.dumps(groups,indent=2))
