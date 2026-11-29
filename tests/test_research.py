import unittest,json,csv,math
from pathlib import Path
from fractions import Fraction
from collatz.v714 import certify,shell
from collatz.v715 import counts,cap
from collatz.v716 import solve,odd_step,count_res
from collatz.v717 import cylinder_start,iterate_reduced,run
from collatz.v720 import finish
ROOT=Path(__file__).resolve().parents[1]

def direct_step(n):
    y=3*n+1;k=0
    while y%2==0:y//=2;k+=1
    return y,k

class ExactTests(unittest.TestCase):
    def test_certificate(self): self.assertTrue(all(certify()['checks'].values()))
    def test_shell_uniformity(self):
        for j in range(16,100000,97):
            r,h=shell(j);self.assertLessEqual(h,j);self.assertGreater(r,0)
    def test_exact_valuation_counts(self):
        for r in range(1,9):
            d=counts(r);c=cap(r);pre=term=0
            for n in range(1,1<<(c+1),2):
                x=n;K=0;good=True
                for s in range(1,r+1):
                    x,k=direct_step(x);K+=k;good &= K<=cap(s)
                    if K>c:break
                if K<=c:
                    term+=1;pre+=int(good)
            self.assertEqual((pre,term),(d['prefix_numerator'],d['terminal_numerator']))
    def test_cylinders(self):
        for word in [[1],[2],[1,1,2,3],[3,5,1,2,8]]:
            n=cylinder_start(word,3)
            for i in range(5):
                x=n+i*(1<<(sum(word)+1));obs=[]
                for _ in word:x,k=direct_step(x);obs.append(k)
                self.assertEqual(obs,word)
    def test_solver_independent(self):
        for j in [16,17]:
            a=solve(j);b=[0]*a['r']
            for n in range((1<<j)+1,1<<(j+1),2):
                x=n
                for s in range(a['r']):
                    x,_=direct_step(x)
                    if x<n:break
                    b[s]+=1
            self.assertEqual(b,[v['surviving_integers'] for v in a['stats']])
    def test_hybrid_counts(self):
        a=finish(16); self.assertEqual(a['unresolved'],[])
        self.assertEqual(a['excluded_by_prefix']+a['excluded_after_prefix'],a['odd_count'])
        hist={};r=a['prefix_depth']
        for n in range((1<<16)+1,1<<17,2):
            x=n
            for s in range(1,10001):
                x,_=direct_step(x)
                if x<n:break
            else:self.fail('unresolved')
            if s>r:hist[s]=hist.get(s,0)+1
        self.assertEqual(hist,a['first_drop_histogram_after_prefix'])
    def test_adversarial(self):
        for k in range(2,25):
            y,w=iterate_reduced((1<<k)-1,k); self.assertEqual((y,w),(3**k-1,'1'*k))
            y,w=iterate_reduced(8**k-10,3*k);self.assertEqual((y,w),(9**k-10,'011'*k))
    def test_hybrid_saved(self):
        rows=json.loads((ROOT/'results/v720.json').read_text());small=json.loads((ROOT/'results/v720_small.json').read_text());self.assertEqual([a['j'] for a in rows],list(range(16,25)))
        self.assertFalse(small['unresolved']);self.assertTrue(all(not a['unresolved'] and a['excluded_by_prefix']+a['excluded_after_prefix']==a['odd_count'] for a in rows));self.assertEqual(sum(a['odd_count'] for a in rows)+small['odd_starts'],(1<<24)-1)
    def test_statistical_raw_exact(self):
        previous={};nrows=0
        with (ROOT/'results/v718_raw.csv').open(newline='') as f:
            for r in csv.DictReader(f):
                nrows+=1;a,b,k=int(r['n_before']),int(r['n_after']),int(r['k']);name=r['cohort']
                self.assertEqual((b,k),direct_step(a));self.assertEqual(int(r['correction_exact_denominator']),3*a)
                if name in previous:self.assertEqual(a,previous[name])
                previous[name]=b
        self.assertEqual(nrows,1280)
    def test_statistical_saved(self):
        d=json.loads((ROOT/'results/v718.json').read_text());self.assertEqual(len(d['results']),32);self.assertEqual(d['noise_test_slots'],3712)
        for row in d['results']:
            self.assertEqual(len(row['estimators']),29);self.assertEqual(len(row['mc']['estimators']),29);self.assertEqual(row['mc']['n_paths'],50);self.assertIsNone(row['estimators']['Danco']);self.assertTrue(all(len(t)==4 for t in row['tests'].values()))
            if row['constant_axis']:self.assertTrue(all(x==0 for x in row['zscore']))
        self.assertEqual(d['valid_mc_evaluations'],sum(v['n_valid'] for r in d['results'] for v in r['mc']['estimators'].values()))
if __name__=='__main__':unittest.main()
