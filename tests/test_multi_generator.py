"""Independent entry-point smoke tests and checked-in numerical contracts."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which('node'), 'Node.js is required for learning experiments')
class MultiGeneratorTests(unittest.TestCase):
    def test_numbered_jobs(self):
        scripts = sorted(p for p in (ROOT/'experiments').glob('*-multi-*.py')
                         if 64 <= int(p.name[:2]) <= 70)
        self.assertEqual(len(scripts), 7)
        with tempfile.TemporaryDirectory() as tmp:
            for script, count in zip(scripts, [2, 1, 1, 1, 1, 1, 2]):
                output = Path(tmp)/(script.stem+'-99991.dat')
                cmd = [sys.executable, str(script), '--runs', '1', '--seed', '42',
                       '--output', str(output)]
                subprocess.run(cmd, cwd=ROOT, check=True)
                data = output.read_text()
                self.assertEqual(data.count('# block '), count)
                self.assertEqual(len(data.strip().split('\n\n\n')), count)
                for block in data.strip().split('\n\n\n'):
                    n = sum(line.startswith('# column ') for line in block.splitlines())
                    rows = [line.split() for line in block.splitlines()
                            if line and not line.startswith('#')]
                    self.assertTrue(rows and all(len(row) == n for row in rows))
                result = json.loads(output.with_suffix('.json').read_text())
                self.assertEqual(result['runs'], 1)
                self.assertEqual(result['seed'], 42)
                self.assertTrue(any(result['tables'].values()))
                subprocess.run(cmd, cwd=ROOT, check=True)
                self.assertEqual(output.read_text(), data)
                if int(script.name[:2]) == 68:
                    self.assertFalse(result['tables']['coupled_runs'])
                elif int(script.name[:2]) in (69, 70):
                    self.assertFalse(result['tables']['audit_validation'])
                    self.assertTrue(result['summary']['contrasts'])

    def test_baseline_certificates(self):
        def summary(n):
            p, = (ROOT/'results').glob(f'{n}-multi-*.dat')
            return json.loads(next(x[10:] for x in p.read_text().splitlines()
                                   if x.startswith('# summary ')))
        self.assertEqual(summary(64)['brSummary']['simultaneous']['cycling'], 38)
        self.assertEqual(summary(65)['learning']['summary'][0]['meanRegret'], 425)
        self.assertEqual(summary(66)[3]['allStateCandidate'], 0)
        self.assertEqual(summary(67)['monitor']['summary'][1]['bothSecond'], 100)
        s = summary(70)
        self.assertLess(s['guardThreshold'], 600)
        self.assertGreater(s['robust'], 600)
        for arm in s['arms']:
            if arm['mode'] == 'guard':
                self.assertEqual(arm['finalTruth'], arm['runs'])
                self.assertEqual(arm['tailGreedyViolation'], 0)


if __name__ == '__main__':
    unittest.main()
