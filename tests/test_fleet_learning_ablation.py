"""Regression and pairing checks for the controlled learning experiments."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'simulation'/'multi-generator'))
from fleet import episode as baseline
from learning_ablation import episode, campaign

class LearningAblationTests(unittest.TestCase):
    def test_all_on_matches_existing_fleet(self):
        for rep in range(3):
            metrics, trace = baseline(('belief','D2','stationary',20,20,1200),rep,20261210)
            path = episode(1,1,0,20,20261210,rep)
            for old,new in zip(trace,path):
                self.assertAlmostEqual(old[0],new[2])
                self.assertAlmostEqual(old[1]/10,new[0])
                self.assertAlmostEqual(old[5]/10,new[5])
            self.assertAlmostEqual(metrics[0],sum(x[1] for x in path))
            self.assertAlmostEqual(metrics[2],sum(x[3] for x in path))

    def test_switch_has_identical_preperiod(self):
        for r in (0,1):
            for e in (0,1):
                frozen=episode(r,e,None,20,20261210,0)
                switched=episode(r,e,10,20,20261210,0)
                self.assertEqual(frozen[:10],switched[:10])
                self.assertEqual(frozen[10],switched[10])
                self.assertTrue(all(x[-1]==1 for x in switched))

    def test_factorial_contract(self):
        result=campaign(88,2,20261210,20)
        self.assertEqual(len(result['arms']),8)
        self.assertEqual(len(result['contrasts']),12)
        self.assertEqual(set(result['main_effects']),{'rival','enforcement','monitor'})

if __name__ == '__main__':
    unittest.main()
