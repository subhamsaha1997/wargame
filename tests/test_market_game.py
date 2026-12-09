"""Check report payoffs, Gaussian screens and budget-aware best responses."""
import importlib.util
import sys
from pathlib import Path
import unittest
import numpy as np
from scipy.stats import norm

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'simulation'/'historical'))
from market_game import slopes, exact_gain, candidates, aligned_power, chi_power, best_response, cone_direction
from sequential_game import solve


def window():
    return dict(q=np.array([100.,100.,100.,100.]),other=np.array([100.,100.,100.,100.]),
                margin=np.array([30.,30.,-10.,0.]),proxy=np.array([100.,100.,100.,100.]))


class MarketGameTest(unittest.TestCase):
    def test_evasion_witness_reports_maximizer_and_empty_case(self):
        p=ROOT/'simulation/experiments/38-historical-screen-comparison.py'
        spec=importlib.util.spec_from_file_location('screen_comparison',p)
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        actions=np.array([[0.,0.],[1.,0.],[0.,2.],[2.,2.]])
        gain=np.array([0.,2.,5.,8.]);power=np.array([.05,.1,.7,.9])
        witness=mod.blind_witness(gain,power,actions,.8)
        np.testing.assert_allclose(witness,[5.,.7,0.,2.])
        empty=mod.blind_witness(gain,power,actions,.05)
        self.assertEqual(empty[0],0.)
        self.assertTrue(np.isnan(empty[1:]).all())
        no_gain=mod.blind_witness(-gain,power,actions,.8)
        self.assertEqual(no_gain[0],0.)
        self.assertTrue(np.isnan(no_gain[1:]).all())

    def test_slope_and_exact_nonlinear_payoff(self):
        w=window();plus,minus=slopes(w['q'],w['other'],w['margin'])
        d=np.array([1e-4,0,0,0]);self.assertAlmostEqual(exact_gain(w,d)/d[0],plus[0],places=4)
        d=np.array([0,0,-1e-4,0]);self.assertAlmostEqual(exact_gain(w,d)/(-d[2]),minus[2],places=4)
        # Overstating in a negative-margin interval is a loss, not truncated profit.
        self.assertLess(exact_gain(w,np.array([0,0,5,0.])),0)
        self.assertLess(exact_gain(w,np.array([20,0,0,0.])),20*plus[0])

    def test_null_sizes_and_power(self):
        actions=np.array([[0.,0.,0.,0.],[3.,0.,0.,0.]])
        w=np.array([1.,0.,0.,0.])
        p=aligned_power(actions,w,1.,.05)
        self.assertAlmostEqual(p[0],.05);self.assertGreater(p[1],p[0])
        p=chi_power(actions,1.,.05);self.assertAlmostEqual(p[0],.05)
        np.testing.assert_array_equal(aligned_power(actions,w*0,1.,.05),[0,0])

    def test_committed_response_and_budget_bound(self):
        w=window(); actions=candidates(w['q']);gain=exact_gain(w,actions)
        proxy,_=slopes(w['proxy'],w['other'],w['margin'])
        power=aligned_power(actions,proxy,1.,.05)
        i,utility,_=best_response(gain,power,actions,0.,100.)
        self.assertAlmostEqual(utility,float(gain.max()))
        zero,_=solve([w,w],0,1.,100.,1.,.05,1.)
        self.assertAlmostEqual(zero[0],2*gain.max())
        self.assertEqual(zero[2],0)
        one,_=solve([w,w],1,1.,100.,1.,.05,1.)
        self.assertLessEqual(one[2],1.+1e-12)
        self.assertLessEqual(one[3],one[2]+1e-12)
        self.assertLessEqual(one[0],zero[0]+1e-8)

    def test_cone_direction_matches_boundary_search(self):
        cov=np.array([[1.,-.8],[-.8,1.]])
        inv=np.linalg.inv(cov)
        angle=np.linspace(0,np.pi/2,20001)
        rays=np.stack([np.cos(angle),np.sin(angle)],axis=1)
        rays /= np.sqrt(np.einsum('ni,ij,nj->n',rays,inv,rays))[:,None]
        for c in (np.array([1.,.1]),np.array([1.,1.]),np.array([0.,3.])):
            _,d=cone_direction(c,cov)
            self.assertGreaterEqual(d.min(),0)
            self.assertAlmostEqual(d@inv@d,1.)
            self.assertAlmostEqual(c@d,np.max(rays@c),places=5)

    def test_joint_tail_null_controls_false_alarms(self):
        p=ROOT/'simulation/experiments/40-historical-mixed-masking.py'
        spec=importlib.util.spec_from_file_location('mixed_game',p)
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        noise=np.random.default_rng(12).normal(0,1,(100000,4))
        prob=mod.joint_power(np.zeros((1,4)),np.array([1.,1.,0.,0.]),
                             np.array([0.,1.,1.,0.]),noise,1.,.05)[0]
        self.assertLess(prob,.053)


if __name__=='__main__':unittest.main()
