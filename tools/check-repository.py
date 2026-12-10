"""Static cross-check of experiment IDs, Slurm commands, outputs and plots."""
import re
import shlex
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    project = tomllib.loads((ROOT/'experiments.toml').read_text())
    jobs = project['experiments']
    scripts = sorted((ROOT/'simulation'/'experiments').glob('[0-9][0-9]-*.py'))
    stems = {p.stem for p in scripts}
    plots = {p.stem for p in (ROOT/'simulation'/'plots').glob('[0-9][0-9]-*.gp')}
    assert stems == plots, (stems-plots, plots-stems)
    ids = [int(p.name[:2]) for p in scripts]
    assert len(ids) == len(set(ids)), 'duplicate experiment IDs'
    assert set(ids) == set(range(1,55)) | set(range(56,97)), ids
    names = {p.stem[3:] for p in scripts}
    assert set(jobs) == names | {'historical-prepare'}, 'orphan/missing job'
    for path in scripts:
        number = int(path.name[:2]); name = path.stem[3:]; job = jobs[name]
        tokens = shlex.split(job['command'])
        prefix = ['OPENBLAS_NUM_THREADS=1'] if number >= 93 else []
        assert tokens[:len(prefix)+2] == prefix + ['python', f'simulation/experiments/{path.name}'], name
        expected_output = 'results/'+path.stem+'-${SLURM_JOB_ID}.dat'
        assert tokens[tokens.index('--output')+1] == expected_output, name
        deps = ['historical-prepare'] if 29 <= number <= 47 or number == 63 else []
        assert job.get('depends_on', []) == deps, name
        if number >= 64:
            assert tokens[tokens.index('--runs')+1] == ('10000' if number == 80 else '1000' if number == 79 else '50' if number == 78 else '60' if 68 <= number <= 70 else '100'), name
            assert tokens[tokens.index('--seed')+1] == ('20261212' if number >= 93 else '20261211' if number >= 90 else '20261210' if number >= 71 else '20261209' if number >= 68 else '20261208'), name
        if 56 <= number <= 62:
            assert tokens[tokens.index('--runs')+1] == '20000', name
            assert tokens[tokens.index('--seed')+1] == '20261207', name
            gp = (ROOT/'simulation'/'plots'/f'{path.stem}.gp').read_text()
            assert f'results/{path.stem}.dat' in gp and 'DATAFILE' in gp, name
    print(f'{len(stems)} experiments, {len(plots)} plots, {len(jobs)} Slurm jobs: consistent.')


if __name__ == '__main__': main()
