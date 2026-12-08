import sys
import tempfile
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from manuscript import collect, save, week, weights, export, ALPHA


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
