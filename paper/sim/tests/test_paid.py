"""Check incentives, ambiguity, information bounds and episode archives."""
import unittest
from fractions import Fraction as Q
import numpy as np
from test_theory import experiment, ROOT
from core.observations import ambiguity, fleet, requirements, threshold
from core.paid_learning import play
from core.settlement import settle, expected


class SettlementTests(unittest.TestCase):
    def test_limits(self):
        self.assertEqual(settle(0,0,0,30,50,30), (0,0,0,0))
        for rule in ['verified','energy']:
            for q in (0,20):
                for r in (15,20,25,40):
                    cash = [settle(q,r,s,30,50,30,rule)[3] for s in range(31-q)]
                    self.assertEqual(min(cash),max(cash))
        self.assertEqual(settle(Q(20),40,10,30,50,30), (24,20,16,1480))
        self.assertEqual(settle(Q(20),25,10,30,50,30)[3]-1000, Q(750,7))

    def test_band_and_boundary(self):
        table = list(experiment(106).rows())
        self.assertEqual([r[0] for r in table if r[1]==.05 and r[-1]],list(range(28,42)))
        for r in table:
            self.assertEqual(r[4],r[5])
            self.assertAlmostEqual(r[6],(r[4]-r[3])/2)
        g = [(Q(0),Q(100),[(Q(0),.5),(Q(100),.5)])]
        self.assertEqual(ambiguity(g,0)[3],1)
        self.assertEqual(ambiguity(g,Q(1,13))[3],0)
        self.assertEqual(expected(Q(100),threshold(Q(100))),0)
        self.assertEqual(requirements(g),(Q(1,13),)*3)

    def test_fixed_marginals(self):
        for group in fleet(125,60,'reported'):
            self.assertTrue(min(l for l,h,_ in group)>40)
            first,last,deter = requirements(group)
            self.assertEqual(first,0)
            self.assertTrue(.1<last<.2<deter)
        for group in fleet(200,100,'verified'):
            self.assertTrue(all(lo==hi for lo,hi,_ in group))

    def test_audits(self):
        for adaptive in (False,True):
            stats,path = play(5,99,23,100,'reported',3,adaptive=adaptive)
            np.testing.assert_array_equal(stats['audits'],69)
            np.testing.assert_allclose(stats['late'],path[:,-2:].mean(1))
            self.assertTrue(np.all(stats['gain_usd']>=stats['exposure_usd']))
        stats,_ = play(5,99,23,100,'reported',10,adaptive=True)
        np.testing.assert_array_equal(stats['exposure_usd'],0)

    def test_exact_tables(self):
        for n in (104,105,106,108,109):
            saved = next((ROOT/'results/paper').glob(f'{n}-*.dat')).read_text().splitlines()[3:]
            self.assertEqual(saved,[' '.join(map(str,r)) for r in experiment(n).rows()])

    def test_independent_estimates(self):
        with np.load(ROOT/'results/paper/112-validation.npz') as data:
            for r in experiment(109).rows():
                rule,k,c = r[:3]
                if rule=='reported':
                    for key,exact in [('ambiguous',r[6]),('ambiguous_positive',r[8])]:
                        x = data[f'K{k}-c{c}__{key}']
                        self.assertLess(abs(x.mean()-exact),5*x.std()/np.sqrt(len(x))+2e-5)
