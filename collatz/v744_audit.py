"""Audit paired v7.36 results; preserve paired orbit as statistical unit."""
import json, math, hashlib
from pathlib import Path
import numpy as np
from scipy.stats import wilcoxon, spearmanr

def holm(p):
    ordered=sorted(p,key=p.get); out={};prev=0
    for i,k in enumerate(ordered):
        prev=max(prev,min(1,(len(p)-i)*p[k]));out[k]=prev
    return out

def analyze(rows):
    names=list(rows[0]['estimates']); assert len(names)==29
    summaries={};pairs={}; correlations={}
    for flux in sorted({r['flux'] for r in rows}):
        a={r['orbit']:r for r in rows if r['flux']==flux and r['mode']=='arithmetic'}
        g={r['orbit']:r for r in rows if r['flux']==flux and r['mode']=='gaussian'}
        assert a.keys()==g.keys() and len(a)==24
        p={}; detail={};rho=[]
        for name in names:
            d=np.array([g[i]['estimates'][name]-a[i]['estimates'][name] for i in a if a[i]['estimates'][name] is not None and g[i]['estimates'][name] is not None])
            if len(d)>=8:
                p[name]=float(wilcoxon(d,alternative='two-sided',method='auto').pvalue) if np.any(d!=0) else 1.
            detail[name]={'paired_n':len(d),'median_gaussian_minus_arithmetic':float(np.median(d)) if len(d) else None,'positive':int(sum(d>0)),'negative':int(sum(d<0)),'zero':int(sum(d==0))}
        # fixed family of 29; missing tests conservatively counted as p=1
        adj=holm({n:p.get(n,1.) for n in names})
        for n in names:detail[n].update(p_raw=p.get(n),p_holm=adj[n] if n in p else None)
        pairs[flux]=detail
        for i,n in enumerate(names):
            for m in names[i+1:]:
                valid=[(r['estimates'][n],r['estimates'][m]) for r in a.values() if r['estimates'][n] is not None and r['estimates'][m] is not None]
                if len(valid)<16:continue
                x,y=np.array(valid).T
                if np.ptp(x)==0 or np.ptp(y)==0:continue
                val=float(spearmanr(x,y).statistic)
                if abs(val)>=.8:rho.append({'a':n,'b':m,'rho':val,'n':len(x)})
        correlations[flux]=sorted(rho,key=lambda x:-abs(x['rho']))
    for n in names:
        valid=sum(r['estimates'][n] is not None for r in rows); slots=0;missing=0;holes=0;legacy_ok_with_holes=0;tests={}
        for r in rows:
            tr=r['rolling'][n];idx=[i for i,v in enumerate(tr) if v is not None];slots+=len(tr);missing+=len(tr)-len(idx)
            h=bool(idx and len(idx)<idx[-1]-idx[0]+1);holes+=h
            for t,v in r['tests'][n].items():
                status=v.get('audit_status',v['status']); s=tests.setdefault(t,{});s[status]=s.get(status,0)+1
                legacy_ok_with_holes+=bool(h and status=='ok')
        summaries[n]=dict(direct_valid=valid,direct_total=len(rows),rolling_valid=slots-missing,rolling_total=slots,trajectories_with_interior_holes=holes,ok_diagnostics_on_gapped_series=legacy_ok_with_holes,diagnostics=tests)
    return dict(estimators=summaries,paired=pairs,correlations=correlations,scope='Within-orbit paired perturbation sensitivity, not independent populations; Holm within each flux (29 slots); correlations exploratory only.')

def main():
    p=Path('results/v736.jsonl');out=analyze([json.loads(l) for l in p.read_text().splitlines()]);out['source_sha256']=hashlib.sha256(p.read_bytes()).hexdigest();Path('results/v744_audit.json').write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
