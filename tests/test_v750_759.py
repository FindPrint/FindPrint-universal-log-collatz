import unittest
from itertools import product
from collatz.v727_730 import step
from collatz.v747_arithmetic import lift
class BitBudget(unittest.TestCase):
    def test_exact_chunks(self):
        for n in range(1,512,2):
            x=n;w=[]
            for _ in range(12):x,k=step(x);w.append(k)
            K=0;bits=0
            for (R,M,x,t),k in zip(lift(w),w):
                self.assertEqual(t,(n>>(K+1))%(1<<k));K+=k;bits+=t.bit_count()
                self.assertEqual(bits,(R>>1).bit_count())
            self.assertEqual(R,n);self.assertEqual(bits,n.bit_count()-1)
    def test_descent_gaps(self):
        for n,r,K,y in [(27,37,59,23),(31,35,56,23),(63,34,54,61)]:
            x=n;s=0
            for i in range(r):
                x,k=step(x);s+=k
                if i<r-1:self.assertGreaterEqual(x,n)
            self.assertEqual((x,s),(y,K));self.assertLess(x,n)
            self.assertLessEqual((1<<K)*n**r,(3*n+1)**r)
class Calibration(unittest.TestCase):
    def test_rank(self):
        try:from collatz.v751_split_calibration import rank,fit_score,score
        except ImportError:self.skipTest('optional statistics unavailable')
        self.assertEqual(rank(25.,list(range(24))),.04)
        self.assertEqual(rank(1.,[1.]*24),1.)
        self.assertIsNone(rank(1.,[1.]*18))
        self.assertIsNone(rank(None,[1.]*24))
        params=fit_score([[1,2],[1,2],[1,2],[1,2],[1,2]])
        self.assertEqual(score({'strict_status':'ok','a':1,'b':2},('a','b'),params),0.)
        self.assertIsNone(score({'strict_status':'incomplete_trajectory','a':1,'b':2},('a','b'),params))
    def test_two_sided(self):
        try:from collatz.v750_calibration import p_rank
        except ImportError:self.skipTest('optional statistics unavailable')
        self.assertAlmostEqual(p_rank(10.,[0.]*19),.1)
        self.assertEqual(p_rank(0.,[0.]*19),1.)
        self.assertIsNone(p_rank(None,[0.]*19))
if __name__=='__main__':unittest.main()
