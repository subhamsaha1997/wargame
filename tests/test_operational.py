import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from operational import (scenario,optimize,shifts,power,collect,save,validate,
                         ETA_C,ETA_D,ENERGY,POWER,INITIAL,LINE,ALPHA)


class OperationalTests(unittest.TestCase):
    def test_schedule_feasibility_and_terminal_control(self):
        for H in (24,168,720):
            for seed in (0,42,20261207):
                s=scenario(H,np.random.default_rng(seed)); h,z=optimize(s)
                for g,b,soc in ((s['g'],s['b'],s['soc']), (s['g']+h,s['b']-h,s['soc']+z)):
                    self.assertTrue(np.all((g>=-1e-8)&(g<=s['wind']+1e-8)))
                    self.assertTrue(np.all(np.abs(b)<=POWER+1e-8))
                    self.assertTrue(np.all(b[s['mode']==-1]<=1e-8))
                    self.assertTrue(np.all(b[s['mode']==1]>=-1e-8))
                    np.testing.assert_allclose(b[s['mode']==0],0,atol=1e-8)
                    self.assertTrue(np.all((soc>=-1e-8)&(soc<=ENERGY+1e-8)))
                    np.testing.assert_allclose(soc,INITIAL+np.cumsum(ETA_C*np.maximum(-b,0)-np.maximum(b,0)/ETA_D),atol=1e-7)
                    np.testing.assert_allclose(soc[23::24],INITIAL,atol=1e-7)
                    np.testing.assert_allclose(g+b,s['g']+s['b'],atol=1e-8)
                    self.assertTrue(np.all((g+b>=-1e-8)&(g+b+s['rivals']<=LINE+1e-8)))
                self.assertGreaterEqual(s['weight']@h,-1e-8)
                hc,zc=optimize(s,s['coefficient'])
                self.assertAlmostEqual(float(s['coefficient']@hc),0,places=7)

    def test_observation_models(self):
        s=scenario(168,np.random.default_rng(42)); h,z=optimize(s)
        ss=shifts(h[:24],z[:24]); self.assertEqual([len(x) for x in ss],[24,25,48,48])
        np.testing.assert_allclose(ss[0],0); np.testing.assert_allclose(ss[1],0,atol=1e-8)
        for x in ss:
            p,mc,null=power(x,1.,30000,np.random.default_rng(44))
            self.assertLess(abs(p-mc),.02); self.assertLess(abs(null-ALPHA),.02)
        self.assertGreater(power(ss[2],1.,1,np.random.default_rng(0))[0],ALPHA)

    def test_output_and_window_lengths(self):
        for T in (1,4,8,24):
            blocks=collect(24,T,2,3,42,1.)
            self.assertEqual(len(blocks[0][2]),24)
            self.assertEqual(len(blocks[1][2]),4*24//T)
            self.assertEqual(len(blocks[2][2]),2)
            self.assertAlmostEqual(blocks[3][2][0][1],ALPHA)
            if T==24: self.assertAlmostEqual(blocks[3][2][1][1],ALPHA)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'x.dat'; save(p,24,4,2,3,42,1.); text=p.read_text()
            save(p,24,4,2,3,42,1.); self.assertEqual(text,p.read_text())
            self.assertEqual(len(text.split('\n\n\n')),4)
        for args in ((4,4,2,3,42,1.),(24,5,2,3,42,1.),(24,4,1,3,42,1.),(24,4,2,0,42,1.),(24,4,2,3,-1,1.),(24,4,2,3,42,np.nan)):
            with self.assertRaises(ValueError): validate(*args)


if __name__=='__main__': unittest.main()
