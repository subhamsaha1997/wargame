"""Fleet wrapper smoke tests and budget/physical invariants."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

class FleetTests(unittest.TestCase):
    def test_numbered_jobs(self):
        scripts = sorted((ROOT/'simulation'/'experiments').glob('7[1-8]-fleet-*.py'))
        self.assertEqual(len(scripts), 8)
        with tempfile.TemporaryDirectory() as tmp:
            for script in scripts:
                output = Path(tmp)/(script.stem+'.dat')
                cmd = [sys.executable, str(script), '--runs','2','--seed','42','--output',str(output)]
                subprocess.run(cmd, cwd=ROOT, check=True)
                before = output.read_text()
                p = json.loads(output.with_suffix('.json').read_text())
                self.assertEqual(p['runs'],2)
                if script.name.startswith('76-'):
                    self.assertEqual(len(p['summary']),21)
                    self.assertEqual({(r['budget'],r['defense']) for r in p['summary']},
                                     {(b,d) for b in (25,50,100) for d in
                                      ('uniform','D0','omnibus-risk','weighted-uniform','D1','D2','D3')})
                    self.assertEqual(len(p['ranking_contrasts']),12)
                    self.assertEqual({r['budget'] for r in p['ranking_contrasts']},{25,50,100})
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

    def test_reference_and_propensities(self):
        subprocess.run([sys.executable, str(ROOT/'simulation'/'multi-generator'/'python_checks.py')],cwd=ROOT,check=True)
