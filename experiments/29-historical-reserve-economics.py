"""Compare paired compliant and reserve-floor-relaxed dispatch outcomes."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'historical'))
from common import args, load, output, FOCAL


def main():
    a=args(__doc__)
    pairs,days,farms,focal,meta=load(a.input_dir,a.tolerance)
    rows=[]
    for day_index,day in enumerate(days,1):
        deltas={farm:sum(pairs[(day,farm,h)]['floor_removed'][1]-
                         pairs[(day,farm,h)]['compliant'][1] for h in range(24))
                for farm in farms}
        deficits=[r[4] for r in focal if r[0]==day]
        focal_gain=deltas[FOCAL]
        peer_gain=sum(v for name,v in deltas.items() if name!=FOCAL)
        rows.append((day_index,focal_gain,peer_gain,focal_gain+peer_gain,
                     sum(deficits),sum(x>a.tolerance for x in deficits)))
    notes=['Each day pairs the identical historical input under compliant and floor-removed simulations.',
           'Net settlement includes the upstream equal-share overflow fee; reserve payment cancels.',
           'Shortfall is post-hour SOC deficit (MWh), and its hourly sum is MWh-hours, not delivered-energy loss.',
           'Day index mapping: '+', '.join(f'{i}={day}' for i,day in enumerate(days,1))]
    output(a,'Historical-input paired reserve-floor economics',
           ['day-index','focal-delta-net-USD','peers-delta-net-USD','fleet-delta-net-USD',
            'summed-SOC-deficit-MWh-hours','shortfall-hours'],rows,meta,notes)


if __name__=='__main__':
    main()
