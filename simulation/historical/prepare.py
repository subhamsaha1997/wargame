"""Prepare upstream dispatch results without changing the upstream checkout."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from common import sha256

PIN = '2c542f3d733c2d76a79e57013b801dced9c2a47c'
INPUTS = {
    'hourly.csv': 'results/strategic_violations/hourly.csv',
    'coordination.csv': 'results/coordination_information/daily.csv',
    'beliefs.csv': 'results/matched_beliefs/daily.csv',
}
SOURCE_AREAS = ('code', 'config', 'data/processed')
SCRIPTS = ('coordination_information.py', 'opponent_learning.py', 'strategic_violations.py')


def git(upstream, *args):
    try:
        result = subprocess.run(['git','-C',str(upstream),*args],check=True,
            text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        return result.stdout.strip(), None
    except FileNotFoundError:
        return None, 'Git executable was not found in the job PATH.'
    except subprocess.CalledProcessError as exc:
        return None, exc.stderr.strip() or f'Git exited with status {exc.returncode}.'
    except OSError as exc:
        return None, f'Could not execute Git: {exc}'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--upstream',type=Path,default=os.environ.get('WARGAME_UPSTREAM'),required=not os.environ.get('WARGAME_UPSTREAM'))
    p.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parents[2]/'results/historical/baseline')
    p.add_argument('--mode',choices=['cached','simulate'],default='cached')
    p.add_argument('--allow-unverified',action='store_true',help='label non-pinned or modified inputs explicitly')
    a=p.parse_args()
    upstream=Path(a.upstream).expanduser().resolve()
    if not upstream.is_dir():
        p.error(f'Upstream directory is missing or inaccessible: {upstream}. '
                'Set WARGAME_UPSTREAM or --upstream to the upstream checkout root on shared storage.')
    dest=a.output_dir
    if a.mode=='simulate' and dest.exists():
        raise FileExistsError(f'Output already exists: {dest}; choose a new --output-dir')
    root,root_error=git(upstream,'rev-parse','--show-toplevel')
    issues=[]
    if root_error:
        issues.append(f'Cannot inspect Git checkout at {upstream}: {root_error}')
    elif Path(root).resolve()!=upstream:
        issues.append(f'{upstream} is not the checkout root; Git reports {root}.')
    commit=dirty=None
    if not issues:
        commit,commit_error=git(upstream,'rev-parse','HEAD')
        if commit_error:
            issues.append(f'Cannot read upstream HEAD: {commit_error}')
        tracked=list(SOURCE_AREAS)+(list(INPUTS.values()) if a.mode=='cached' else [])
        dirty,status_error=git(upstream,'status','--porcelain','--untracked-files=normal','--',*tracked)
        if status_error:
            issues.append(f'Cannot inspect upstream changes: {status_error}')
    if commit is not None and commit!=PIN:
        issues.append(f'Expected upstream commit {PIN}, found {commit}.')
    if dirty:
        issues.append('Upstream input or source files have uncommitted changes:\n'+dirty)
    verified=not issues and commit==PIN and dirty==''
    if not verified and not a.allow_unverified:
        p.error('\n'.join(issues or ['The upstream checkout could not be verified.']) +
                '\nUse --allow-unverified only if you intentionally accept unverified inputs.')
    if not verified:
        print('Warning: using unverified upstream input. '+ '; '.join(issues), file=sys.stderr)
    temporary=None
    if a.mode=='cached':
        source=upstream
    else:
        temporary=tempfile.TemporaryDirectory(prefix='wargame-upstream-')
        source=Path(temporary.name)
        for name in SOURCE_AREAS:
            shutil.copytree(upstream/name,source/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        env={**os.environ,'PYTHONPATH':str(source/'code')}
        for script in SCRIPTS:
            subprocess.run([sys.executable,'code/scripts/'+script],cwd=source,env=env,check=True)
    paths={name:source/path for name,path in INPUTS.items()}
    missing=[str(path) for path in paths.values() if not path.is_file()]
    if missing: raise FileNotFoundError('Missing upstream results: '+', '.join(missing))
    digests={name:sha256(path) for name,path in paths.items()}
    manifest=dest/'manifest.json'
    if dest.exists():
        if a.mode=='cached' and manifest.exists():
            old=json.loads(manifest.read_text())
            if (old.get('files')==digests and old.get('upstream_commit')==commit
                    and old.get('verified')==verified and old.get('dirty')==(dirty if dirty is not None else 'unknown')
                    and old.get('verification_issues',[])==issues
                    and all((dest/n).is_file() and sha256(dest/n)==h for n,h in digests.items())):
                print(f'Reusing matching prepared dataset at {dest}; verified={verified}'); return
        raise FileExistsError(f'Output already exists: {dest}; choose a new --output-dir')
    dest.parent.mkdir(parents=True,exist_ok=True)
    meta={'mode':a.mode,'upstream_commit':commit,'expected_upstream_commit':PIN,
          'verified':verified,'dirty':dirty if dirty is not None else 'unknown',
          'verification_issues':issues,
          'hourly_sha256':digests['hourly.csv'],'files':digests,
          'python':sys.version.split()[0]}
    with tempfile.TemporaryDirectory(prefix='.prepare-',dir=dest.parent) as staging:
        stage=Path(staging)
        for name,path in paths.items(): shutil.copyfile(path,stage/name)
        (stage/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
        os.rename(stage,dest)
    if temporary: temporary.cleanup()
    print(f'Prepared {dest}; upstream verified={verified}; mode={a.mode}')


if __name__=='__main__':
    main()
