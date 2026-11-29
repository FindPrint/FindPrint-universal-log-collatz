import unittest, math
from types import SimpleNamespace
from collatz.v731_735 import defect,preimage,crt,terminal_class,run
from collatz.v738_739 import run as lyap
from collatz.v727_730 import step,affine,residue
class Exact(unittest.TestCase):
    def test_composition_and_solver(self):
        r=run();self.assertEqual(r['solver_bruteforce_checks'],1000);self.assertEqual(r['composition_checks'],3000)
    def test_lyapunov(self):self.assertEqual(lyap()['steps'],8001)
    def test_empty_interval(self):self.assertEqual(preimage((1,2),100,99,1,100)[2],0)
    def test_terminal(self):
        w=(1,2,3);r,m=residue(w);a,p=terminal_class(w);x=r+5*m
        for k in w:x,v=step(x);self.assertEqual(k,v)
        self.assertEqual(x%p,a)
class DancoWiring(unittest.TestCase):
    def test_cache_and_registry(self):
        try:
            import numpy as np
            from collatz.v740_danco import Danco,Config,enable
        except ImportError:self.skipTest('optional numpy unavailable')
        class Fake:
            calls=[]
            def __init__(self,**kw):self.kw=kw
            def fit(self,x):
                Fake.calls.append(self.kw['calibration_data'] is not None);self.dimension_=2.;self.calibration_data_={'k':self.kw['k'],'N':len(x),'maxdim':x.shape[1]};return self
        e=Danco(Config(),Fake);x=np.random.default_rng(1).normal(size=50)
        self.assertEqual(e.series(x),2.);self.assertEqual(e.series(x+1),2.);self.assertEqual(Fake.calls,[False,True]);self.assertTrue(math.isnan(e.series(np.zeros(50))));self.assertTrue(math.isnan(e.series(np.tile([1.,2.],25))))
        self.assertEqual(e.series(x[:-1]),2.);self.assertFalse(Fake.calls[-1]);self.assertEqual(e.status['constant'],1);self.assertEqual(e.status['duplicate_points'],1)
        names=[('Danco',lambda x:float('nan'),False)]+[(f'e{i}',lambda x:0.,True) for i in range(28)]
        m=SimpleNamespace(ESTIMATORS=names);m._unique_estimators=lambda:m.ESTIMATORS.copy();a=enable(m,backend=Fake)
        self.assertEqual(len(m.ESTIMATORS),29);self.assertNotIn('Danco',m.DIMENSION_NAMES);self.assertEqual(m.ESTIMATORS[0][1](x),2.)
if __name__=='__main__':unittest.main()
