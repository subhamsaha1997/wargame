"""Stage selected report datasets under canonical names without copying data."""
import argparse
from pathlib import Path


def stage(root, destination, datasets):
    selected = []
    for stem, override in datasets:
        if override:
            source = Path(override).expanduser()
            if not source.is_file():
                raise ValueError(f'Dataset not found: {source} (DATA-{stem})')
        else:
            candidates = sorted(p for p in [root / f'{stem}.dat', *root.glob(f'{stem}-*.dat')]
                                if p.is_file())
            if len(candidates) != 1:
                listing = '\n'.join(f'  {p}' for p in candidates)
                raise ValueError(f'Expected one dataset for {stem}; found {len(candidates)} in {root}.\n'
                                 f'{listing}\nSpecify DATA-{stem}=path/to/file.dat')
            source = candidates[0]
        selected.append((stem, source.resolve()))
    destination.mkdir(parents=True, exist_ok=True)
    for stem, source in selected:
        (destination / f'{stem}.dat').symlink_to(source)
        print(f'Report data {stem}: {source}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('destination', type=Path)
    parser.add_argument('--dataset', nargs=2, action='append', required=True,
                        metavar=('STEM', 'OVERRIDE'))
    args = parser.parse_args()
    try:
        stage(args.root, args.destination, args.dataset)
    except (ValueError, OSError) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
