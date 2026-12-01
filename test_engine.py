import unittest
from engine import calculate, MODELS
class TestEngine(unittest.TestCase):
    def test_catalogue(self):
        for m in MODELS:
            x=calculate(m,5,.5,2)
            self.assertGreater(x['B']['EI'],x['A']['EI']); self.assertLess(x['B']['d'],x['A']['d']); self.assertGreater(x['n'],0)
    def test_reference(self):
        x=calculate(276,5,.5,2)
        self.assertAlmostEqual(x['mass'],55.2); self.assertAlmostEqual(x['A']['EI'],1324.8)
    def test_weak_connection(self):
        self.assertLess(calculate(276,5,.5,2,K=.001)['n'],.001)
if __name__=='__main__': unittest.main()
