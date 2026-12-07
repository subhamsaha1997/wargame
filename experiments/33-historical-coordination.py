"""Compare centralized and decentralized realized operating margin by day."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
from common import args, output, summary_table


def main():
    a=args(__doc__)
    records,meta=summary_table(a.input_dir,'coordination.csv')
    table={}
    for r in records:
        if r['cell'] not in ('C_P','D_P_EQ_FULL'): continue
        day=r['day'][:10]; cell=r['cell']
        if cell in table.setdefault(day,{}): raise ValueError('Duplicate day and cell')
        table[day][cell]=r
    days=sorted(table); rows=[]
    for i,day in enumerate(days,1):
        if set(table[day]) != {'C_P','D_P_EQ_FULL'}: raise ValueError(f'Missing paired cell {day}')
        c,d=(table[day][k] for k in ('C_P','D_P_EQ_FULL'))
        cm,dm=float(c['energy_margin']),float(d['energy_margin'])
        rows.append((i,cm,dm,cm-dm,float(c['attempted_overflow']),float(d['attempted_overflow'])))
    output(a,'Centralized versus decentralized dispatch',
           ['day-index','central-operating-margin-USD','decentral-operating-margin-USD',
            'margin-difference-USD','central-attempted-overflow-MWh','decentral-attempted-overflow-MWh'],rows,meta,
           ['Both cells use perfect foresight, the same five owners and historical-input days.',
            'Operating margin is energy revenue minus degradation; it excludes the modeled overflow fee.',
            'Day index mapping: '+', '.join(f'{i}={d}' for i,d in enumerate(days,1))])


if __name__=='__main__':
    main()
