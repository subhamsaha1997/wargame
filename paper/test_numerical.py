import tempfile
import unittest
from pathlib import Path
import numpy as np
from numerical import calculate, week, weights, export, K, ALPHA


class PaperTests(unittest.TestCase):
    def test_directional_slopes(self):
        _,q,_,s,m=week(42)
        cp,cm=weights(q,s,m)
        step=1e-5
        base=export(q,q,s)
        np.testing.assert_allclose(cp,np.maximum(0,m*(export(q+step,q,s)-base)/step),rtol=1e-4,atol=1e-6)
        np.testing.assert_allclose(cm,np.maximum(0,m*(export(q-step,q,s)-base)/step),rtol=1e-4,atol=1e-6)

    def test_full_suite(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp); calculate(out,42,4000)
            def read(name): return np.genfromtxt(out/(name+'.csv'),delimiter=',',names=True)
            a=read('02-frontier'); good=a['ray_feasible']==1
            np.testing.assert_allclose(a['analytic_aligned'][good],a['bounded_aligned'][good],atol=1e-7)
            a=read('02-power')
            for name in ('aligned','omnibus'):
                self.assertLess(np.max(abs(a[name]-a[name+'_mc'])),.04)
            a=read('03-witnesses'); valid=np.isfinite(a['envelope_bound'])
            self.assertTrue(np.all(a['ratio'][valid]<=a['envelope_bound'][valid]+1e-7))
            self.assertTrue(np.all(a['power']<=.8+1e-8))
            a=read('04-fine'); self.assertLess(np.max(a['max_residual']),1e-6)
            a=read('05-storage'); self.assertTrue(np.allclose(a['g_claim']+a['b_claim'],a['aggregate']))
            self.assertTrue(np.all((a['b_claim']>=0)&(a['b_claim']<=5)))
            self.assertTrue(np.all((a['g_claim']>=0)&(a['g_claim']<=10)))
            np.testing.assert_allclose(a['soc_claim'],22-np.cumsum(a['b_claim'])/.9)
            self.assertAlmostEqual(a['soc_claim'][-1],a['soc_nom'][-1]); self.assertGreater(a['gain'].sum(),0)
            a=read('05-power'); null=a['model']<=1
            np.testing.assert_allclose(a['power'][null],ALPHA,atol=1e-12)
            self.assertLess(np.max(abs(a['power']-a['mc'])),.04)
            self.assertTrue(np.allclose(a['control_gain'],0))


if __name__=='__main__': unittest.main()
