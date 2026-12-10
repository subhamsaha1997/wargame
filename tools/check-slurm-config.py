"""Check real slurm-tui schema and run manuscript commands with fake job IDs.

Run with slurm-tui/lib/project on PYTHONPATH; never submits scheduler jobs.
"""
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile

from model import Project

ROOT = Path(__file__).resolve().parents[1]


def main():
    project = Project.load(ROOT / 'experiments.toml')
    scripts = sorted((ROOT / 'simulation' / 'experiments').glob('[0-9][0-9]-*.py'))
    assert {int(p.name[:2]) for p in scripts} == set(range(1,55)) | set(range(56,97))
    assert len(scripts) == 95
    assert set(project.experiments) == {p.stem[3:] for p in scripts} | {'historical-prepare'}
    assert project.defaults['env_type'] == 'module'
    assert project.defaults['env_module'] == 'miniforge'
    names = [p.stem[3:] for p in scripts if 48 <= int(p.name[:2]) <= 54 or 56 <= int(p.name[:2]) <= 62 or 64 <= int(p.name[:2]) <= 96]
    for path in scripts:
        name = path.stem[3:]
        job = project.experiments[name]
        assert f'simulation/experiments/{path.name}' in job['command']
        assert (ROOT / 'simulation' / 'plots' / (path.stem + '.gp')).is_file()
        expected = ['historical-prepare'] if 29 <= int(path.name[:2]) <= 47 or int(path.name[:2]) == 63 else []
        assert job.get('depends_on', []) == expected
    order, deps = project.order(names)
    assert order == names and all(not v for v in deps.values())
    order, deps = project.order(['historical-cone-geometry'])
    assert order == ['historical-prepare', 'historical-cone-geometry']
    order, deps = project.order(['five-farm-application'])
    assert order == ['historical-prepare', 'five-farm-application']
    # Execute actual configured commands, changing only draw count and output
    # location for an isolated smoke test. No submission or real job IDs.
    with tempfile.TemporaryDirectory() as tmp:
        for name in names:
            raw = project.experiments[name]['command']
            tokens = shlex.split(raw)
            number = int(next(p.name[:2] for p in scripts if p.stem[3:] == name))
            env = dict(os.environ)
            if number >= 93:
                assert tokens.pop(0) == 'OPENBLAS_NUM_THREADS=1', name
                env['OPENBLAS_NUM_THREADS'] = '1'
            assert tokens[0] == 'python'
            multi = number >= 64
            assert int(tokens[tokens.index('--runs')+1]) in ((50, 60, 100, 1000, 10000) if multi else (20000,))
            tokens[0] = sys.executable
            tokens[tokens.index('--runs')+1] = '2' if number >= 88 else '1' if multi else '100'
            # The newer campaigns require at least two episodes. Exercise a
            # representative arm without rerunning the full research campaign.
            if number >= 90:
                tokens += ['--arm', '0']
            if number >= 93:
                tokens += ['--horizon', '10']
            original = tokens[tokens.index('--output')+1]
            assert original.endswith('-${SLURM_JOB_ID}.dat')
            for jobid in ('99991', '99992'):
                output = Path(tmp) / Path(original.replace('${SLURM_JOB_ID}', jobid)).name
                tokens[tokens.index('--output')+1] = str(output)
                subprocess.run(tokens, cwd=ROOT, check=True, env={**env, 'SLURM_JOB_ID':jobid})
                assert output.is_file() and output.stat().st_size > 0
        assert len(list(Path(tmp).glob('*.dat'))) == 2 * len(names)
        assert len(list(Path(tmp).glob('*.json'))) == 2 * sum(
            int(p.name[:2]) >= 64 for p in scripts if p.stem[3:] in names)
    print(f'{len(project.experiments)} jobs, {len(scripts)} scripts and plots; '
          f'{len(names)} independent jobs and {2 * len(names)} isolated data outputs verified.')


if __name__ == '__main__':
    main()
