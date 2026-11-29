"""Exact affine composition, CRT exclusions and finite aperiodic prefixes."""
import json, math
from itertools import product
from random import Random
from pathlib import Path
from .v727_730 import step, affine, residue

def defect(n,w):
    A,B,K=affine(w); return ((1<<K)-A)*n-B

def terminal_class(w):
    A,B,K=affine(w);return B*pow(1<<K,-1,A)%A,A

def crt(a,m,b,n):
    if math.gcd(m,n)!=1:raise ValueError('coprime moduli required')
    return (a+m*((b-a)*pow(m,-1,n)%n))%(m*n),m*n

def ceildiv(a,b):return -((-a)//b)

def preimage(w,L,U,Y,Z,non_descent=False):
    """Return first, modulus, count of odd starts in [L,U] with endpoint in [Y,Z]."""
    A,B,K=affine(w); Q=1<<K;R,M=residue(w)
    L=max(1,L,ceildiv(Q*Y-B,A));U=min(U,(Q*Z-B)//A)
    if non_descent:
        a,b,k=1,0,0
        for v in w:
            a,b,k=3*a,3*b+(1<<k),k+v
            if (1<<k)>a:U=min(U,b//((1<<k)-a))
    first=R+ceildiv(L-R,M)*M
    return first,M,max(0,(U-first)//M+1)

def run(seed=731035):
    rng=Random(seed); comp=0; inverse=0; crt_checks=0; solver=0; adversarial=[]
    for _ in range(3000):
        u=tuple(rng.randint(1,5) for _ in range(rng.randint(1,8)));v=tuple(rng.randint(1,5) for _ in range(rng.randint(1,8)))
        R,M=residue(u+v); n=R+rng.randrange(8)*M
        A,B,K=affine(u);C,E,J=affine(v); x=(A*n+B)//(1<<K)
        assert defect(n,u+v)==(1<<J)*defect(n,u)+(1<<K)*defect(x,v)
        assert affine(u+v)==(C*A,C*B+E*(1<<K),K+J);comp+=1
        y=(C*x+E)//(1<<J);a,m=terminal_class(u+v);assert y%m==a;inverse+=1
        b=rng.randrange(3**4); r,q=crt(R,M,b,3**4); assert r%M==R and r%81==b and q==M*81;crt_checks+=1
    for _ in range(1000):
        w=tuple(rng.randint(1,4) for _ in range(rng.randint(1,5))); L=rng.randint(1,500);U=L+rng.randint(0,1000);Y=rng.randint(1,200);Z=Y+rng.randint(0,1000); nd=bool(rng.randrange(2))
        f,m,c=preimage(w,L,U,Y,Z,nd); actual=[]
        for n in range(L|1,U+1,2):
            x=n;ok=True
            for k in w:
                x,j=step(x)
                if j!=k or (nd and x<n):ok=False;break
            if ok and Y<=x<=Z:actual.append(n)
        assert actual==[f+i*m for i in range(c)];solver+=1
    # Irrational mechanical word with slope sqrt(2)-1, generated exactly by isqrt.
    # K_s=s+floor(s*(sqrt(2)-1))=floor(s*sqrt(2)); every prefix expands.
    for r in (16,64,256,1024,4096):
        w=tuple(math.isqrt(2*i*i)-math.isqrt(2*(i-1)**2) for i in range(1,r+1));R,M=residue(w);n=R+M;x=n;K=0
        for i,k in enumerate(w,1):
            x,j=step(x);K+=k;assert j==k and x>n and 3**i>1<<K
        adversarial.append(dict(length=r,start_bits=n.bit_length(),end_bits=x.bit_length(),K=K,word=''.join(map(str,w)),start=str(n),end=str(x)))
    return dict(seed=seed,composition_checks=comp,terminal_checks=inverse,crt_checks=crt_checks,solver_bruteforce_checks=solver,adversarial=adversarial)
if __name__=='__main__':
    out=run();Path('results/v731_735.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='adversarial'});print([{k:v for k,v in a.items() if k not in ('word','start','end')} for a in out['adversarial']])
