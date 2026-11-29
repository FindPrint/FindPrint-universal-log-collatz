"""Exact finite-shell exclusion using affine congruences and interval bounds."""
from .v714 import shell
from .v715 import cap

def v2(x):
    if x<=0: raise ValueError('positive integer required')
    return (x & -x).bit_length()-1

def odd_step(n):
    if n<=0 or n%2!=1: raise ValueError('positive odd integer required')
    x=3*n+1; k=v2(x); return x>>k,k

def first_in(res,mod,lo): return lo+(res-lo)%mod

def count_res(res,mod,lo,hi):
    a=first_in(res,mod,lo)
    return max(0,1+(hi-a)//mod)

def solve(j,r=None,return_nodes=False):
    default,_=shell(j)
    r=default if r is None else r
    if not 1<=r<=default: raise ValueError('1<=r<=floor(j/beta)')
    lo,hi=1<<j,(1<<(j+1))-1
    nodes=[(0,1,0,hi,1,2)] # K,A,B,upper,res,mod
    stats=[]
    for s in range(1,r+1):
        nxt=[]; affine_pruned=0; empty_pruned=0
        for K,A,B,upper,res,mod in nodes:
            for k in range(1,cap(s)-K+1):
                K1=K+k; A1=3*A; B1=3*B+(1<<K)
                M=1<<(K1+1); R=((1<<K1)-B1)*pow(A1,-1,M)%M
                assert R%mod==res
                top=upper
                if (1<<K1)>A1: top=min(top,B1//((1<<K1)-A1))
                if top<lo: affine_pruned+=1; continue
                if count_res(R,M,lo,top)==0: empty_pruned+=1; continue
                nxt.append((K1,A1,B1,top,R,M))
        nodes=nxt
        stats.append({'depth':s,'branches':len(nodes),'surviving_integers':sum(count_res(R,M,lo,top) for _,_,_,top,R,M in nodes),
                      'affine_pruned_branches':affine_pruned,'empty_congruence_branches':empty_pruned})
    result={'j':j,'r':r,'shell_odd_count':1<<(j-1),'stats':stats}
    return (result,nodes) if return_nodes else result

def brute(j,r):
    out=[0]*r
    for n in range((1<<j)+1,1<<(j+1),2):
        x=n
        for s in range(r):
            x,_=odd_step(x)
            if x<n: break
            out[s]+=1
    return out
