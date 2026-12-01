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

class TestSupports(unittest.TestCase):
    def test_supports(self):
        from engine import SUPPORTS
        a,b,c=[calculate(276,5,.5,2,support=s) for s in SUPPORTS]
        self.assertAlmostEqual(b['M']/a['M'],2/3)
        self.assertAlmostEqual(c['M']/a['M'],4)
        self.assertAlmostEqual(b['A']['d']/a['A']['d'],.2)
        self.assertAlmostEqual(c['A']['d']/a['A']['d'],9.6)
        self.assertAlmostEqual(c['V']/a['V'],2)
        self.assertAlmostEqual(b['axial_diagram'][50],b['n']/2)
        self.assertAlmostEqual(c['axial_diagram'][0],-c['n'])

class TestNails(unittest.TestCase):
    def test_nail(self):
        from engine import nail_properties
        x=nail_properties(5,18,47,600,420,25,25,10000,.8)
        self.assertGreater(x['K'],0)
        self.assertGreater(x['Rd'],0)
        self.assertAlmostEqual(x['Rd'],x['Rk']*.8/1.3)

class TestVibration(unittest.TestCase):
    def test_point_load(self):
        from engine import vibration, SUPPORTS
        a,b,c=[vibration(1000,5,s,100) for s in SUPPORTS]
        self.assertAlmostEqual(a['point_deflection'],1000*125/(48*1000))
        self.assertAlmostEqual(b['point_deflection']/a['point_deflection'],.25)
        self.assertAlmostEqual(c['point_deflection']/a['point_deflection'],16)
        self.assertGreater(b['freq'],a['freq']); self.assertLess(c['freq'],a['freq'])
    def test_mass_and_force(self):
        from engine import vibration, SUPPORTS
        a=vibration(1000,5,SUPPORTS[0],100)
        b=vibration(1000,5,SUPPORTS[0],400,force=2)
        self.assertAlmostEqual(a['freq']/b['freq'],2)
        self.assertAlmostEqual(a['compliance'],b['compliance'])
class TestOptimization(unittest.TestCase):
    def test_catalogue(self):
        from engine import optimize, SUPPORTS
        for support in SUPPORTS:
            rows=optimize(5,.5,2,support=support)
            self.assertEqual(len(rows),12)
            self.assertTrue(all(r['eligible']==(r['util']<=1) for r in rows))
            self.assertTrue(all('Resistência da junta' in r['pending'] for r in rows if r['key']=='B'))
    def test_impossible(self):
        from engine import optimize
        self.assertFalse(any(r['eligible'] for r in optimize(20,10,20)))
    def test_vibration_toggle(self):
        from engine import optimize
        a=optimize(5,.5,2,include_vibration=False)
        b=optimize(5,.5,2,include_vibration=True)
        self.assertTrue(all(y['util']>=x['util'] for x,y in zip(a,b)))
class TestSpacing(unittest.TestCase):
    def test_spacing(self):
        a=calculate(276,5,.5,2,s=500); b=calculate(276,5,.5,2,s=600)
        self.assertLess(b['mass'],a['mass']); self.assertGreater(b['M'],a['M']); self.assertGreater(b['A']['d'],a['A']['d']); self.assertLess(b['A']['freq'],a['A']['freq']); self.assertLess(b['U'],a['U']); self.assertEqual(b['effective_width'],600)
    def test_vibration_spacing(self):
        from engine import vibration, optimize, SUPPORTS
        x=calculate(276,5,.5,2,s=600)
        v=vibration(x['A']['EI'],5,SUPPORTS[0],x['mass']+.5*1000/9.81,width=.6)
        self.assertAlmostEqual(v['freq'],x['A']['freq']); self.assertAlmostEqual(v['longitudinal'],x['A']['EI']/.6)
        row=next(r for r in optimize(5,.5,2,s=600,include_vibration=True) if r['model']==276 and r['key']=='A')
        self.assertAlmostEqual(row['frequency'],v['freq'])
class TestScope(unittest.TestCase):
    def test_scope(self):
        from engine import optimize
        for row in optimize(5,.5,2):
            self.assertIsNone(row['frequency'])
            self.assertNotIn('local',row['governing'].lower())
            self.assertIn('Verificações locais do contraplacado fora do âmbito',row['pending'])
if __name__=='__main__': unittest.main()
