import unittest
from itertools import product
from collatz.v727_730 import repeated_blocks,step,residue
class BlockTests(unittest.TestCase):
    def test_exhaustive_small(self):
        for length in range(1,4):
            for w in product(range(1,4),repeat=length):
                for n in range(1,256,2):
                    b=repeated_blocks(n,w); x=n; got=0
                    for _ in range(10):
                        obs=[]
                        for k in w:
                            x,k1=step(x);obs.append(k1)
                        if tuple(obs)!=w:break
                        got+=1
                    self.assertEqual(got,10 if b is None else min(10,b))
    def test_residue(self):
        for n in range(1,256,2):
            w=[];x=n
            for _ in range(10):
                x,k=step(x);w.append(k);r,m=residue(w)
                self.assertEqual(r,n%m)
                self.assertEqual(r==n,m>n)
