import unittest,json
from pathlib import Path
from collections import Counter
from collatz.v721 import exhaustive, prefix, run as run721
from collatz.v722 import cylinder,compose,run as run722
from collatz.v723 import cycle_min_bound,run as run723
ROOT=Path(__file__).resolve().parents[1]

def direct(n,r):
    w=[]
    for _ in range(r):
        y=3*n+1;k=0
        while y%2==0:y//=2;k+=1
        w.append(k);n=y
    return w

class ContinuationTests(unittest.TestCase):
    def test_uniform_counts(self):
        a=exhaustive();self.assertEqual(a['certified']+a['censored'],a['residues']);self.assertEqual(a['words'],495)
    def test_all_saved_paths_independently(self):
        modes=Counter();hist={};sums=Counter()
        with (ROOT/'results/v721_paths.jsonl').open() as f:
            for line in f:
                a=json.loads(line);w=a['word'];n=int(a['start']);mode=a['mode'];self.assertEqual(direct(n,len(w)),w)
                modes[mode]+=1;sums[mode]+=sum(w);hist.setdefault(mode,Counter()).update(w)
        d=json.loads((ROOT/'results/v721.json').read_text())
        for a in d['results']:
            mode=a['mode'];self.assertEqual(modes[mode],a['accepted']);self.assertEqual(dict(hist[mode]),{int(k):v for k,v in a['valuation_histogram'].items()});self.assertEqual(sums[mode]/(modes[mode]*d['r']),a['mean_valuation'])
        self.assertEqual(sum(modes.values()),8192)
    def test_arithmetic_mc_small_reproducible(self):
        a,b=run721(paths=32,r=8,bits=64);c,d=run721(paths=32,r=8,bits=64);self.assertEqual((a,b),(c,d))
    def test_composition_independent(self):
        for u,v in [((1,),(2,)),((3,1),(5,2)),((1,)*12,(1,2,3)),((2,),(2,)*8)]:
            R,M=compose(u,v)
            for t in [0,1,3]:self.assertEqual(direct(R+t*M,len(u+v)),list(u+v))
            self.assertEqual(M,1<<(1+sum(u+v)))
        self.assertEqual(run722(),json.loads((ROOT/'results/v722.json').read_text()))
    def test_all_cycle_minimum_bounds(self):
        d=json.loads((ROOT/'results/v723.json').read_text());self.assertEqual(d['periods_excluded'],512)
        for a in d['rows']:
            r,k,m=a['r'],a['minimum_K'],a['upper_bound_cycle_minimum'];self.assertLess(1<<(k-1),3**r);self.assertGreater(1<<k,3**r)
            self.assertGreaterEqual((3*m+1)**r,(1<<k)*m**r);self.assertLess((3*(m+1)+1)**r,(1<<k)*(m+1)**r)
            self.assertLess(m,d['verified_descent_limit_exclusive'])
        self.assertEqual(run723(),d)
if __name__=='__main__':unittest.main()
