"""Frozen Scottish wind panels. Units are MW for power and MWh for energy."""
from .data import ROOT
import pandas as pd


def load(kind):
    files=sorted((ROOT/'data').glob(f'{kind}-*.csv.xz'))
    if not files:
        raise FileNotFoundError('Run prepare_market.py or restore archived panels')
    panel=pd.concat([pd.read_csv(p,float_precision='round_trip') for p in files],ignore_index=True)
    panel['date']=pd.to_datetime(panel.date)
    return panel


def archive(frame,kind):
    frame=frame.sort_values(['date','sp','unit'])
    assert not frame.duplicated(['date','sp','unit']).any()
    for period,g in frame.groupby(pd.to_datetime(frame.date).dt.to_period('Q')):
        g.to_csv(ROOT/f'data/{kind}-{period}.csv.xz',index=False,
                 compression={'method':'xz','preset':4})


def legacy():
    d=load('cash').rename(columns={'unit':'bmUnit','date':'settlementDate','cut':'curtailed_mwh',
                                   'cash':'payment_gbp','sp':'settlementPeriod'})
    d['positive']=(d.payment_gbp>0)&(d.curtailed_mwh>0)
    d['year']=d.settlementDate.dt.year
    d['startTime']=(d.settlementDate.dt.tz_localize('Europe/London').dt.tz_convert('UTC')+
                    pd.to_timedelta((d.settlementPeriod-1)*30,unit='min'))
    return d
