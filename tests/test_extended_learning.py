"""Regression and pairing checks for the extended owner-learning controls."""
import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'simulation'/'multi-generator'))
from extended_learning import A, GRID, model, gain_table, update_risk, campaign_arm, arms, COLS, feedback_mask, expected_positive, uniform_audit
from fleet import gain

class ExtendedLearningTests(unittest.TestCase):
    def test_risk_estimators(self):
        for method,expected in [('known',.1),('ema',.28),('empirical',1.),('beta',2/11),('pooled',2/11)]:
            p=np.full((1,1,len(A)),.1); c=np.zeros_like(p); h=np.zeros_like(p)
            update_risk(method,p,c,h,(np.array([[0]]),np.array([[0]]),np.array([[7]])),np.array([[True]]),.1)
            self.assertAlmostEqual(p[0,0,7],expected)
            self.assertAlmostEqual(p[0,0,0],expected if method=='pooled' else .1)
            self.assertEqual(c.sum(),1)

    def test_clearing_feedback_and_likelihood(self):
        report=np.array([20.,20.,0.]); schedule=np.array([125*20/150,20.,0.])
        mask,exact=feedback_mask(report,schedule,125)
        np.testing.assert_array_equal(exact,[True,False,False])
        np.testing.assert_array_equal(GRID[mask[0]],[130])
        np.testing.assert_array_equal(GRID[mask[1]],GRID[GRID<=105])
        self.assertTrue(mask[2].all())
        for i in range(10):
            for high in (0,1):
                x=model(i,high)
                self.assertTrue(np.all(x>=-1e-14))
                np.testing.assert_allclose(x.sum(axis=-1),1)
                np.testing.assert_allclose(x@mask[0],x[:,26])
                np.testing.assert_allclose(x@mask[1],x.cumsum(axis=-1)[:,21])
                np.testing.assert_allclose(x@mask[2],1)
            self.assertTrue(np.all(model(i,1)@GRID >= model(i,0)@GRID-1e-10))

    def test_gain_table_and_positive_part(self):
        table=gain_table(125)
        for t,m in enumerate((50,-15)):
            for a,d in enumerate(A):
                self.assertAlmostEqual(table[t,2,a,27],gain(20,d[t],135,125,m))
        q=np.array([[[20,20]]]); b=np.zeros((1,1,2,len(GRID)))
        b[0,0,0,[17,27]]=[.4,.6]; b[0,0,1,[20,32]]=[.3,.7]
        gs=table[np.arange(2)[None,None,:],(q-10)//5]
        eg=np.einsum('ritas,rits->ria',gs,b)
        pos=expected_positive(table,q,b,eg)
        for a in range(len(A)):
            brute=sum(b[0,0,0,s]*b[0,0,1,t]*max(0,table[0,2,a,s]+table[1,2,a,t]) for s in range(len(GRID)) for t in range(len(GRID)))
            self.assertAlmostEqual(pos[0,0,a],brute)
            self.assertGreaterEqual(pos[0,0,a]+1e-10,max(0,eg[0,0,a]))

    def test_pairing_and_uniform_quotas(self):
        for p in (0.,.05,.1,.2):
            selected=uniform_audit(np.random.default_rng(123),50000,p)
            self.assertTrue(np.all(abs(selected.mean(axis=0)-p)<.005))
            self.assertTrue(np.all(selected.sum(axis=1)<=np.ceil(10*p)))
            if (10*p).is_integer(): self.assertTrue(np.all(selected.sum(axis=1)==10*p))
        a,_=campaign_arm(3,123,10,125,'track','known',.1,.08,False,True)
        b,_=campaign_arm(3,123,10,125,'bayes','known',.1,.08,False,True)
        for col in ('violation','raw','unrecovered','settlement','exact','audits'):
            np.testing.assert_allclose(a[:,:,COLS.index(col)],b[:,:,COLS.index(col)])
        c,_=campaign_arm(3,123,10,125,'track','known',.2,0.,False,False)
        self.assertTrue(np.all(c[:,:,COLS.index('audits')]==2))
        self.assertTrue(np.all(c[:,:,COLS.index('violation')]==0))

    def test_oracle_and_repeatability(self):
        for corrected in (False,True):
            x,d=campaign_arm(3,123,10,125,'bayes','known',.1,.08,corrected)
            y,e=campaign_arm(3,123,10,125,'bayes','known',.1,.08,corrected)
            np.testing.assert_array_equal(x,y)
            self.assertEqual(d,e)
            self.assertTrue(np.all(x[:,:,COLS.index('regret')]>=-1e-9))
            self.assertTrue(np.all(np.isfinite(x)))
            self.assertTrue(np.all(x[:,:,COLS.index('unrecovered')]<=x[:,:,COLS.index('raw')]+1e-9))

    def test_campaign_contract(self):
        self.assertEqual([len(arms(n)) for n in (90,91,92)],[32,21,32])

if __name__=='__main__':
    unittest.main()
