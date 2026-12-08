"""Fleet wrapper smoke tests and budget/physical invariants."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

@unittest.skipUnless(shutil.which('node'), 'Node.js required')
class FleetTests(unittest.TestCase):
    def test_numbered_jobs(self):
        scripts = sorted((ROOT/'experiments').glob('7[1-8]-fleet-*.py'))
        self.assertEqual(len(scripts), 8)
        with tempfile.TemporaryDirectory() as tmp:
            for script in scripts:
                output = Path(tmp)/(script.stem+'.dat')
                cmd = [sys.executable, str(script), '--runs','2','--seed','42','--output',str(output)]
                subprocess.run(cmd, cwd=ROOT, check=True)
                before = output.read_text()
                p = json.loads(output.with_suffix('.json').read_text())
                self.assertEqual(p['runs'],2)
                for row in p['summary']:
                    self.assertLessEqual(row['audits'],row['budget'])
                    if not row['defense'].startswith('optional-'):
                        self.assertEqual(row['audits'],row['budget'])
                    self.assertGreaterEqual(row['unused'],-1e-8)
                    self.assertLessEqual(row['unrecovered'],row['raw']+1e-8)
                    self.assertTrue(0<=row['violation']<=1)
                    self.assertAlmostEqual(row['over']+row['under']+row['mixed'],row['violation'])
                    self.assertLessEqual(row['bound'],row['loose']+1e-8)
                    if row['policy']=='truth':
                        self.assertEqual(row['unrecovered'],0)
                        self.assertEqual(row['violation'],0)
                subprocess.run(cmd,cwd=ROOT,check=True)
                self.assertEqual(before,output.read_text())

    def test_propensities(self):
        subprocess.run(['node', str(ROOT/'multi_generator'/'fleet_checks.cjs')],cwd=ROOT,check=True)
