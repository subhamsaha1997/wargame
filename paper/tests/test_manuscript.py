"""Cross-check frontier, sanctions and storage feasibility."""
import importlib.util
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'core'))
from shared import ALPHA, MU, interval, evasion


def module(prefix):
    path=next((ROOT/'experiments').glob(prefix+'-*.py'))
    spec=importlib.util.spec_from_file_location('experiment_'+prefix,path)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m


class ManuscriptTest(unittest.TestCase):
    def test_true_weight_bounded_frontier(self):
        c=np.array([1.,.6,.25,0.]);cov=np.eye(4);d,val=evasion(c,c,cov,10.)
        self.assertAlmostEqual(val,MU*np.linalg.norm(c),places=8)
        self.assertTrue(np.all(d>=0))

    def test_fast_optimizer_matches_lp_for_missed_coordinate(self):
        m=module('50');c=np.array([1.,.6,.25,0.]);w=np.array([1.,.2,0.,0.])
        for sigma in (.1,.5,2.):
            _,exact=evasion(c,w,np.eye(4)*sigma*sigma,10.)
            self.assertAlmostEqual(exact,m.fast_evasion(c,w,sigma,10.),places=8)
        self.assertGreaterEqual(exact,2.5)

    def test_cone_direction_and_negative_covariance(self):
        m=module('49');c=np.array([1.,.1]);cov=np.array([[1.,-.8],[-.8,1.]])
        self.assertLess((cov@c)[1],0.)
        d=m.max_ellipsoid(c,cov,1.)
        self.assertTrue(np.all(d>=0));self.assertAlmostEqual(d@np.linalg.inv(cov)@d,1.)
        self.assertLess(c@d,np.sqrt(c@cov@c))

    def test_fine_threshold_and_conditional_response(self):
        m=module('51');kap,_=m.maximize(lambda x:x*(1/m.beta(x)-1),1e-10,6.)
        grid=np.linspace(.0001,6,10000)
        self.assertLessEqual(np.max(m.utility(grid,2.,2*kap,1.)),1e-5)
        self.assertGreater(np.max(m.utility(grid,2.,1.99*kap,1.)),0.)

    def test_storage_path_and_terminal_control(self):
        m=module('52');c=np.array([1.,4.,2.,3.,1.,5.]);h,baseline,soc=m.optimize(c)
        self.assertAlmostEqual(sum(h),0.);self.assertGreater(c@h,0.)
        self.assertTrue(np.all((soc>=0)&(soc<=30)))
        self.assertTrue(np.all((3-h>=0)&(3-h<=6)))
        self.assertTrue(np.all((5+h>=0)&(5+h<=10)))
        self.assertAlmostEqual(soc[-1],baseline[-1])
        control,_,_=m.optimize(np.ones(6));self.assertAlmostEqual(sum(control),0.)

    def test_wilson_extreme_samples(self):
        for arr in (np.zeros(100),np.ones(100)):
            p,lo,hi=interval(arr);self.assertLessEqual(lo,p);self.assertLessEqual(p,hi)


if __name__=='__main__':unittest.main()
