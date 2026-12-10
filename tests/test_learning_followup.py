"""Verify information controls and audit-counterfactual calculations."""
import sys
from pathlib import Path
import unittest
import numpy as np
from scipy.stats import ncx2
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'simulation'/'multi-generator'))
from fleet import audit_selection
from learning_followup import (A, N, METHODS, COLS, Predictor, models, audit, risk_score,
    counterfactual_probability, payoff_regret, campaign, configurations, covariance_control)

class FollowupTests(unittest.TestCase):
    def test_models(self):
        private,unconditional,public=models()
        for x in (private,unconditional,public):
            np.testing.assert_allclose(x.sum(-1),1)
        np.testing.assert_allclose(unconditional,private.mean(1))
        np.testing.assert_allclose(public[:,1,...,1:],public[:,0,...,:-1])
    def test_frozen_and_censored(self):
        p=Predictor('prior',2); high=np.zeros((2,N,2),int)
        old=p.predict(high).copy(); mask=np.ones_like(old,bool); mask[...,30:]=False
        p.update(mask); np.testing.assert_array_equal(p.predict(high),old)
        p=Predictor('bayes',2); old=p.predict(high).copy(); p.update(mask)
        self.assertTrue(np.any(old!=p.predict(high)))
    def test_audit_matches_original(self):
        rng=np.random.default_rng(42); r=20
        chosen=rng.integers(len(A),size=(r,N)); noise=rng.normal(size=(r,N,2))
        w=rng.uniform(.15,.85,size=(r,N)); order=rng.random((r,N)); tie=rng.random((r,N)); mix=rng.random(r)
        for p in ('uniform','D0','D2'):
            a,pr=audit(p,chosen,noise,w,order,tie,mix)
            from learning_followup import ACTIONS
            scores=risk_score(ACTIONS[chosen],noise,w,p)
            for j in range(r):
                selected,prop,expected=audit_selection(N,scores[j],order[j],tie[j],1 if p=='uniform' else .1,1,0,1,mix[j],False)
                self.assertEqual(set(np.flatnonzero(a[j])),selected)
                np.testing.assert_allclose(pr[j],prop)
    def test_counterfactual_probabilities(self):
        rng=np.random.default_rng(13); chosen=rng.integers(len(A),size=(5,N)); w=rng.uniform(.15,.85,size=(5,N))
        for policy in ('uniform','D0','D2'):
            p=counterfactual_probability(policy,chosen,w)
            self.assertTrue(np.all((p>=.01-1e-10)&(p<=.91+1e-10)))
            np.testing.assert_allclose(np.take_along_axis(p,chosen[...,None],axis=-1)[...,0].sum(1),1,atol=2e-3)
        p=counterfactual_probability('D2',chosen,w); fine=counterfactual_probability('D2',chosen,w,.01,.005)
        self.assertLess(np.max(abs(p-fine)),.001)
        # Independent brute-force Gaussian and tie-break sampling, fixed rivals.
        r=100000; focus=0; candidate=7
        z=np.broadcast_to(chosen[0],(r,N)).copy(); z[:,focus]=candidate
        for policy in ('D0','D2'):
            pred=counterfactual_probability(policy,chosen[:1],w[:1])[0,focus,candidate]
            a,_=audit(policy,z,rng.normal(size=(r,N,2)),np.broadcast_to(w[0],(r,N)),rng.random((r,N)),rng.random((r,N)),rng.random(r))
            self.assertLess(abs(a[:,focus].mean()-pred),.005)
    def test_regret(self):
        g=np.zeros((1,N,len(A))); g[...,7]=200
        a,b=payoff_regret(g,np.zeros((1,N),int),np.full((1,N),7),np.full_like(g,.1))
        np.testing.assert_allclose(a,60); np.testing.assert_allclose(b,0)
    def test_pairing(self):
        a,h,_=campaign(3,4,10,125,'track','uniform',risk='known',fixed=True)
        for m in METHODS[1:]:
            b,j,_=campaign(3,4,10,125,m,'uniform',risk='known',fixed=True)
            np.testing.assert_array_equal(a[:,:,[7,*range(9,20)]],b[:,:,[7,*range(9,20)]]); np.testing.assert_allclose(j.sum(1),1)
        for p in ('D0','D2'):
            b,j,d=campaign(3,4,10,125,'bayes',p,oracle=True)
            self.assertTrue(np.all(b[:,:,COLS.index('audits')]==1)); self.assertEqual(d['windows'],1)
    def test_covariance_control(self):
        x=covariance_control(2,17,20)
        self.assertEqual(len(x["results"]),32)
        for a in x["results"]:
            s=a["summary"]
            self.assertAlmostEqual(s["jensen"][0]+s["covariance"][0],s["plugin_error"][0])

    def test_configurations(self):
        self.assertEqual([len(configurations(n)) for n in (93,94,95,96)],[30,24,24,38])

if __name__=='__main__': unittest.main()
