"""Exact bit-budget identities, adaptive finite descent certificate and its limitations."""
import json,math
from random import Random
from pathlib import Path
from .v727_730 import step,affine
from .v747_arithmetic import lift
from .v716 import v2
SEED=756029

def next_growth_valuation(horizon):
    """v2(2 * (3**(horizon + 1) - 1)) after the growing prefix."""
    if horizon < 0:
        raise ValueError("horizon must be nonnegative")
    if horizon % 2 == 0:
        return 2
    return 3 + v2(horizon + 1)

def run():
    rng=Random(SEED);stats=[];checks=0
    for b in (16,32,64,128,256,512,1024):
        lengths=[];jumps=[]
        for _ in range(128):
            n=rng.getrandbits(b)|1|(1<<(b-1));x=n;w=[]
            # k>=1, so b steps suffice to exhaust binary budget.
            for i in range(b):x,k=step(x);w.append(k)
            K=0;bits=0;positive=0;first=None
            for i,((R,M,x,t),k) in enumerate(zip(lift(w),w),1):
                assert t==(n>>(K+1))% (1<<k)
                K+=k;bits+=t.bit_count();positive+=bool(t)
                assert R==n%M and bits==(R>>1).bit_count()
                if R==n and first is None:first=i
                checks+=1
            assert first is not None and bits==n.bit_count()-1 and positive<=bits
            lengths.append(first);jumps.append(positive)
        stats.append(dict(bits=b,starts=128,mean_stabilization=sum(lengths)/128,max_stabilization=max(lengths),mean_positive_jumps=sum(jumps)/128))
    # Sufficient certificate from no-descent product inequality, not equivalent to endpoint test.
    shells={};unresolved=[];gaps=[];cap=1000
    for n in range(3,1<<17,2):
        x=n;K=0
        for r in range(1,cap+1):
            x,k=step(x);K+=k
            if x<n:break
        else:unresolved.append(n);continue
        # Earlier steps cannot satisfy this strict certificate by non-descent hypothesis.
        cert=(1<<K)*pow(n,r)>pow(3*n+1,r)
        s=shells.setdefault(n.bit_length()-1,dict(n=0,certificate_at_first_descent=0,max_first_descent=0,first_gap=None))
        s['n']+=1;s['certificate_at_first_descent']+=cert;s['max_first_descent']=max(s['max_first_descent'],r)
        if not cert:
            gap=dict(n=n,r=r,K=K,endpoint=x);gaps.append(gap)
            if s['first_gap'] is None:s['first_gap']=gap
    # Exact maximal run of valuation 1, and obstruction to horizons smaller than bit length.
    witnesses=[]
    for H in (16,64,256,1024,4096):
        n=(1<<(H+1))-1;x=n
        for i in range(H):
            y,k=step(x);assert k==1 and y>x;x=y
        y,k=step(x);assert k==next_growth_valuation(H)
        witnesses.append(dict(bits=n.bit_length(),expansive_steps=H,next_valuation=k))
    return dict(seed=SEED,bit_checks=checks,bit_stats=stats,finite_descent=dict(limit=1<<17,unresolved=unresolved,gaps=gaps,shells=shells),witnesses=witnesses,scope='Bit budget identities are exact but tautological for known positive starts. Finite certificate is sufficient, not a global descent proof.')
if __name__=='__main__':Path('results/v756_758.json').write_text(json.dumps(run(),indent=2)+'\n')
