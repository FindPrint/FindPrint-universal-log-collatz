"""Exact weighted prefix counts; DP over positive valuation compositions."""
from fractions import Fraction
from math import comb
from .v714 import P,D

def cap(s): return (P*s-1)//D  # strict K_s < beta*s

def counts(r):
    if r<1: raise ValueError('r>=1')
    dp={0:1}
    for s in range(1,r+1):
        # sum of all earlier word counts with smaller total K
        nxt={}; running=0
        for k in range(1,cap(s)+1):
            running+=dp.get(k-1,0)
            if running: nxt[k]=running
        dp=nxt
    c=cap(r)
    a=sum(v<<(c-k) for k,v in dp.items())
    b=sum(comb(k-1,r-1)<<(c-k) for k in range(r,c+1))
    assert a<=b<=r*a  # rotation lemma, independent of ordering weights
    return {'r':r,'cap':c,'prefix_words':sum(dp.values()),'terminal_words':sum(comb(k-1,r-1) for k in range(r,c+1)),
            'prefix_numerator':a,'terminal_numerator':b,'denominator':1<<c,
            'prefix_probability':float(Fraction(a,1<<c)), 'terminal_probability':float(Fraction(b,1<<c)), 'prefix_over_terminal':float(Fraction(a,b))}
