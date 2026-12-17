"""Forecast signed indicative cash per accepted MWh, with a one-month embargo."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core.panel import legacy,ROOT
from prepare import SC
REV=SC.split('/')[2]
import pandas as pd
VOL, CASH = 'curtailed_mwh', 'payment_gbp'
KEYS = ['settlementDate','bmUnit',VOL,CASH]


def load():
    data=legacy()
    data['month'] = pd.to_datetime(data.settlementDate).dt.to_period('M')
    data = data[(data[VOL]>0)&data.month.dt.year.isin([2024,2025])]
    assert not data[KEYS].isna().any().any()
    return data


def predict(train, test):
    assert train.month.max() < test.month.min()-1
    pooled = train[CASH].sum()/train[VOL].sum()
    by_unit = train.groupby('bmUnit')[[VOL,CASH]].sum()
    forecast = test.bmUnit.astype(str).map(by_unit[CASH]/by_unit[VOL])
    return pooled,forecast.fillna(pooled),forecast.notna()


def evaluate(d):
    out=[]
    for m in pd.period_range('2025-01','2025-12',freq='M'):
        x=d[d.month==m].copy()
        train=d[(d.month>=m-4)&(d.month<m-1)]
        pooled,unit,seen=predict(train,x)
        predictions={'rolling_pool':pooled,'rolling_unit':unit,
                     'frozen_unit':predict(d[d.month<'2024-12'],x)[1],
                     'expanding_unit':predict(d[d.month<m-1],x)[1]}
        row=dict(month=str(m),rows=len(x),mwh=x[VOL].sum(),seen_mwh=x.loc[seen,VOL].sum())
        for key,rate in predictions.items():
            row[key]=(x[CASH]-x[VOL]*rate).abs().sum()
        out.append(row)
    table=pd.DataFrame(out).set_index('month')
    table.loc['2025']=table.sum()
    assert table.loc['2025','rows']==257956
    table['rows']=table.rows.astype(int)
    for key in ['seen_mwh',*predictions]:
        table[key]/=table.mwh
    return table.rename(columns={'seen_mwh':'seen_volume_share'})


if __name__=='__main__':
    result=evaluate(load())
    with (ROOT/'results/120-rates.dat').open('w') as stream:
        for line in [
            'Scottish wind extract from ConnorLava42/scottish-wind-curtailment at '+REV,
            'All accepted reductions with positive MWh. Includes negative and zero cashflows.',
            'Full extract rather than positive-only NESO-matched subset. Year uses settlement date.',
            'Last four columns are volume-weighted absolute errors in GBP/MWh. Lower is better.',
            'Effective rates are sum of cash divided by sum of accepted reduction MWh.',
            'For month t, rolling uses months t-4,t-3,t-2. No t-1 data. Unit falls back to pool if unseen.',
            'Frozen uses Jan-Nov 2024. Expanding uses Jan 2024 through t-2. Seen share uses rolling.',
            'Static snapshot with possible later revisions. This is a retrospective time split.',
            'No prediction of bid acceptance, manipulation, counterfactual profit or monitoring effects.',
            'month '+' '.join(result.columns)]:
            print('#',line,file=stream)
        result.to_csv(stream,sep=' ',header=False,float_format='%.9g')
    print(result.tail(1).to_string())
