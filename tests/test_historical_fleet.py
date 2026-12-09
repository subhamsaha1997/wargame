"""Regression checks for historical-input experiments 81--84."""
import sys
import unittest
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'simulation/historical'))
import historical_fleet as hf


class HistoricalFleetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.q, cls.p = hf.load()

    def test_complete_snapshot(self):
        self.assertEqual(self.q.shape, (240,5,2))
        stats, rows = hf.characterize(self.q,self.p)
        self.assertEqual(rows.shape, (480,13))
        self.assertEqual((stats['congested_hours'],stats['negative_hours']), (215,42))
        self.assertEqual((stats['positive_over_owner_hours'],stats['positive_under_owner_hours']), (895,203))

    def test_nash_and_lipschitz(self):
        rng = np.random.default_rng(11)
        q = rng.uniform(0,120,3000); s = rng.uniform(0,600,3000); p = rng.normal(10,50,3000)
        d = np.array([-5.,0.,5.])
        l = q[:,None]+d
        g = p[:,None]*(hf.export(q[:,None],l,s[:,None])-hf.export(q,q,s)[:,None])
        g[l<0]=-np.inf
        best = np.where(p>0,2,np.where(q>=5,0,1))
        np.testing.assert_allclose(g[np.arange(len(q)),best],g.max(axis=1),atol=1e-9)
        self.assertTrue(np.all(g.max(axis=1)<=5*abs(p)+1e-8))

    def test_pairing_and_truth(self):
        tape = hf.tape(3,20261210)
        truth,_ = hf.simulate(self.q,self.p,('truth','D0',120,1200),tape)
        np.testing.assert_allclose(truth[:,[0,1,2,6,7]],0,atol=1e-8)
        np.testing.assert_equal(truth[:,3],120)
        fixed0,_ = hf.simulate(self.q,self.p,('fixed','D0',0,1200),tape)
        fixed1,_ = hf.simulate(self.q,self.p,('fixed','D0',120,1200),tape)
        np.testing.assert_allclose(fixed0[:,0],fixed1[:,0])
        self.assertTrue(np.all(fixed1[:,1]<=fixed0[:,1]))

    def test_repeat_and_certificate(self):
        a=('belief','D3',240,2400)
        m,d=hf.simulate(self.q,self.p,a,hf.tape(2,20261210))
        n,e=hf.simulate(self.q,self.p,a,hf.tape(2,20261210))
        np.testing.assert_array_equal(m,n); np.testing.assert_array_equal(d,e)
        np.testing.assert_allclose(d.sum(axis=1),m)
        self.assertTrue(np.all((m[:,10]>0)&(m[:,10]<240)))


if __name__ == '__main__':
    unittest.main()
