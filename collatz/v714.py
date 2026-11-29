"""Exact shell certificate; no floating-point decisions."""
from fractions import Fraction
from math import log2
import json
from pathlib import Path
P,D,U,V=158497,100000,2366267,2500000
BETA=Fraction(P,D)
Q=Fraction(U,V)
J0=16

def shell(j):
    if j<J0: raise ValueError('shell below certified range')
    r=j*D//P
    h=(P*r+D-1)//D
    return r,h

def certify():
    def cmp(j): return pow(3*(1<<j)+1,D) < 1<<(P+D*j)
    checks={'j15_not_certified':not cmp(15),'j16_certified':cmp(16),
            'chernoff_exact':pow(P,P)*pow(V,D)<pow(2*(P-D),P-D)*pow(2*D,D)*pow(U,D),
            'Q_in_unit_interval':0<Q<1,'beta_between_1_and_2':1<BETA<2}
    if not all(checks.values()): raise AssertionError(checks)
    delta=-log2(float(Q))/float(BETA)
    return {'version':'7.14.0','checks':checks,'beta':str(BETA),'Q':str(Q),'j0':J0,
            'alpha':str(1/BETA),'first_shell_r_h':shell(J0),'delta_display_only':delta,
            'count_exponent_display_only':1-delta,'scope':'necessary non-descent constraints; not convergence'}
if __name__=='__main__':
    print(json.dumps(certify(),indent=2))
