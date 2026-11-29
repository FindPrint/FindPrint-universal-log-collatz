"""Exact incremental canonical lifting and witnesses for bounded corrections."""
import math,json
from random import Random
from pathlib import Path
from .v727_730 import step,residue

def lift(word):
    R,M,A,x=1,2,1,1
    for k in word:
        if k<1:raise ValueError('positive valuations required')
        q=1<<k
        t=((q//2-(3*x+1)//2)*pow(3*A,-1,q))%q
        R+=M*t; M*=q; x=(3*x+1+6*A*t)//q; A*=3
        assert R%2==1 and 0<R<M and x%2==1
        yield R,M,x,t

def run(seed=747029):
    rng=Random(seed);checks=0; paths={}; r=4096
    words={'ones':[1]*r,'twos':[2]*r,'mechanical':[math.isqrt(2*i*i)-math.isqrt(2*(i-1)**2) for i in range(1,r+1)],'geometric':[1+next(j for j in range(64) if rng.getrandbits(1)) for _ in range(r)]}
    for name,w in words.items():
        old=1; jumps=0; records=[]
        for i,(R,M,x,t) in enumerate(lift(w),1):
            assert R>=old; jumps+=t!=0;old=R
            if i in (1,2,4,8,16,32,64,128,256,512,1024,2048,4096):
                assert (R,M)==residue(w[:i]);checks+=1
                records.append(dict(r=i,residue_bits=R.bit_length(),modulus_bits=M.bit_length(),jumps=jumps))
        paths[name]=records
    for _ in range(1000):
        n=rng.randrange(1,1<<128)|1; x=n;w=[]
        for i in range(64):x,k=step(x);w.append(k)
        for i,(R,M,x,t) in enumerate(lift(w),1):assert R==n%M;checks+=1
    # Exact witness: n_i grows by > 3/2 per step over L all-one steps.
    witness_checks=0
    for L in (16,32,64,128,256,512,1024):
        n=(1<<(L+1))-1;x=n
        for _ in range(L):
            y,k=step(x);assert k==1 and 2*y>3*x;x=y;witness_checks+=1
    return dict(seed=seed,canonical_checks=checks,witness_steps=witness_checks,paths=paths)
if __name__=='__main__':
    out=run();Path('results/v747_arithmetic.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='paths'});print({k:v[-1] for k,v in out['paths'].items()})
