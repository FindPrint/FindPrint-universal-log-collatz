"""Composition of exact valuation cylinders and obstruction to finite-prefix exclusion."""
from pathlib import Path
from random import Random
import json
from .v716 import odd_step,count_res
from .v721 import prefix,geom_word
ROOT=Path(__file__).resolve().parents[1]

def cylinder(word):
    A,B,K=1,0,0
    for k in word:
        if k<1:raise ValueError('positive valuations required')
        A,B,K=3*A,3*B+(1<<K),K+k
    M=1<<(K+1);R=((1<<K)-B)*pow(A,-1,M)%M
    Y=(A*R+B)>>K
    assert (A*R+B)%(1<<K)==0 and Y%2==1
    return A,B,K,R,M,Y

def compose(u,v):
    A,B,K,R,M,Y=cylinder(u);_,_,L,Q,N,_=cylinder(v)
    assert (Q-Y)%2==0
    # Y+2*A*t == Q (mod 2^(L+1)); divide by 2.
    t=((Q-Y)//2)*pow(A,-1,1<<L)%(1<<L)
    return R+M*t,M*(1<<L)

def run(seed=722029):
    rng=Random(seed);cases=0;intervals=0
    for _ in range(2000):
        u=geom_word(rng,rng.randint(1,24));v=geom_word(rng,rng.randint(1,24))
        R,M=compose(u,v);_,_,_,Q,N,_=cylinder(u+v)
        assert (R,M)==(Q,N) and prefix(R,len(u+v))==u+v
        cases+=1
    for b in range(3,11):
        lo,hi=1<<(b-1),(1<<b)-1
        for _ in range(100):
            u=geom_word(rng,rng.randint(1,3));v=geom_word(rng,rng.randint(1,3));R,M=compose(u,v)
            exact=count_res(R,M,lo,hi);brute=sum(prefix(n,len(u+v))==u+v for n in range(lo|1,hi+1,2))
            assert exact==brute;intervals+=1
    rows=[]
    for r in (1,2,4,8,16,32,64,128,256,512,1024):
        _,_,K,R,M,Y=cylinder((1,)*r)
        assert R==M-1 and Y==2*3**r-1
        # R = 2^(r+1)-1; no positive integer lies in every nested cylinder.
        rows.append({'r':r,'K':K,'modulus_bits':M.bit_length(),'minimum_positive_bits':R.bit_length(),'residue_is_minus_one':R==M-1})
    return {'version':'7.22.0','seed':seed,'composition_cases':cases,'finite_interval_crosschecks':intervals,'nested_expansive_prefixes':rows,'scope':'Every finite concatenation has positive representatives. Nested all-ones cylinders have 2-adic limit -1 and empty intersection in positive integers.'}
if __name__=='__main__':
    a=run();(ROOT/'results/v722.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a,indent=2))
