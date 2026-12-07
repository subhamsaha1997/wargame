"""Compare three rival-information regimes on matched operating days."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
from common import args, output, summary_table


def main():
    a=args(__doc__)
    records,meta=summary_table(a.input_dir,'coordination.csv')
    keys=('D_P_EQ_NONE','D_P_EQ_PRICE','D_P_EQ_FULL')
    table={}
    for r in records:
        if r['cell'] not in keys: continue
        day=r['day'][:10]
        if r['cell'] in table.setdefault(day,{}): raise ValueError('Duplicate day and cell')
        table[day][r['cell']]=r
    days=sorted(table); rows=[]
    for i,day in enumerate(days,1):
        if set(table[day]) != set(keys): raise ValueError(f'Missing paired cell {day}')
        none,aggregate,individual=(table[day][k] for k in keys)
        margins=[float(x['energy_margin']) for x in (none,aggregate,individual)]
        overflow=[float(x['attempted_overflow']) for x in (none,aggregate,individual)]
        rows.append((i,*margins,margins[1]-margins[0],margins[2]-margins[1],*overflow))
    output(a,'Rival information and decentralized dispatch',
           ['day-index','zero-rivals-margin-USD','aggregate-rivals-margin-USD','individual-rivals-margin-USD',
            'aggregate-minus-zero-USD','individual-minus-aggregate-USD','zero-rivals-overflow-MWh',
            'aggregate-rivals-overflow-MWh','individual-rivals-overflow-MWh'],rows,meta,
           ['Matched decentralized equal-fee regimes, perfect own wind and price foresight.',
            'PRICE cell supplies aggregate rival requests, not a forecast of prices.',
            'Operating margin excludes the modeled overflow fee.',
            'Day index mapping: '+', '.join(f'{i}={d}' for i,d in enumerate(days,1))])


if __name__=='__main__':
    main()
