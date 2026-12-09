"""Dataset selection tests for report figures (no Gnuplot required)."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / 'tools' / 'stage-report-data.py'
STEM = '75-fleet-feasibility'


class ReportDataTests(unittest.TestCase):
    def test_suffix_and_explicit_override(self):
        with tempfile.TemporaryDirectory(prefix='wargame path: with spaces ') as tmp:
            root = Path(tmp)
            run = root / (STEM + '-12345.dat')
            run.write_text('slurm')
            def invoke(dest, override=''):
                return subprocess.run(
                    [sys.executable, str(SCRIPT), str(root), str(root / dest),
                     '--dataset', STEM, override],
                    capture_output=True, text=True)
            self.assertEqual(invoke('first').returncode, 0)
            alias = root / 'first' / (STEM + '.dat')
            self.assertTrue(alias.is_symlink())
            self.assertEqual(alias.read_text(), 'slurm')
            baseline = root / (STEM + '.dat')
            baseline.write_text('baseline')
            ambiguous = invoke('ambiguous')
            self.assertNotEqual(ambiguous.returncode, 0)
            self.assertIn('Specify DATA-' + STEM, ambiguous.stderr)
            self.assertEqual(invoke('override', str(run)).returncode, 0)
            self.assertEqual((root / 'override' / (STEM + '.dat')).read_text(), 'slurm')
            run.unlink()
            self.assertEqual(invoke('baseline').returncode, 0)
            self.assertEqual((root / 'baseline' / (STEM + '.dat')).read_text(), 'baseline')
            baseline.unlink()
            missing = invoke('missing')
            self.assertNotEqual(missing.returncode, 0)
            self.assertIn('found 0', missing.stderr)


if __name__ == '__main__':
    unittest.main()
