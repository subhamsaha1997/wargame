import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'simulation' / 'core'))
from canonical import EXPERIMENTS, collect, save, calculate, SEED, N, MU


class CanonicalTests(unittest.TestCase):
    def test_independent_jobs_and_legacy_output(self):
        expected = {56: 1, 57: 1, 58: 3, 59: 1, 60: 3, 61: 1, 62: 2}
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            summary = calculate(root/'legacy', SEED, 100)
            self.assertEqual(summary['positive_plus'], 33)
            self.assertEqual(summary['positive_minus'], 49)
            self.assertAlmostEqual(summary['frontier'], 1564.82270434, places=6)
            self.assertAlmostEqual(summary['omnibus_frontier'], 4494.33175510, places=6)
            self.assertAlmostEqual(summary['missed_floor'], 771.26048116, places=6)
            self.assertAlmostEqual(summary['mask_gain'], 88.06849396, places=6)
            self.assertAlmostEqual(summary['hybrid_null_gain'], 70.26536046, places=6)
            for n in EXPERIMENTS:
                path = save(n, SEED, 100, root/f'{n}.dat')
                raw = path.read_text()
                self.assertEqual(raw.count('# block '), expected[n])
                self.assertEqual(len(raw.split('\n\n\n')), expected[n])
                blocks, part = collect(n, SEED, 100)
                self.assertEqual(json.loads(next(x[10:] for x in raw.splitlines() if x.startswith('# summary='))), json.loads(json.dumps(part, default=float)))
                for block,(name,(cols,data)) in zip(raw.split('\n\n\n'), blocks.items()):
                    rows = np.array([[float(x) for x in line.split()] for line in block.splitlines() if line and not line.startswith('#')])
                    np.testing.assert_allclose(rows,data,rtol=1e-10,atol=1e-10)
                    np.testing.assert_allclose(np.loadtxt(root/'legacy'/f'{name}.dat',ndmin=2),rows,rtol=1e-12,atol=1e-12)
                save(n, SEED, 100, path)
                self.assertEqual(path.read_text(), raw)

    def test_theory_and_power(self):
        blocks, summary = collect(58, SEED, 20000)
        self.assertLess(summary['mc_max_error'], .02)
        self.assertGreater(summary['min_cap_slack'], 0.)
        self.assertAlmostEqual(summary['mu_aligned'], MU)
        self.assertEqual(N, 168)
        hybrid = collect(62, SEED, 100)[0]['07-meter'][1]
        for sd in (.3,.75):
            r = hybrid[np.isclose(hybrid[:,0],sd)][0]
            self.assertEqual(r[4],1)
            self.assertAlmostEqual(r[2],r[3])
        self.assertTrue(np.all(hybrid[:,3]<=hybrid[:,2]+1e-7))
        for args in [(55,SEED,100),(58,-1,100),(58,SEED,99)]:
            with self.assertRaises(ValueError): collect(*args)


if __name__ == '__main__': unittest.main()
