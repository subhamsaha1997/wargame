"""Compatibility entry point for the canonical manuscript experiments."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
from canonical import calculate, SEED
from exact_settlement import calculate_exact

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed',type=int,default=SEED)
    p.add_argument('--draws',type=int,default=20000)
    p.add_argument('--output-dir',type=Path,default=Path(__file__).resolve().parents[2]/'results'/'canonical-legacy')
    p.add_argument('--exact-only',action='store_true',help='Run only the exact settlement gain optimizations')
    a=p.parse_args()
    if a.seed < 0:
        p.error('seed must be nonnegative')
    a.output_dir.mkdir(parents=True,exist_ok=True)
    summary={} if a.exact_only else calculate(a.output_dir,a.seed,a.draws)
    exact=calculate_exact(a.seed)
    (a.output_dir/'exact-settlement.json').write_text(json.dumps(exact,indent=2)+'\n')
    summary.update(exact_aligned=exact['aligned']['value'],
                   exact_minimax_lower=exact['common_blind_lower']['actual_gain'],
                   exact_omnibus_lower=exact['omnibus_lower']['actual_gain'],
                   exact_omnibus_upper=exact['omnibus_upper'],
                   exact_ratio_lower=exact['ratio_lower'],
                   exact_ratio_upper=exact['ratio_upper'])
    print(json.dumps(summary,indent=2,default=float))
