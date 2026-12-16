"""Regression checks for the standalone game and the numerical claims."""
import json
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from core import fleet, history, owners, runner
from core.factorial import episode
from core.prediction import forecast


class GameTests(unittest.TestCase):
    def test_award_information(self):
        reports = np.array([0., 20., 20.])
        mask, exact = owners.feedback_mask(reports, np.array([0., 20., 15.]), 30)
        self.assertEqual(exact.tolist(), [False, False, True])
        self.assertTrue(mask[0].all())
        self.assertEqual(owners.GRID[mask[1]].tolist(), [0, 5, 10])
        self.assertEqual(owners.GRID[mask[2]].tolist(), [20])

    def test_audit_persistence_and_gain_bound(self):
        risk = np.full(9, .1)
        visits, hits = np.zeros(9), np.zeros(9)
        for observed, lower in [(1, .28), (0, .224)]:
            owners.update_risk('ema', risk, visits, hits, 2, observed, .1)
            self.assertAlmostEqual(risk[2], lower)
            self.assertLess(325 - risk[2]*(1200+325), 0)
        self.assertTrue((risk[np.arange(9) != 2] == .1).all())
        self.assertLessEqual(owners.gain_table(125).max(axis=(1, 2, 3)).sum(), 325)

    def test_uniform_audit_and_feasible_allocations(self):
        selected = owners.uniform_audit(np.random.default_rng(0), 80, .1)
        np.testing.assert_array_equal(selected.sum(1), np.ones(80))
        for q in [10, 15, 20, 25]:
            for s in fleet.GRID:
                for d in (-5, 0, 5):
                    self.assertTrue(0 <= fleet.export(q, q+d, s, 125) <= q)
                self.assertEqual(fleet.gain(q, 0, s, 125, 50), 0)

    def test_same_exogenous_reports(self):
        a = forecast(3, 7, 12, 175, 'prior')
        b = forecast(3, 7, 12, 175, 'empirical')
        np.testing.assert_array_equal(a[:, :, 1], b[:, :, 1])

    def test_monitor_feedback_requires_owner_enforcement_update(self):
        x, y = [np.array(episode(1, 0, start, 20, 42, 0)) for start in (None, 0)]
        np.testing.assert_array_equal(x[:, :2], y[:, :2])
        self.assertEqual(x[:, -1].sum(), 20)

    def test_snapshot_and_budget(self):
        q, prices = history.load()
        self.assertEqual(q.shape, (240, 5, 2))
        self.assertEqual((prices < 0).sum(), 42)
        self.assertEqual((q.sum(axis=1) > history.K).sum(), 215)
        for design in ['D0', 'omnibus-risk', 'D1', 'D2', 'uniform']:
            m, _ = history.simulate(q[:16], prices[:16], ('belief', design, 8, 1200),
                                    history.tape(3, 2, 16))
            self.assertTrue((m[:, 3] == 8).all())
            self.assertTrue((m[:, 1] <= m[:, 0]).all())

    def test_long_profile_and_slurm(self):
        jobs = tomllib.loads((ROOT/'experiments.toml').read_text())['experiments']
        scripts = list((ROOT/'experiments').glob('*.py'))
        self.assertEqual(set(jobs), {f.stem for f in scripts})
        with tempfile.TemporaryDirectory() as out:
            for script in scripts:
                cmd = jobs[script.stem]['command']
                self.assertIn(f'experiments/{script.name} --profile long', cmd)
                self.assertIn('${SLURM_JOB_ID}', cmd)
                n = int(script.name.split('-')[0])
                if n in (99, 100, 104, 105, 106, 108, 109):
                    continue
                with patch.object(sys, 'argv', ['exp', '--profile', 'long', '--output-dir', out]):
                    args = runner.arguments(n, script.stem)
                self.assertEqual(args.runs, 500)
                self.assertEqual(args.horizon, {65: 10000, 83: 240, 101: 10000, 102: 10000, 103: 240, 110: 240, 111: 10000, 112: 10000}.get(n, 1000))

    def test_paper_summaries(self):
        for n, (seed, _, horizon) in runner.SETTINGS.items():
            name = next((ROOT/'experiments').glob(f'{n}-*.py')).stem
            path = ROOT/'results'/'paper'/name
            lines = path.with_suffix('.dat').read_text().splitlines()
            self.assertEqual(json.loads(lines[1][2:]),
                             dict(number=n, seed=seed, runs=100, horizon=horizon))
            with np.load(path.with_suffix('.npz')) as data:
                for line in lines[5:]:
                    arm, base, key, *interval = line.split()
                    x = data[f'{arm}__{key}']
                    self.assertEqual(len(x), 100)
                    if base != '-':
                        x = x - data[f'{base}__{key}']
                    np.testing.assert_allclose(runner.interval(x), np.asarray(interval, float),
                                               rtol=1e-8, atol=1e-10)


if __name__ == '__main__':
    unittest.main()
