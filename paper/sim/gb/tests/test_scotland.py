import unittest
import numpy as np
import runpy
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core.data import rates,ROOT,read
from core.learning import play
from core.observations import fleet,requirements,ambiguity
from core.settlement import settle
from fractions import Fraction as Q


class Checks(unittest.TestCase):
    def test_prices(self):
        for y,n in [(2024,2392),(2025,2421)]:
            x=rates(y)
            self.assertEqual(x.shape,(n,2))
            self.assertTrue((x>0).all() and np.isfinite(x).all())
        d=read(ROOT/'results/113-payments.dat')
        self.assertEqual(d[d.group=='matched'].rows.sum(),436157)
        np.testing.assert_allclose(d.gbp/d.mwh,d.gbp_mwh)

    def test_threshold(self):
        c=1200*.05/.95*7/25/.5
        for s in (0,5,10):
            cash=settle(20,25,s,30,50,c)[3]-1000
            self.assertAlmostEqual(.95*.5*cash-60,0 if s==10 else -60)

    def test_learning(self):
        z=np.zeros((60,2))
        a,t=play(4,47,z,'reported',1)
        b,u=play(4,47,z,'energy',1)
        np.testing.assert_array_equal(t,u)
        np.testing.assert_array_equal(a['exposure_gbp'],b['exposure_gbp'])
        c,_=play(4,47,rates(2025)[:60],'reported',10,True)
        np.testing.assert_array_equal(c['audits'],600)
        np.testing.assert_array_equal(c['exposure_gbp'],0)

    def test_paired(self):
        for y in (2024,2025):
            for number in ('116-learning','117-robustness'):
                prefix=ROOT/f'results/{number}-{y}'
                d=read(prefix.with_suffix('.dat'))
                with np.load(prefix.with_suffix('.npz')) as samples:
                    for r in d.itertuples():
                        key=r.slots if number.startswith('116') else r.scenario
                        v=samples[f'{key}_{r.arm}_{r.metric}']
                        if r.reference!='-':
                            v=v-samples[f'{key}_{r.reference}_{r.metric}']
                        self.assertAlmostEqual(v.mean(),r.mean,delta=max(1e-9,abs(r.mean)*1e-10))
                        self.assertAlmostEqual(1.96*v.std(ddof=1)/np.sqrt(len(v)),
                                               r.high-r.mean,delta=1e-4)

    def test_catalog(self):
        evaluate=runpy.run_path(str(ROOT/'experiments/119-varying-rates.py'))['evaluate']
        for k,price in [(125,4785),(175,3728),(200,10000)]:
            for b,groups in zip((10,15,20),fleet(k,Q(price,100),'reported')):
                m=evaluate(np.array([[price/100]*2]),k,b)[0]
                stats=ambiguity(groups)
                np.testing.assert_allclose(m,[stats[3],stats[2],*map(float,requirements(groups)[1:])],atol=1e-9)

    def test_quota_order(self):
        d=read(ROOT/'results/119-varying-rates.dat')
        self.assertTrue((d.b_safe<=d.b_deter).all())
        self.assertTrue((d.ambiguous<=d.uncertain_best).all())
