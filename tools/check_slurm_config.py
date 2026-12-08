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
    scripts = sorted((ROOT / 'experiments').glob('[0-9][0-9]-*.py'))
    assert len(scripts) == 54
    assert len(project.experiments) == 55
    assert project.defaults['env_type'] == 'module'
    assert project.defaults['env_module'] == 'miniforge'
    names = [p.stem[3:] for p in scripts if 48 <= int(p.name[:2]) <= 54]
    for path in scripts:
        name = path.stem[3:]
        job = project.experiments[name]
        assert f'experiments/{path.name}' in job['command']
        assert (ROOT / 'plots' / (path.stem + '.gp')).is_file()
        expected = ['historical-prepare'] if 29 <= int(path.name[:2]) <= 47 else []
        assert job.get('depends_on', []) == expected
    order, deps = project.order(names)
    assert order == names and all(not v for v in deps.values())
    order, deps = project.order(['historical-cone-geometry'])
    assert order == ['historical-prepare', 'historical-cone-geometry']
    # Execute actual configured commands, changing only draw count and output
    # location for an isolated smoke test. No submission or real job IDs.
    with tempfile.TemporaryDirectory() as tmp:
        for name in names:
            raw = project.experiments[name]['command']
            tokens = shlex.split(raw)
            assert tokens[0] == 'python' and tokens[tokens.index('--runs')+1] == '20000'
            tokens[0] = sys.executable
            tokens[tokens.index('--runs')+1] = '100'
            original = tokens[tokens.index('--output')+1]
            assert original.endswith('-${SLURM_JOB_ID}.dat')
            for jobid in ('99991', '99992'):
                output = Path(tmp) / Path(original.replace('${SLURM_JOB_ID}', jobid)).name
                tokens[tokens.index('--output')+1] = str(output)
                subprocess.run(tokens, cwd=ROOT, check=True, env={**os.environ, 'SLURM_JOB_ID':jobid})
                assert output.is_file() and output.stat().st_size > 0
        assert len(list(Path(tmp).glob('*.dat'))) == 14
    print('55 jobs, 54 scripts and plots; seven independent jobs and 14 isolated output files verified.')


if __name__ == '__main__':
    main()
