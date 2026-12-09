import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'simulation' / 'core'))
from manuscript import collect, save, week, weights, export, ALPHA, M, K, T
from scipy.optimize import brentq
from scipy.stats import chi2, ncx2
from economics import utility


class ManuscriptTests(unittest.TestCase):
    def test_directional_slopes(self):
        _,q,_,s,m=week(42)
        cp,cm=weights(q,s,m)
        step=1e-5
        base=export(q,q,s)
        np.testing.assert_allclose(cp,np.maximum(0,m*(export(q+step,q,s)-base)/step),rtol=1e-4,atol=1e-6)
        np.testing.assert_allclose(cm,np.maximum(0,m*(export(q-step,q,s)-base)/step),rtol=1e-4,atol=1e-6)

    def test_independent_experiments(self):
        def read(number, name):
            cols, rows = collect(number, 42, 4000)[name]
            return np.rec.fromarrays(rows.T, names=cols)
        a=read(49,'02-frontier'); good=a['ray_feasible']==1
        np.testing.assert_allclose(a['analytic_aligned'][good],a['bounded_aligned'][good],atol=1e-7)
        a=read(49,'02-power')
        for name in ('aligned','omnibus'):
            self.assertLess(np.max(abs(a[name]-a[name+'_mc'])),.04)
        a=read(50,'03-witnesses'); valid=np.isfinite(a['envelope_bound'])
        self.assertTrue(np.all(a['ratio'][valid]<=a['envelope_bound'][valid]+1e-7))
        self.assertTrue(np.all(a['power']<=.8+1e-8))
        a=read(51,'04-fine'); self.assertLess(np.max(a['max_residual']),1e-6)
        a=read(52,'05-storage'); self.assertTrue(np.allclose(a['g_claim']+a['b_claim'],a['aggregate']))
        self.assertTrue(np.all((a['b_claim']>=0)&(a['b_claim']<=5)))
        self.assertTrue(np.all((a['g_claim']>=0)&(a['g_claim']<=10)))
        np.testing.assert_allclose(a['soc_claim'],22-np.cumsum(a['b_claim'])/.9)
        self.assertAlmostEqual(a['soc_claim'][-1],a['soc_nom'][-1]); self.assertGreater(a['gain'].sum(),0)
        a=read(52,'05-power'); null=a['model']<=1
        np.testing.assert_allclose(a['power'][null],ALPHA,atol=1e-12)
        self.assertLess(np.max(abs(a['power']-a['mc'])),.04)
        self.assertTrue(np.allclose(a['control_gain'],0))
        a=read(53,'appendix-tolerance'); np.testing.assert_allclose(a['lp'],a['formula'])
        a=read(54,'appendix-mixed'); self.assertTrue(np.all(a['power']<=.8+1e-8))
        self.assertLess(np.max(abs(a['power']-a['mc'])),.04)

    def test_boundary_and_invalid_arguments(self):
        q=np.array([20.,20.,20.]); s=np.array([20.,20.,20.]); m=np.array([10.,-10.,0.])
        cp,cm=weights(q,s,m)
        np.testing.assert_array_equal(cp,[0.,0.,0.]); np.testing.assert_array_equal(cm,[0.,10.,0.])
        self.assertEqual(float(export(0.,0.,0.)),0.)
        for args in [(47,42,100),(49,-1,100),(49,42,99)]:
            with self.assertRaises(ValueError): collect(*args)

    def test_bounded_frontier_witnesses(self):
        # Independent diagonal ellipsoid support via KKT clipping and scalar root.
        c=np.array([1.,.7,.4,.2]); base=np.array([1.,1.2,.8,.5])
        radius2=brentq(lambda lam:ncx2.sf(chi2.isf(ALPHA,T),T,lam)-.8,0,100)
        for row in collect(49,42,100)['02-frontier'][1]:
            scale,cap,analytic,aligned,omnibus,feasible=row[:6]
            x,y=row[6:10],row[10:14]; v=scale**2*base
            self.assertTrue(np.all((x>=-1e-7)&(x<=cap+1e-7)))
            self.assertTrue(np.all((y>=-1e-7)&(y<=cap+1e-7)))
            self.assertLessEqual(c@x,analytic+1e-7)
            self.assertLessEqual(np.sum(y*y/v),radius2+1e-6)
            if np.sum(cap**2/v)<=radius2:
                reference=np.full(T,cap)
            else:
                def support(k): return np.minimum(cap,k*v*c)
                k=brentq(lambda k:np.sum(support(k)**2/v)-radius2,0,1e6)
                reference=support(k)
            self.assertAlmostEqual(float(c@reference),omnibus,places=6)

    def test_enforcement_dense_check(self):
        mu=np.linspace(.05,6,20001)
        for p,sigma,fine,critical,residual in collect(51,42,100)['04-fine'][1]:
            self.assertLessEqual(np.max(utility(mu,sigma,fine,p)),1e-6)
        for p,fine,best,val,unrestricted,*_ in collect(51,42,100)['04-response'][1]:
            self.assertGreaterEqual(val+1e-6,np.max(utility(mu,2.,fine,p)))
            self.assertAlmostEqual(unrestricted,best if val>0 else 0.)

    def test_block_output_and_reproducibility(self):
        expected = [2,3,2,3,2,1,1]
        with tempfile.TemporaryDirectory() as tmp:
            for number, count in zip(range(48,55),expected):
                path=Path(tmp)/f'{number}.dat'
                save(number,42,100,path)
                data=path.read_text()
                self.assertEqual(data.count('# block '),count)
                self.assertEqual(len(data.split('\n\n\n')),count)
                save(number,42,100,path)
                self.assertEqual(data,path.read_text())
                for block in data.split('\n\n\n'):
                    n=sum(line.startswith('# column ') for line in block.splitlines())
                    rows=[line.split() for line in block.splitlines() if line and not line.startswith('#')]
                    self.assertTrue(rows)
                    self.assertTrue(all(len(row)==n for row in rows))


if __name__=='__main__': unittest.main()
