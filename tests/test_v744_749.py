import unittest, math
from collatz.v727_730 import residue,step
from collatz.v747_arithmetic import lift
class Lifting(unittest.TestCase):
    def test_small_words(self):
        from itertools import product
        for w in product(range(1,4),repeat=5):
            for i,(r,m,x,t) in enumerate(lift(w),1):
                self.assertEqual((r,m),residue(w[:i]));y=r
                for k in w[:i]:y,v=step(y);self.assertEqual(v,k)
                self.assertEqual(y,x)
    def test_known_word(self):
        self.assertEqual(list(lift([2]*10))[-1][0],1)
        self.assertEqual(list(lift([1]*10))[-1][0],2**11-1)
class Stats(unittest.TestCase):
    def test_holm(self):
        try:from collatz.v744_audit import holm
        except ImportError:self.skipTest('optional statistics unavailable')
        self.assertEqual(holm({'a':.01,'b':.02,'c':.5}),{'a':.03,'b':.04,'c':.5})
    def test_strict_status(self):
        try:
            import numpy as np
            from collatz.v745_estimators import audit_tests
        except ImportError:self.skipTest('optional statistics unavailable')
        class M:
            def _four_noise_tests(self,y,seed):return {'step1_white_noise_q5':{'status':'ok','statistic':.2,'p_value':.2,'null_q025':-.3,'null_q975':.3}}
        self.assertEqual(audit_tests(M(),{'x':np.array([1.,np.nan,2.])},1)['x']['step1_white_noise_q5']['strict_status'],'incomplete_trajectory')
if __name__=='__main__':unittest.main()
