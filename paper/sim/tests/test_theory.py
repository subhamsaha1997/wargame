"""Checks on the information available to each agent and the finite-grid claims."""
import importlib.util
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core import identification as info
from core.frontier import frontier, worst_gains
from core.fleet import gain, A


def experiment(n):
    spec = importlib.util.spec_from_file_location(f'exp{n}', next((ROOT/'experiments').glob(f'{n}-*.py')))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TheoryTests(unittest.TestCase):
    def test_physical_reconstruction(self):
        for k in (50, 125, 175, 200, 300):
            for q in (10, 15, 20, 25):
                s = np.arange(0, 271, 5)
                rivals = np.stack([s, s[::-1]], 1)
                own = np.full_like(rivals, q)
                signals = info.awards(own, rivals, k)
                inferred = info.from_truth(own, signals, k)
                direct = [[gain(q, u, r, k, 50) + gain(q, v, t, k, -15)
                           for u, v in A] for r, t in rivals]
                np.testing.assert_allclose(inferred, direct, atol=1e-10)

    def test_ambiguity(self):
        model = experiment(99)
        for rule, k, q, _, ambiguous, diameter, radius in model.rows():
            if rule != 'two-lines':
                self.assertEqual((ambiguous, diameter, radius), (0, 0, 0))
            self.assertEqual(diameter, 2*radius)
        def schedule(r, y, z):
            return model.award('two-lines', r, y, z, 30)
        self.assertEqual(schedule(20, 20, 0), schedule(20, 10, 30))
        self.assertNotEqual(schedule(25, 20, 0), schedule(25, 10, 30))

    def test_budget(self):
        self.assertIsNone(frontier(125, 1)['optimal_margin'])
        f = frontier(125, 2)
        self.assertEqual(f['quota'], 2)
        self.assertAlmostEqual(f['required'], 1.6931960148)
        self.assertAlmostEqual(f['uniform_margin'], 42.06896552)
        g = worst_gains(125)
        p = (g + f['optimal_margin'])/(1200+g)
        self.assertAlmostEqual(p.sum(), 2)
        self.assertTrue((p <= 1).all() and (p >= 0).all())
        self.assertGreaterEqual(f['optimal_margin'], f['uniform_margin'])
        np.testing.assert_allclose(worst_gains(300), 75)

    def test_probe_budget(self):
        learner = experiment(101)
        metrics, paths = learner.episode_batch(5, 9, 50, 2)
        np.testing.assert_allclose(paths.mean(1), metrics['violation'])
        gap = frontier(125, 2)['uniform_margin']
        self.assertTrue(np.all(metrics['truth_gap_usd'] >= gap*metrics['violation']-1e-9))

    def test_replay_quota_and_contrasts(self):
        for name, values, _, _ in experiment(103).simulate(3, 77, 12):
            np.testing.assert_array_equal(values['audits'], int(name.split('-')[0]))
        path = ROOT/'results/paper/103-adaptive-budget.npz'
        with np.load(path) as data:
            for b in [60, 90, 120, 180, 240]:
                for rule in ['random', 'norm', 'equal', 'adaptive']:
                    np.testing.assert_array_equal(data[f'{b}-{rule}__audits'], b)

    def test_exact_archives(self):
        for num in (99, 100):
            table = list(experiment(num).rows())
            saved = next((ROOT/'results/paper').glob(f'{num}-*.dat')).read_text().splitlines()[3:]
            expected = [' '.join('NA' if x is None else str(x) for x in r) for r in table]
            self.assertEqual(saved, expected)
