"""Deterministic adversarial families; capped paths are not divergence."""
from .v716 import odd_step
from random import Random

def reduced_step(n): return (3*n+1)//2 if n%2 else n//2

def iterate_reduced(n,k):
    word=[]
    for _ in range(k):
        word.append(str(n%2)); n=reduced_step(n)
    return n,''.join(word)

def trace(n,cap=100000):
    if n<1: raise ValueError('positive start required')
    n0=n; peak=n; drop=None; ds=None; ksum=0
    for t in range(cap+1):
        if n==1: return {'status':'reached_one','steps':t,'first_drop_step':ds,'first_drop_value':str(drop) if drop is not None else None,'peak_bits':peak.bit_length(),'valuation_sum':ksum}
        if t==cap: break
        n,k=odd_step(n); ksum+=k; peak=max(peak,n)
        if drop is None and n<n0: drop=n; ds=t+1
    return {'status':'capped','steps':cap,'first_drop_step':ds,'first_drop_value':str(drop) if drop is not None else None,'peak_bits':peak.bit_length(),'valuation_sum':ksum}

def cylinder_start(word, extra_bits=0):
    A,B,K=1,0,0
    for k in word:
        if k<1: raise ValueError('positive valuations')
        A,B,K=3*A,3*B+(1<<K),K+k
    M=1<<(K+1); R=((1<<K)-B)*pow(A,-1,M)%M
    return R+M*(1<<extra_bits)

def run():
    rows=[]; rng=Random(1729)
    def add(family,k,n,cert=None):
        # Convert even starts to their odd part; original start is retained.
        odd=n//(n&-n)
        row={'family':family,'parameter':k,'start':str(n),'start_bits':n.bit_length(),'odd_start':str(odd),'prefix_certificate':cert}
        row.update(trace(odd)); rows.append(row)
    for k in [8,16,32,64,128,256,512,1024,2048,4096]:
        n=(1<<k)-1; y,w=iterate_reduced(n,k)
        assert y==3**k-1 and w=='1'*k
        add('all_odd_reduced_prefix',k,n,{'length':k,'verified':True})
    for k in [2,4,8,16,32,64,128,256,512,1024]:
        n=8**k-10; y,w=iterate_reduced(n,3*k)
        assert y==9**k-10 and w=='011'*k
        add('period_011_shadow',k,n,{'length':3*k,'verified':True})
    for length in [9,36,90,180,360]:
        # Exact reduced-map cylinder: determine parity word by lifting one bit at a time.
        word=('010110111'*((length+8)//9))[:length]
        R=0
        for i,b in enumerate(word):
            y,_=iterate_reduced(R,i)
            if y%2!=int(b): R+=1<<i
        n=R+(1<<length); _,w=iterate_reduced(n,length)
        assert w==word
        add('mixed_return_shadow',length,n,{'length':length,'verified':True})
    for length in [16,64,128,256,512,1024]:
        for kind in ['geometric','expansive']:
            ks=[]
            for _ in range(length):
                k=1
                while rng.random()<(0.5 if kind=='geometric' else 0.15): k+=1
                ks.append(k)
            n=cylinder_start(ks,16); x=n
            for k in ks:
                x,obs=odd_step(x); assert obs==k
            add('valuation_'+kind,length,n,{'length':length,'verified':True})
    for bits in [128,512,1024,2048,4096]:
        for i in range(3): add('seeded_random_odd',bits,(1<<(bits-1))|rng.getrandbits(bits-1)|1)
    add('negative_control_fixed_one',1,1)
    return rows
