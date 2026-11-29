"""Independent exact experiments: repeated blocks, residues and finite descent."""
from random import Random
from hashlib import sha256
import json

def step(n):
    if n <= 0 or n % 2 == 0: raise ValueError('positive odd integer required')
    y=3*n+1; k=(y & -y).bit_length()-1
    return y >> k,k

def affine(word):
    A,B,K=1,0,0
    for k in word:
        if k<1: raise ValueError('positive valuations required')
        A,B,K=3*A,3*B+(1<<K),K+k
    return A,B,K

def residue(word):
    A,B,K=affine(word); M=1<<(K+1)
    return ((1<<K)-B)*pow(A,-1,M)%M,M

def valuation(x):
    if not x: raise ValueError('zero has infinite valuation')
    return (abs(x)&-abs(x)).bit_length()-1

def repeated_blocks(n,word):
    A,B,K=affine(word)
    if not K: raise ValueError('empty word')
    delta=((1<<K)-A)*n-B
    return None if not delta else max(0,(valuation(delta)-1)//K)

def run(seed=727030):
    rng=Random(seed); cases=0; longest=0; ledger=sha256(); stabilization=[]
    for _ in range(2000):
        w=tuple(rng.randrange(1,5) for _ in range(rng.randrange(1,9)))
        q=rng.randrange(1,9); R,M=residue(w*q); n=R+M*rng.randrange(0,16)
        bound=repeated_blocks(n,w); x=n; got=0
        for _ in range(12):
            obs=[]
            for k in w: x,k1=step(x);obs.append(k1)
            if tuple(obs)!=w: break
            got+=1
        assert got==min(12,bound) if bound is not None else got==12
        longest=max(longest,got);cases+=1
        ledger.update(f'{w},{n},{bound},{got}\n'.encode())
    for bits in (16,32,64,128,256,512):
        depths=[]
        for _ in range(128):
            n=rng.getrandbits(bits)|1|(1<<(bits-1)); x=n; A,B,K=1,0,0; prev=0
            for r in range(1,bits+1):
                x,k=step(x); A,B,K=3*A,3*B+(1<<K),K+k; M=1<<(K+1)
                R=((1<<K)-B)*pow(A,-1,M)%M
                assert prev<=R<=n and (n-R)%M==0
                if R==n:
                    assert K+1>=bits
                    depths.append(r);break
                prev=R
            else: raise AssertionError('stabilization must occur by bit length')
        stabilization.append({'bits':bits,'starts':len(depths),'min':min(depths),'max':max(depths),'mean':sum(depths)/len(depths)})
    # Independent brute finite certificate, with no statistical inference.
    cap=1000; limit=1<<20; unresolved=[]; maximum=0; hardest=None; digest=sha256()
    for n in range(3,limit,2):
        x=n
        for r in range(1,cap+1):
            x,_=step(x)
            if x<n: break
        else: unresolved.append(n);continue
        if r>maximum: maximum,hardest=r,n
        digest.update(f'{n},{r},{x}\n'.encode())
    return {'seed':seed,'repeated_block_cases':cases,'longest_observed_capped':longest,'repeat_ledger_sha256':ledger.hexdigest(),'stabilization':stabilization,'finite_descent':{'limit_exclusive':limit,'starts':limit//2-1,'unresolved':unresolved,'maximum_first_descent':maximum,'hardest':hardest,'ledger_sha256':digest.hexdigest()}}

if __name__=='__main__': print(json.dumps(run(),indent=2))
