"""Checks for matched records, provenance, and replay-based experiments."""
import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


def run(*args, check=True):
    return subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,text=True,
                          capture_output=True,check=check)


def table(path, fields, rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)


def make_source(root):
    rows=[]
    for case in ('compliant','floor_removed'):
        for farm in range(1,6):
            for hour in range(24):
                focal=farm==2 and case=='floor_removed'
                rows.append(dict(day='2025-04-11',case=case,farm=f'ANCHOR_WIND{farm}',
                                 hour=hour,soc=4,net=11 if focal else 10,wind=100 if farm==2 else 20,
                                 request=100 if farm==2 else 20,price=30,charge=0,discharge=0,
                                 deficit=1 if focal and hour==3 else 0,converged=True))
    table(root/'results/strategic_violations/hourly.csv',list(rows[0]),rows)
    cells=['C_P','D_P_EQ_NONE','D_P_EQ_PRICE','D_P_EQ_FULL']
    records=[dict(day='2025-04-11',cell=x,energy_margin=i*10,attempted_overflow=4-i)
             for i,x in enumerate(cells)]
    table(root/'results/coordination_information/daily.csv',list(records[0]),records)
    records=[dict(reference=r,day='2025-04-11',focal_net=2,peer_net=0,
                  focal_dispatch_changes=1,peer_dispatch_changes=0) for r in ('frozen','persistence')]
    table(root/'results/matched_beliefs/daily.csv',list(records[0]),records)


class HistoricalTest(unittest.TestCase):
    def test_prepare_and_all_experiments(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);upstream=base/'upstream';out=base/'prepared';make_source(upstream)
            prepare=ROOT/'historical/prepare.py'
            denied=run(prepare,'--upstream',upstream,'--output-dir',out,check=False)
            self.assertNotEqual(denied.returncode,0)
            run(prepare,'--upstream',upstream,'--output-dir',out,'--allow-unverified')
            meta=json.loads((out/'manifest.json').read_text())
            self.assertFalse(meta['verified']);self.assertEqual(meta['mode'],'cached')
            self.assertIn('Reusing',run(prepare,'--upstream',upstream,'--output-dir',out,'--allow-unverified').stdout)
            for n in range(29,36):
                script=next((ROOT/'experiments').glob(f'{n}-*.py'))
                target=base/f'{n}.dat'
                run(script,'--input-dir',out,'--runs','2','--output',target)
                text=target.read_text()
                self.assertIn('# upstream_commit=None',text)
                self.assertIn('# column 1:',text)
                data=[list(map(float,line.split())) for line in text.splitlines()
                      if line and not line.startswith('#')]
                self.assertTrue(data)
                if n==29:
                    self.assertEqual(data[0][1],24.)
                    self.assertEqual(data[0][5],1.)
                if n==32:
                    for budget,prob,used,detected,cleared,*rest in data:
                        self.assertLessEqual(used,budget)
                        self.assertAlmostEqual(used,detected+cleared)
            for n in range(36,48):
                script=next((ROOT/'experiments').glob(f'{n}-*.py'))
                target=base/f'{n}.dat'
                run(script,'--input-dir',out,'--runs','2','--output',target)
                lines=target.read_text().splitlines()
                self.assertTrue(any(line and not line.startswith('#') for line in lines))
            with (out/'hourly.csv').open('a') as f:f.write('tamper\n')
            script=ROOT/'experiments/29-historical-reserve-economics.py'
            failure=run(script,'--input-dir',out,'--output',base/'bad.dat',check=False)
            self.assertNotEqual(failure.returncode,0)
            self.assertIn('hash does not match',failure.stderr)

    def test_simulate_in_isolated_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            base=Path(tmp);upstream=base/'upstream';make_source(upstream)
            (upstream/'config').mkdir(parents=True)
            (upstream/'data/processed').mkdir(parents=True)
            source_files={'coordination_information.py':'results/coordination_information/daily.csv',
                          'opponent_learning.py':'results/matched_beliefs/daily.csv',
                          'strategic_violations.py':'results/strategic_violations/hourly.csv'}
            scripts=upstream/'code/scripts';scripts.mkdir(parents=True)
            for name,relative in source_files.items():
                content=(upstream/relative).read_text()
                (scripts/name).write_text("from pathlib import Path\np=Path("+repr(relative)+")\np.parent.mkdir(parents=True,exist_ok=True)\np.write_text("+repr(content)+")\n")
            prepared=base/'recomputed'
            run(ROOT/'historical/prepare.py','--upstream',upstream,'--output-dir',prepared,'--mode','simulate','--allow-unverified')
            meta=json.loads((prepared/'manifest.json').read_text())
            self.assertEqual(meta['mode'],'simulate');self.assertEqual(len(meta['files']),3)
            again=run(ROOT/'historical/prepare.py','--upstream',upstream,'--output-dir',prepared,'--mode','simulate','--allow-unverified',check=False)
            self.assertNotEqual(again.returncode,0)


if __name__=='__main__': unittest.main()
