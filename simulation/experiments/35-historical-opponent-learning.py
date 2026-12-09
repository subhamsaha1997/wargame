"""Evaluate paired daily effects of adaptive rival beliefs."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
from common import args, output, summary_table


def main():
    a=args(__doc__)
    records,meta=summary_table(a.input_dir,'beliefs.csv')
    table={}
    for r in records:
        if r['reference'] not in ('frozen','persistence'): continue
        day=r['day'][:10]
        if r['reference'] in table.setdefault(day,{}): raise ValueError('Duplicate day and reference')
        table[day][r['reference']]=r
    days=sorted(table); rows=[]
    for i,day in enumerate(days,1):
        if set(table[day]) != {'frozen','persistence'}: raise ValueError(f'Missing comparison {day}')
        frozen,previous=(table[day][k] for k in ('frozen','persistence'))
        rows.append((i,float(frozen['focal_net']),float(previous['focal_net']),
                     float(frozen['focal_dispatch_changes']),float(frozen['peer_dispatch_changes'])))
    output(a,'Paired effects of opponent-belief learning',
           ['day-index','update-minus-frozen-focal-net-USD','update-minus-persistence-focal-net-USD',
            'focal-dispatch-changes-versus-frozen','peer-dispatch-changes-versus-frozen'],rows,meta,
           ['Net settlement includes modeled overflow fees; all arms use the same days.',
            'Persistence comparison changes the predictor as well as whether beliefs are updated.',
            'Day index mapping: '+', '.join(f'{i}={d}' for i,d in enumerate(days,1))])


if __name__=='__main__':
    main()
