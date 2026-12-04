import random
import unittest
from fractions import Fraction as Q
from itertools import product

from switchback import ALTERNATING, PAIRED, bounds, outlet, rows


class TestSwitchback(unittest.TestCase):
    def test_example(self):
        b=list(range(420,427))
        self.assertEqual(bounds(ALTERNATING, outlet(ALTERNATING,b,8,4),1).low, Q(7,2))
        self.assertIsNone(bounds(ALTERNATING, outlet(ALTERNATING,b,8,4),1).high)
        r=bounds(PAIRED, outlet(PAIRED,b,8,4),1)
        self.assertEqual((r.low,r.high),(11,13))

    def test_alternating_two_worlds(self):
        b=list(range(420,427))
        b2=[x+12 for x in b]
        self.assertEqual(outlet(ALTERNATING,b,8,4),outlet(ALTERNATING,b2,20,16))

    def test_all_sequences(self):
        for u in product(range(2), repeat=8):
            y=outlet(u,range(420,427),8,4)
            r=bounds(u,y,1)
            optimum=any(abs(x+z)==2 for x,z in rows(u))
            self.assertEqual(optimum, any(u[i:i+4] in ((0,1,1,0),(1,0,0,1))
                                          for i in range(5)))
            if optimum:
                self.assertEqual((r.low,r.high),(11,13))
            elif r.high is not None:
                self.assertGreaterEqual(r.high-r.low,4)

    def test_random_witnesses(self):
        rng=random.Random(823)
        for _ in range(200):
            u=tuple(rng.randrange(2) for _ in range(8))
            b=[Q(420),Q(421)]
            for _ in range(5):
                b.append(2*b[-1]-b[-2]+Q(rng.randrange(-2,3),2))
            a,c=Q(rng.randrange(8),2),Q(rng.randrange(8),2)
            y=outlet(u,b,a,c)
            r=bounds(u,y,1)
            self.assertLessEqual(r.low,a+c)
            if r.high is not None:
                self.assertGreaterEqual(r.high,a+c)
            for g in (r.low_gains,r.high_gains):
                if g is not None:
                    reconstructed=[v+g[0]*s+g[1]*t for v,s,t in zip(y,u[1:],u)]
                    self.assertTrue(all(abs(z-2*y+x)<=1 for x,y,z in
                                        zip(reconstructed,reconstructed[1:],reconstructed[2:])))

    def test_zero_curvature(self):
        x=bounds((0,1,1,0),(400,395,402),0)
        self.assertEqual((x.low,x.high),(12,12))

    def test_bad_input_and_refutation(self):
        with self.assertRaises(ValueError):
            bounds((0,0,0,0),(0,0,5),1)
        with self.assertRaises(ValueError):
            bounds((0,0,1,2),(0,0,0),1)
        with self.assertRaises(ValueError):
            bounds((0,1,1,0),(0,0),1)


if __name__=="__main__":
    unittest.main()
