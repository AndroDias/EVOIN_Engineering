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
class TestSpacing(unittest.TestCase):
    def test_spacing(self):
        a=calculate(276,5,.5,2,s=500); b=calculate(276,5,.5,2,s=600)
        self.assertLess(b['mass'],a['mass']); self.assertGreater(b['M'],a['M']); self.assertGreater(b['A']['d'],a['A']['d']); self.assertLess(b['A']['freq'],a['A']['freq']); self.assertLess(b['U'],a['U']); self.assertEqual(b['effective_width'],600)
    def test_vibration_spacing(self):
        from engine import vibration, SUPPORTS
        x=calculate(276,5,.5,2,s=600)
        v=vibration(x['A']['EI'],5,SUPPORTS[0],x['mass']+.5*1000/9.81,width=.6)
        self.assertAlmostEqual(v['freq'],x['A']['freq']); self.assertAlmostEqual(v['longitudinal'],x['A']['EI']/.6)
class TestReview(unittest.TestCase):
    def test_creep_and_shear(self):
        x=calculate(276,5,.5,2)
        self.assertAlmostEqual(x['kdef_connection'],2*(.6*.8)**.5)
        self.assertAlmostEqual(x['kv'],2.75/3.5)
        self.assertIn('Corte composto (B.93; indicativo)',x['B']['checks'])
    def test_shear_rectangular(self):
        x=calculate(276,5,.5,2)
        self.assertAlmostEqual(x['A']['checks']['Corte (estimativa)'],1.5*x['V']*1000/(100*240)/(2.75*.8/1.25))
if __name__=='__main__': unittest.main()

class TestCoeficientes(unittest.TestCase):
    def test_classes(self):
        from engine import coeficientes
        c=coeficientes(3,'Curta duração',3,True)
        self.assertEqual((c['kmod'],c['kw'],c['kp'],c['ksys']),(.8,2.,2.5,1.1))
        with self.assertRaises(ValueError): coeficientes(3,'Permanente',2)
    def test_ksys(self):
        a=calculate(276,5,.5,2); b=calculate(276,5,.5,2,ksys=1.1)
        self.assertAlmostEqual(a['A']['checks']['Flexão GL24h']/b['A']['checks']['Flexão GL24h'],1.1)
        self.assertEqual(a['A']['d'],b['A']['d'])


def test_combinacoes():
    from engine import combinacoes, calculate
    c=combinacoes(2,3,.7,.5,.3)
    assert abs(c['ELU fundamental (6.10)']-7.2)<1e-9
    assert c['ELS frequente']==3.5
    assert c['ELS quase permanente']==2.9
    x=calculate(276,5,.5,2,gamma_g=1.2,gamma_q=1.4)
    assert abs(x['M']-x['combinacoes']['ELU fundamental (6.10)']*.5*25/8)<1e-9


def test_independent_reference():
    # Independent hand calculation: 100 x 240 mm, 5 m, 500 mm spacing.
    x=calculate(276,5,.5,2)
    assert abs(x['mass']-55.2)<1e-9
    assert abs(x['M']-((1.35*(.5+55.2*9.81/1000)+1.5*2)*.5*25/8))<1e-8
    assert abs(x['V']-(1.35*(.5+55.2*9.81/1000)+1.5*2)*.5*5/2)<1e-8
    assert abs(x['A']['d']-(5*(.5+55.2*9.81/1000+2)*.5*5000**4/(384*11500*(100*240**3/12))))<1e-8


def test_stress_signs():
    from engine import SUPPORTS
    for support in SUPPORTS:
        z=calculate(276,5,.5,2,support=support)['diagramas']['secao']
        sign=1 if support==SUPPORTS[0] else -1
        assert sign*z['madeira_A'][0]>0
        assert sign*z['madeira_B'][1]<0
        assert sign*z['placa_inf'][0]>0
        assert sign*z['placa_sup'][1]<0


def test_fourier_convergence():
    from validar import referencia
    a,_=referencia(termos=51); b,_=referencia(termos=101)
    assert abs(a-b)<1e-5

def test_fourier_comparison():
    from validar import referencia
    for m in (196,276,396):
        for L in (3,5,8):
            for s in (400,600):
                for K in (500,1500,5000):
                    d=calculate(m,L,.5,2,K=K,s=s)['B']['d']; r,_=referencia(m,L,K=K,s=s)
                    assert abs(d/r-1)<.03
