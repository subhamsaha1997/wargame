"""Test plotting argument forwarding without requiring gnuplot or fish."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which('make'), 'make is required')
class MakefileTests(unittest.TestCase):
    def test_plotting_backends(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copyfile(ROOT / 'Makefile', root / 'Makefile')
            (root / 'simulation' / 'plots').mkdir(parents=True)
            (root / 'results').mkdir()
            stem = '56-canonical-directional-weights'
            (root / 'simulation' / 'plots' / (stem + '.gp')).write_text('plot x\n')
            data = root / 'results' / (stem + '-12345.dat')
            data.write_text('1 2\n')
            target = 'results/figures/' + stem + '.pdf'
            # Stand-in for each backend: require absolute input/output paths,
            # and the exact fish command before writing the sentinel output.
            mock = root / 'mock-plotter'
            mock.write_text('''#!/bin/sh
set -eu
if [ "$1" = '-c' ]; then
    test "$2" = 'gnuplot2luapdf "$argv[1]" "$argv[2]"'
    shift 2
fi
test "$#" -eq 2
test "$DATAFILE" = "$EXPECTED_DATA"
test "$1" = "$EXPECTED_PLOT"
test "$2" = "$(pwd)/figure.pdf"
test -f "$DATAFILE"
test -f "$1"
printf 'mock pdf\\n' > "$2"
''')
            mock.chmod(0o755)
            env = dict(os.environ, EXPECTED_DATA=str(data),
                       EXPECTED_PLOT=str(root / 'simulation' / 'plots' / (stem + '.gp')))
            for backend in ('FISH', 'PLOTTER'):
                with self.subTest(backend=backend):
                    subprocess.run(['make', target, f'{backend}={mock}'],
                                   cwd=root, env=env, check=True)
                    self.assertEqual((root / target).read_text(), 'mock pdf\n')
                    (root / target).unlink()

            # Paper plots and report plots now share the central results tree.
            paper_target = root / target
            subprocess.run(['make', 'paper', f'PLOTTER={mock}'], cwd=root, env=env, check=True)
            self.assertEqual(paper_target.read_text(), 'mock pdf\n')
            subprocess.run(['make', 'paper-copy'], cwd=root, env=env, check=True)
            self.assertEqual(paper_target.read_text(), 'mock pdf\n')
            # Copy from a custom figure directory without changing its contents.
            alternate = root / 'alternate'
            alternate.mkdir()
            (alternate / (stem + '.pdf')).write_text('alternate pdf')
            subprocess.run(['make', 'paper-copy', 'FIGURE_DIR=alternate',
                            'PAPER_FIGURE_DIR=results/figures'], cwd=root, env=env, check=True)
            self.assertEqual(paper_target.read_text(), 'alternate pdf')
            self.assertEqual((alternate / (stem + '.pdf')).read_text(), 'alternate pdf')
            paper_target.unlink()
            result = subprocess.run(['make', 'paper-copy'], cwd=root, env=env, capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(paper_target.exists())


if __name__ == '__main__':
    unittest.main()
