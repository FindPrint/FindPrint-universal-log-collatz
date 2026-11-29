"""Hybrid finite certificate: exact cylinder survivors followed individually."""
from .v716 import solve,first_in,odd_step
from hashlib import sha256

def finish(j,cap=10000):
    report,nodes=solve(j,return_nodes=True); r=report['r'];lo=1<<j
    survivors=0; still=[]; maxdrop=0; hardest=None; hist={}; ledger=sha256()
    if cap<r: raise ValueError('cap must cover cylinder horizon')
    for K,A,B,upper,R,M in nodes:
        for n in range(first_in(R,M,lo),upper+1,M):
            survivors+=1; x=(A*n+B)>>K; assert x>=n and x%2==1
            s=r
            while s<cap and x>=n:
                x,_=odd_step(x);s+=1
            if x>=n: still.append(str(n));continue
            hist[s]=hist.get(s,0)+1
            if s>maxdrop: maxdrop=s;hardest=n
            ledger.update(f'{n},{s},{x}\n'.encode())
    assert survivors==report['stats'][-1]['surviving_integers']
    return {'j':j,'prefix_depth':r,'odd_count':report['shell_odd_count'],'survivors_after_prefix':survivors,
            'excluded_by_prefix':report['shell_odd_count']-survivors,'excluded_after_prefix':sum(hist.values()),
            'unresolved':still,'cap':cap,'max_first_drop_of_survivors':maxdrop,'hardest_start':hardest,
            'first_drop_histogram_after_prefix':hist,'ordered_tail_ledger_sha256':ledger.hexdigest(),
            'scope':'finite shell; no inference about larger shells'}
if __name__=='__main__':
    import json
    from pathlib import Path
    out=[finish(j) for j in range(16,25)]
    small=[]
    for n in range(3,1<<16,2):
        x=n
        for t in range(1,10001):
            x,_=odd_step(x)
            if x<n: break
        else: small.append(str(n))
    Path('results/v720_small.json').write_text(json.dumps({'odd_starts':32767,'unresolved':small,'cap':10000},indent=2)+'\n')
    Path('results/v720.json').write_text(json.dumps(out,indent=2)+'\n')
    for d in out: print(d['j'],d['survivors_after_prefix'],len(d['unresolved']),d['max_first_drop_of_survivors'],d['hardest_start'])
