import unittest
import sys
from pathlib import Path
import pandas as pd
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core.data import read,ROOT
from core.dispatch import allocate
from core.cases import history,blocks
from prepare_market import schedule


class MarketTests(unittest.TestCase):
    def test_notification(self):
        a=pd.Timestamp('2024-01-01')
        b=a+pd.Timedelta(minutes=15)
        c=a+pd.Timedelta(minutes=30)
        d=pd.DataFrame([['A',a,1,a,b,900,0,40],['A',a,1,b,c,900,40,40]],
                       columns='unit date sp start end sec levelFrom levelTo'.split())
        self.assertEqual(schedule(d).pn.item(),15.)
        self.assertTrue(schedule(d.iloc[:1]).empty)
        d.loc[1,'start']=a
        self.assertTrue(schedule(d).empty)

    def test_embargo(self):
        d=pd.DataFrame({'date':pd.date_range('2024-01-01',periods=60)})
        x=history(d,d.date.iloc[-1],28)
        self.assertEqual(len(x),28)
        self.assertEqual((d.date.max()-x.date.max()).days,8)
        w=blocks(d.date,50)
        np.testing.assert_array_equal(w[:,0],w[:,6])

    def test_rules(self):
        q=np.array([10.,15.,5.])
        prices=np.array([60.,40.,55.])
        z=np.array([1,0,1])
        np.testing.assert_allclose(allocate('merit',q,prices,z,12),[0,12,0])
        np.testing.assert_allclose(allocate('local',q,prices,z,12,7),[2,5,5])
        np.testing.assert_allclose(allocate('proportional',q,prices,z,12),[4,6,2])

    def test_totals(self):
        x=read(ROOT/'results/125-dispatch.dat')
        a=x.query("period=='test' and mode=='known'")
        np.testing.assert_allclose(a.predicted,a.actual)
        self.assertEqual(len(a),3)
        self.assertTrue((a.slots==235).all())
        for (mode,rule),g in x.groupby(['mode','rule']):
            v=g[g.period.str.startswith('2025')]
            self.assertEqual(len(v),5)
            self.assertAlmostEqual(v.abs_mwh.sum(),g.loc[g.period=='test','abs_mwh'].item(),places=4)

    def test_review(self):
        d=read(ROOT/'results/124-review.dat')
        for k,g in d.groupby('budget'):
            p=g.set_index('policy')
            self.assertAlmostEqual(p.loc['uniform','weighted_share'],k/p.units.iloc[0])
            self.assertAlmostEqual(p.loc['oracle','weighted_share'],p.weighted_share.max())

    def test_identification(self):
        d=read(ROOT/'results/126-signals.dat')
        for _,g in d.groupby(['rule','basis','shortfall','owner']):
            self.assertEqual(g.states.sum(),27)
        self.assertTrue((d.left<=d.right).all())
        a=d.query("rule=='proportional' and basis=='verified' and shortfall==0")
        self.assertLess(a.gain_width.max(),1e-8)

    def test_forecasts(self):
        d=read(ROOT/'results/120-rates.dat')
        self.assertEqual(d.iloc[-1].rows,257956)
        for name in ['rolling_unit','rolling_pool','frozen_unit','expanding_unit']:
            self.assertAlmostEqual(np.average(d[name][:-1],weights=d.mwh[:-1]),d[name].iloc[-1],places=6)
        d=read(ROOT/'results/122-learning.dat')
        self.assertEqual(d.n.nunique(),1)
        self.assertTrue((d.query("model=='zero'").mse_reduction==0).all())
