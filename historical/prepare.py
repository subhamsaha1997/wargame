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
        return subprocess.run(['git','-C',str(upstream),*args],check=True,
            text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout.strip()
    except (FileNotFoundError, subprocess.CalledProcessError):
        return None


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--upstream',type=Path,default=os.environ.get('WARGAME_UPSTREAM'),required=not os.environ.get('WARGAME_UPSTREAM'))
    p.add_argument('--output-dir',type=Path,default=Path('results/historical/baseline'))
    p.add_argument('--mode',choices=['cached','simulate'],default='cached')
    p.add_argument('--allow-unverified',action='store_true',help='label non-pinned or modified inputs explicitly')
    a=p.parse_args()
    upstream=Path(a.upstream).expanduser().resolve()
    dest=a.output_dir
    if a.mode=='simulate' and dest.exists():
        raise FileExistsError(f'Output already exists: {dest}; choose a new --output-dir')
    commit=git(upstream,'rev-parse','HEAD')
    tracked=list(SOURCE_AREAS)+(list(INPUTS.values()) if a.mode=='cached' else [])
    dirty=git(upstream,'status','--porcelain','--untracked-files=normal','--',*tracked)
    verified=commit==PIN and dirty==''
    if not verified and not a.allow_unverified:
        p.error(f'Upstream must be clean at {PIN}; actual commit={commit}, changes={dirty!r}. Use --allow-unverified to label other inputs explicitly.')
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
                    and old.get('verified')==verified and all((dest/n).is_file() and sha256(dest/n)==h for n,h in digests.items())):
                print(f'Reusing matching prepared dataset at {dest}; verified={verified}'); return
        raise FileExistsError(f'Output already exists: {dest}; choose a new --output-dir')
    dest.parent.mkdir(parents=True,exist_ok=True)
    meta={'mode':a.mode,'upstream_commit':commit,'expected_upstream_commit':PIN,
          'verified':verified,'dirty':dirty if dirty is not None else 'unknown',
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
