"""Arithmetic null: finite-bit uniform cylinders and exact geometric words.
Only valuations certified by the sampled bits are accepted. No Gaussian null replacement.
"""
from random import Random
from pathlib import Path
from fractions import Fraction
from collections import Counter
import json, math
from .v716 import odd_step
from .v715 import cap,counts
from .v717 import cylinder_start
ROOT=Path(__file__).resolve().parents[1]

def prefix(n,r,bits=None):
    word=[]; K=0
    for _ in range(r):
        n,k=odd_step(n);K+=k
        if bits is not None and K+1>bits: return None
        word.append(k)
    return tuple(word)

def geom_word(rng,r):
    word=[]
    for _ in range(r):
        k=1
        while rng.getrandbits(1)==0:k+=1
        word.append(k)
    return tuple(word)

def exhaustive(bits=13,r=4):
    hist=Counter(prefix(n,r,bits) for n in range(1,1<<bits,2));censored=hist.pop(None,0)
    for w,c in hist.items(): assert c==1<<(bits-1-sum(w))
    # Independent count of complete valuation words by total valuation sum.
    expected=sum(math.comb(k-1,r-1)*(1<<(bits-1-k)) for k in range(r,bits))
    assert sum(hist.values())==expected and expected+censored==1<<(bits-1)
    return dict(bits=bits,r=r,residues=1<<(bits-1),words=len(hist),certified=expected,censored=censored)

def run(paths=4096,r=128,bits=512,seed=721029):
    if paths<1 or r<1 or bits<2:raise ValueError('invalid experiment size')
    horizons=[h for h in (1,2,4,8,16,32,64,128) if h<=r]
    if r not in horizons:horizons.append(r)
    rows=[]; raw=[]
    for mode in ('uniform_residue','geometric_realized'):
        rng=Random(seed+(mode=='geometric_realized'));hist=Counter();surv=Counter();term=Counter();totals=[];censored=0
        for i in range(paths):
            if mode=='uniform_residue':
                n=rng.getrandbits(bits)|1;w=prefix(n,r,bits)
            else:
                w=geom_word(rng,r);n=cylinder_start(w,8);assert prefix(n,r)==w
            if w is None:censored+=1;continue
            hist.update(w);K=0;good=True
            for s,k in enumerate(w,1):
                K+=k;good &= K<=cap(s)
                if s in horizons:surv[s]+=good;term[s]+=K<=cap(s)
            totals.append(K);raw.append({'mode':mode,'path':i,'start':str(n),'word':list(w)})
        accepted=len(totals)
        rows.append({'mode':mode,'paths':paths,'accepted':accepted,'censored':censored,'mean_valuation':sum(totals)/(accepted*r) if accepted else None,'valuation_histogram':dict(sorted(hist.items())), 'horizons':[{'r':h,'prefix_hits':surv[h],'terminal_hits':term[h],'exact_prefix_probability':counts(h)['prefix_probability'],'exact_terminal_probability':counts(h)['terminal_probability']} for h in horizons]})
    return {'version':'7.21.0','seed':seed,'r':r,'bits':bits,'exhaustive':exhaustive(),'results':rows,'scope':'IID geometric law is exact on uniform 2-adic odd residues; finite sample censored if bit budget exhausted. Not a law for arbitrary positive-integer orbits, nor a convergence proof.'},raw
if __name__=='__main__':
    a,b=run();(ROOT/'results/v721.json').write_text(json.dumps(a,indent=2)+'\n');(ROOT/'results/v721_paths.jsonl').write_text(''.join(json.dumps(row,separators=(',',':'))+'\n' for row in b));print(json.dumps(a,indent=2))
