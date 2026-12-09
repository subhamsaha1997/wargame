import sys
from pathlib import Path
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'simulation/historical'))
from window_scaling import TS,windows,exact_check,tape,simulate

class ScalingTests(unittest.TestCase):
    def test_input_regrouping(self):
        q0,p0=windows(2)
        for T in TS:
            q,p=windows(T)
            np.testing.assert_array_equal(q.transpose(0,2,1).reshape(480,5),q0.transpose(0,2,1).reshape(480,5))
            np.testing.assert_array_equal(p.ravel(),p0.ravel())
    def test_exact_optimizer(self):
        self.assertLess(max(r['max_gap'] for r in exact_check()),1e-9)
    def test_truth_and_budget(self):
        for T in TS:
            m,_=simulate(T,'truth','D3',.2,600*T,tape(2,42))
            np.testing.assert_array_equal(m[:,1],0)
            np.testing.assert_array_equal(m[:,3],0)
            np.testing.assert_array_equal(m[:,4]*T,480)
    def test_replay(self):
        m,d=simulate(24,'belief','D2',.1,1200,tape(2,42))
        m2,d2=simulate(24,'belief','D2',.1,1200,tape(2,42))
        np.testing.assert_array_equal(m,m2)
        np.testing.assert_array_equal(d,d2)
if __name__=='__main__': unittest.main()
