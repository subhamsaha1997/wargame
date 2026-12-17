"""Construct the three offline panels from verified Parquet and CSV archives."""
import argparse
import hashlib
import urllib.request
import numpy as np
import pandas as pd
from core.data import ROOT
from core.panel import archive,load
from prepare import fetch,match,PARQUET

KEY=['unit','date','sp']
SOURCES=pd.read_csv(ROOT/'data/sources.tsv',sep='\t')


COLUMNS={
    'bmunits':'elexonBmUnit generationCapacity transmissionLossFactor',
    'B1610':'bmUnitID settlementDate settlementPeriod quantity',
    'PHYBMDATA':'bmUnitID settlementDate settlementPeriod recordType pnLevelFrom pnLevelTo melLevelFrom melLevelTo timeFrom timeTo',
    'PN':'bmUnit settlementDate settlementPeriod timeFrom timeTo levelFrom levelTo',
    'BOD':'bmUnit settlementDate settlementPeriod timeFrom timeTo levelFrom levelTo pairId bid',
}


def extract(row,raw,ids,converted=False):
    path=raw/row.file
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        url=f'https://raw.githubusercontent.com/{row.repository}/{row.revision}/{row.path}'
        urllib.request.urlretrieve(url,path)
    b=path.read_bytes()
    if hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()!=row.git_blob:
        raise ValueError(f'Corrupt input {path}')
    cols=COLUMNS[row.file.split('.')[0].split('_')[0]].split()
    if converted:
        d=pd.read_csv(str(path)+'.csv',usecols=cols,float_precision='round_trip')
    else:
        d=pd.read_parquet(path,columns=cols)
    d=d.rename(columns={'bmUnitID':'unit','elexonBmUnit':'unit','bmUnit':'unit',
                        'settlementDate':'date','settlementPeriod':'sp'})
    d=d[d.unit.isin(ids)].copy()
    for key in ('quantity','levelFrom','levelTo','bid','pnLevelFrom','pnLevelTo','melLevelFrom','melLevelTo'):
        if key in d:
            d[key]=pd.to_numeric(d[key])
    if 'date' in d:
        d['date']=pd.to_datetime(d.date,utc=True).dt.strftime('%Y-%m-%d')
    if 'timeFrom' in d:
        d['start']=pd.to_datetime(d.timeFrom,utc=True)
        d['end']=pd.to_datetime(d.timeTo,utc=True)
        d['sec']=(d.end-d.start).dt.total_seconds()
    return d


def schedule(d):
    # Only complete, contiguous, nonoverlapping 30-minute notification profiles.
    a=d.sort_values(KEY+['start']).drop_duplicates(KEY+['start','end','levelFrom','levelTo']).copy()
    a['energy']=a.sec*(a.levelFrom+a.levelTo)/7200
    before=a.groupby(KEY).end.shift()
    a['bad']=((before.notna()&(before!=a.start))|(a.sec<=0)|a.energy.isna())
    s=a.groupby(KEY).agg(pn=('energy','sum'),seconds=('sec','sum'),bad=('bad','max'),
                         first=('start','min')).reset_index()
    s=s[(s.seconds==1800)&(~s.bad)&(s.pn>=0)&(s['first'].dt.minute%30==0)]
    return s[KEY+['pn']]


def dispatch(get,units,pay):
    frames=[]
    files=set(SOURCES.file)
    for name in sorted(x for x in files if x.startswith('PN_')):
        date=name[3:13]
        bid='BOD_'+name[3:]
        if bid not in files:
            continue
        s=schedule(get(name))
        b=get(bid)
        b=b[(b.pairId==-1)&(b.sec==1800)&b.bid.notna()].copy()
        b['depth']=-(b.levelFrom+b.levelTo)/4
        b=b[~b.duplicated(KEY,keep=False)]
        z=s.merge(b[KEY+['bid','depth']],on=KEY,validate='1:1')
        frames.append(z[z.date==date])
    table=pd.concat(frames,ignore_index=True)
    table=table.merge(units,on='unit').merge(pay,on=KEY,how='left',validate='1:1')
    return table.fillna({'cut':0,'cash':0})


def physical(get,units,pay):
    # Later snapshots supersede earlier duplicates. Never fill missing meter readings.
    meters=[]
    pn=[]
    actions=[]
    for name in sorted(SOURCES.file, key=lambda x:x.replace('B1610.', 'B1610_z.')):
        if name.startswith('B1610'):
            meters.append(get(name)[KEY+['quantity']])
        if not name.startswith('PHYBMDATA'):
            continue
        d=get(name)
        d=d[d.date<name[10:20]]  # exclude the live archive day
        a=d[d.recordType=='PN'].rename(columns={'pnLevelFrom':'levelFrom','pnLevelTo':'levelTo'})
        p=schedule(a)
        mel=d[d.recordType=='MEL'].groupby(KEY)[['melLevelFrom','melLevelTo']].min().min(axis=1)
        pn.append(p.merge(mel.rename('mel'),on=KEY,how='left'))
        actions.append(d[d.recordType=='BOALF'][KEY])
    s=pd.concat(pn).drop_duplicates(KEY,keep='last')
    m=pd.concat(meters).drop_duplicates(KEY,keep='last')
    acts=pd.concat(actions).drop_duplicates().assign(instruction=1)
    t=s.merge(m,on=KEY,validate='1:1').merge(units,on='unit')
    t=t.merge(acts,on=KEY,how='left').merge(pay,on=KEY,how='left',validate='1:1')
    t['meter']=t.quantity/2
    return t.drop(columns='quantity').fillna({'instruction':0,'cut':0,'cash':0})


def build(raw,converted=False):
    data=load('cash')
    data['date']=data.date.dt.strftime('%Y-%m-%d')
    ids=set(data.unit)
    pay=data[KEY+['cut','cash']]
    def get(name):
        row=SOURCES[SOURCES.file==name].iloc[0]
        return extract(row,raw,ids,converted)
    units=get('bmunits.parquet')
    units['cap']=pd.to_numeric(units.generationCapacity)
    units['north']=(pd.to_numeric(units.transmissionLossFactor)<-.015).astype(int)
    units=units[units.cap>0][['unit','cap','north']]
    for fn in (dispatch,physical):
        d=fn(get,units,pay)
        print(fn.__name__,len(d),d.unit.nunique(),d.date.nunique(),d.date.min(),d.date.max(),flush=True)
        archive(d,fn.__name__)


def cash(d):
    x=d[['bmUnit','settlementDate','settlementPeriod','curtailed_mwh','payment_gbp','matched']].copy()
    x.columns=KEY+['cut','cash','matched']
    archive(x,'cash')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--raw',type=type(ROOT),default=ROOT/'raw/market')
    p.add_argument('--converted',action='store_true',help='Read equivalent CSV extracts next to verified Parquet')
    args=p.parse_args()
    if not args.converted:
        raw=fetch()
        d=pd.read_parquet(raw/PARQUET)
        for col in ('curtailed_mwh','payment_gbp'):
            d[col]=pd.to_numeric(d[col])
        cash(match(d,raw))
    build(args.raw,args.converted)
