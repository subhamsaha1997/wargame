"""Fetch two pinned public mirrors, verify their checksums and build the calibration."""
from pathlib import Path
import hashlib
import urllib.request
import pandas as pd
import numpy as np
from core.data import ROOT,save

SC='ConnorLava42/scottish-wind-curtailment/9457402e6295f9a27a8ffa2eca2d4024f6b8af8d/data/processed'
BOA='KshitanjaySondhi/UK-Energy-and-Curtailment-Grid-Analysis/deece79e3ff370e199a0606f24c541cbcbf73e6a'
PARQUET='scottish_wind_curtailment.parquet'
HASHES={
    PARQUET:'b84a98faf6a572bd1f8ecc2d012872bb59b4469511ae5b18304434409b505416',
    'boa_data_2023_24.csv':'9df87164fa8a4d53d63a4ad593152c6ed4d6f00f581e5e6cf93d07b6f3f6131d',
    'boa_data_2024_25.csv':'ffdaf7311ed6e68d30ad01868b3075f1a4d4dbb998fbfcdf2b84702b571c49dd',
    'boa_data_2025_26.csv':'d7d46ad2c97a711d0ed1e4b601ea5dafcf57c315d26938e9a8bb6ea37adb8b9e',
}


def fetch():
    raw=ROOT/"raw"
    raw.mkdir(exist_ok=True)
    for name,sha in HASHES.items():
        path=raw/name
        if not path.exists():
            source=SC if name==PARQUET else BOA
            urllib.request.urlretrieve(f"https://raw.githubusercontent.com/{source}/{name}",path)
        if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:
            raise ValueError(f"Bad source hash for {name}")
    return raw


def match(d,raw):
    assert len(d)==745468 and (d._merge=='both').all()
    d=d.copy()
    d['year']=pd.to_datetime(d.settlementDate).dt.year
    d=d[d.year.isin([2024,2025])].copy()
    d['settlementDate']=pd.to_datetime(d.settlementDate).dt.strftime('%Y-%m-%d')
    d['unit']=d.bmUnit.str.replace('^[TE]_','',regex=True)
    n=pd.concat([pd.read_csv(raw/file) for file in HASHES if file.endswith('csv')])
    n=n.rename(columns={'Date':'settlementDate','Settlement_Period':'settlementPeriod','Generator_Name':'unit'})
    keys=['settlementDate','settlementPeriod','unit']
    n=n.groupby(keys,as_index=False)['BOA_Volume'].sum()
    m=d.merge(n,on=keys,how='left',validate='one_to_one')
    m['positive']=(m.curtailed_mwh>0)&(m.payment_gbp>0)
    m['matched']=m.positive&(m.BOA_Volume<0)&((m.curtailed_mwh+m.BOA_Volume/2).abs()<=.01)
    return m


def summarize(m):
    metrics=[]
    for y,d in m.groupby('year'):
        samples={'net':d,'positive':d[d.positive],'reverse':d[d.payment_gbp<0],
                 'matched':d[d.matched]}
        for group,x in samples.items():
            v=x.curtailed_mwh.sum()
            c=x.payment_gbp.sum()
            metrics.append([y,group,len(x),x.bmUnit.nunique(),v,c,c/v])
    save(ROOT/'results/113-payments.dat',pd.DataFrame(metrics,columns=
         'year group rows units mwh gbp gbp_mwh'.split()),
         ['Scottish-classified units, accepted bids. Indicative cashflows, GBP.',
          'Net includes every row. Reverse denotes negative cash. Positive needs positive MWh and GBP.',
          'Matched is the positive subset within 0.01 MWh of NESO half-hour volumes.'])
    x=m[m.matched].copy()
    x['utc']=pd.to_datetime(x.startTime,utc=True)
    x['block']=x.utc.dt.floor('2h')
    x['hour']=x.utc.dt.hour%2
    hourly=x.groupby(['year','block','hour']).agg(mwh=('curtailed_mwh','sum'),
                  gbp=('payment_gbp','sum'),slots=('utc','nunique'))
    a=hourly[hourly.slots==2].unstack().dropna()
    result=pd.DataFrame(index=a.index)
    for i in range(2):
        result[f'gbp_mwh_{i+1}']=a['gbp',i]/a['mwh',i]
        result[f'mwh_{i+1}']=a['mwh',i]
    result=result.reset_index()
    result['block']=result.block.dt.strftime('%Y-%m-%dT%H:%MZ')
    save(ROOT/'data/rates.dat',result,[
        'Positive Scottish bid cash per MWh. Two consecutive UTC hours per row.',
        'Each of four half-hours has at least one matched record. Gaps are skipped.'])
    print(result.groupby('year').size())


def main():
    raw=fetch()
    d=pd.read_parquet(raw/PARQUET)
    matched=match(d,raw)
    summarize(matched)
    matched.to_csv(raw/'joined.csv.gz',index=False)


if __name__=="__main__":
    main()
