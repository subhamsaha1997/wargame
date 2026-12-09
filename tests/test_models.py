"""Behavior checks for the synthetic claims and their assumptions."""
import sys
import unittest
from pathlib import Path
import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'simulation'/'core'))
from plant import Plant, optimize, shared_control
from policy import deterrence_policy, continuous_residual, sequential
from economics import capability, export


class ModelsTest(unittest.TestCase):
    def test_three_physical_limits(self):
        up,_=capability(10,35,pmax=20,energy=30,line=40,efficiency=.95,hours=.5)
        self.assertAlmostEqual(up,5)
        up,_=capability(2,35,pmax=20,energy=30,line=40,efficiency=.95,hours=.5)
        self.assertAlmostEqual(up,3.8)

    def test_scarcity_and_uncongested_limit(self):
        tight=Plant(line=10.)
        free=Plant(line=15.)
        for p in [tight, free]:
            legal=optimize(p,3.,2.,fixed_award=4.,require_compliance=True)
            relaxed=optimize(p,3.,2.,fixed_award=4.)
            self.assertGreaterEqual(relaxed['profit']+1e-9,legal['profit'])
            self.assertLessEqual(relaxed['generation'],p.line)
            self.assertLessEqual(relaxed['capacity']+relaxed['generation'],p.line+1e-9)
        self.assertGreater(optimize(tight,3.,2.,fixed_award=4.)['shortage'],0)
        self.assertAlmostEqual(optimize(free,3.,2.,fixed_award=4.)['profit'],
                               optimize(free,3.,2.,fixed_award=4.,require_compliance=True)['profit'])

    def test_payment_charge_with_free_offer(self):
        for fee in [2.,3.,6.]:
            self.assertAlmostEqual(optimize(Plant(),3.,2.,charge=fee)['shortage'],0.)
        self.assertGreater(optimize(Plant(),3.,2.,charge=2.,fixed_award=4.)['shortage'],0.)

    def test_tie_honors_and_shortage_is_nonnegative(self):
        _, shortage, _, honor, _=shared_control(2,5,3,2,0,0,3)
        self.assertEqual(honor,1)
        self.assertEqual(shortage,0)

    def test_proportional_export_example(self):
        self.assertAlmostEqual(export(15,10,10,15)-export(10,10,10,15),1.5)

    def test_policy_lp_numerical_residual(self):
        for fine in [4.,7.,10.,20.]:
            (pa,pn),cost=deterrence_policy(fine)
            self.assertGreaterEqual(pa,pn)
            self.assertLessEqual(continuous_residual(pa,pn,fine),1e-4)
            self.assertAlmostEqual(cost,.05*pa+.95*pn)

    def test_sequential_hard_budget(self):
        v,act,audits=sequential(12,4,1.,.2)
        self.assertTrue(np.all(audits<=np.arange(5)[None,:]+1e-9))
        self.assertTrue(np.all(audits[:,0]==0))
        self.assertEqual(act[1,0],1)
        self.assertAlmostEqual(v[1,0],1)

    def test_aligned_power_null_and_target(self):
        z=norm.isf(.05); mu=z+norm.ppf(.8)
        self.assertAlmostEqual(norm.cdf(-z),.05)
        self.assertAlmostEqual(norm.cdf(mu-z),.8)


if __name__ == '__main__':
    unittest.main()
