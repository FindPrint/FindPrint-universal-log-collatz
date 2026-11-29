"""Obstruction to finite-residue Lyapunov corrections, including bounded lookahead."""
from pathlib import Path
import json
from .v727_730 import step

def witness(modulus,horizon):
    if modulus<1 or horizon<1:raise ValueError('positive parameters')
    return modulus*(1<<(horizon+1))-1

def run():
    cases=steps=0; rows=[]
    for a in range(9):
        for b in range(7):
            M=2**a*3**b
            for H in (1,2,4,8,16,32,64):
                n=witness(M,H);x=n
                for i in range(1,H+1):
                    y,k=step(x);assert k==1 and y>x and y%M==n%M
                    assert y+1==3**i*((n+1)>>i);x=y;steps+=1
                rows.append(dict(a=a,b=b,H=H,n=str(n),endpoint=str(x)));cases+=1
    return dict(cases=cases,steps=steps,witnesses=rows)
if __name__=='__main__':
    out=run();Path('results/v738_739.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='witnesses'})
