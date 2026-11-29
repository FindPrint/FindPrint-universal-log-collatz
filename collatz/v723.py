"""Exact finite period exclusion conditional on the v7.20 descent certificate."""
from pathlib import Path
import json
from .v722 import cylinder
from .v716 import odd_step
ROOT=Path(__file__).resolve().parents[1]

def cycle_min_bound(r):
    if r<1: raise ValueError('positive period required')
    # 2^K > 3^r for any positive cycle; K >= bit_length(3^r).
    k=(3**r).bit_length();p=1<<k
    def possible(m): return (3*m+1)**r >= p*m**r
    lo,hi=0,1
    while possible(hi):lo,hi=hi,2*hi
    while hi-lo>1:
        m=(lo+hi)//2
        if possible(m):lo=m
        else:hi=m
    assert possible(lo) and not possible(lo+1)
    return k,lo

def residue_growth(n,r):
    if n<1 or n%2==0:raise ValueError('positive odd start')
    x=n;A,B,K=1,0,0;last=0;first=None
    for i in range(1,r+1):
        x,k=odd_step(x);A,B,K=3*A,3*B+(1<<K),K+k
        M=1<<(K+1);R=((1<<K)-B)*pow(A,-1,M)%M
        assert last<=R<=n and (n-R)%M==0
        if R==n and first is None:first=i
        last=R
    return {'start_bits':n.bit_length(),'steps':r,'first_residue_equals_start':first,'final_residue_equals_start':last==n}

def run(max_period=512):
    coverage=json.loads((ROOT/'results/v720.json').read_text());small=json.loads((ROOT/'results/v720_small.json').read_text());assert not small['unresolved'] and small['odd_starts']==(1<<15)-1
    assert [a['j'] for a in coverage]==list(range(16,25)) and all(not a['unresolved'] and a['excluded_by_prefix']+a['excluded_after_prefix']==a['odd_count']==1<<(a['j']-1) for a in coverage)
    limit=1<<25;rows=[]
    for r in range(1,max_period+1):
        k,m=cycle_min_bound(r);rows.append({'r':r,'minimum_K':k,'upper_bound_cycle_minimum':m,'nontrivial_cycle_excluded_using_v720':m<limit})
    largest=max(rows,key=lambda x:x['upper_bound_cycle_minimum'])
    growth=[residue_growth(n,2*n.bit_length()+5) for n in [1,3,27,35655, (1<<64)-1,(1<<128)-1,(1<<256)-1]]
    return {'version':'7.23.0','max_period':max_period,'verified_descent_limit_exclusive':limit,'periods_excluded':sum(a['nontrivial_cycle_excluded_using_v720'] for a in rows),'largest_upper_bound':largest,'rows':rows,'residue_growth':growth,'scope':'Conditional on correctness of the finite v7.20 certificate. Excludes nontrivial positive cycles only at tested accelerated lengths; no exclusion of divergent or longer orbits.'}
if __name__=='__main__':
    a=run();(ROOT/'results/v723.json').write_text(json.dumps(a,indent=2)+'\n');print({k:v for k,v in a.items() if k not in ('rows','residue_growth')})
