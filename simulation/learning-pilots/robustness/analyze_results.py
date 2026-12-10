"""Generate the robustness tables and figures from saved seed records.
Uses regenerated CSVs when present, otherwise the committed compressed originals.
Run from any directory; output goes to results/ and figures/ beside this script.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

P=Path(__file__).resolve().parent
R=P/'results'; F=P/'figures'
R.mkdir(exist_ok=True); F.mkdir(exist_ok=True)
plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'learning-robustness','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':120})

def load(name):
    plain=P/(name+'_results.csv')
    return pd.read_csv(plain if plain.exists() else R/(name+'_results.csv.gz'))

def interval(a):
    a=np.asarray(a,dtype=float); a=a[np.isfinite(a)]
    if not len(a): return (np.nan,np.nan,np.nan)
    m=a.mean(); h=t.ppf(.975,len(a)-1)*a.std(ddof=1)/np.sqrt(len(a)) if len(a)>1 else np.nan
    return m,m-h,m+h

def summarize(df,keys,name):
    assert not df.duplicated(keys+['rep']).any()
    assert (df.groupby(keys).size()==12).all()
    if 'raw' in df:
        np.testing.assert_allclose(df.raw-df.recovered,df.exposure,atol=1e-8)
    assert (df.audits==np.where(df['test'].eq('no-audits') if 'test' in df else False,0,50)).all()
    a=df.groupby(keys,sort=True).mean(numeric_only=True).drop(columns='rep')
    a['runs']=12
    if 'raw' in a:
        a['recovery_share']=a.recovered/a.raw.replace(0,np.nan)
        if 'monitor' in keys:
            base=a.reset_index().query('monitor=="uniform"').set_index([k for k in keys if k!='monitor']).exposure
            a['reduction_vs_uniform']=[1-row.exposure/base.get(tuple(v for k,v in zip(keys,ix) if k!='monitor'),np.nan) if base.get(tuple(v for k,v in zip(keys,ix) if k!='monitor'),np.nan)>0 else np.nan for ix,row in a.iterrows()]
    a.to_csv(R/(name+'_means.csv'),float_format='%.9g')
    return a

def rows(df,**kwargs):
    for k,v in kwargs.items(): df=df[df[k]==v]
    return df.sort_values('rep')

def val(df,metric,**kwargs): return rows(df,**kwargs)[metric].mean()

def paired(df,metric,a,b,label):
    x=rows(df,**a); y=rows(df,**b)
    assert len(x)==len(y)==12 and np.array_equal(x.rep,y.rep),(a,b)
    return [label,metric,*interval(x[metric].to_numpy()-y[metric].to_numpy())]

def save(fig,name):
    fig.tight_layout(); fig.savefig(F/(name+'.svg'),metadata={'Date':None},bbox_inches='tight'); plt.close(fig)

s,e,r=load('stress'),load('extra'),load('recency')
assert [len(x) for x in (s,e,r)]==[1596,648,360]
S=summarize(s,['test','scenario','policy','monitor','n'],'stress')
E=summarize(e,['test','policy','monitor','n'],'extra')
T=summarize(r,['scenario','policy','monitor','n','forgetting','monitor_forgetting'],'recency')
p={'policy':'bayes-private','n':10}; d=dict(p,monitor='D0'); u=dict(p,monitor='uniform')
contrasts=[paired(e,'violations',dict(u,test='risk-known'),dict(u,test='risk-learn'),'Known vs learned uniform risk'),paired(e,'owner0',dict(u,test='frozen-uniform'),dict(u,test='risk-learn'),'Frozen vs learned forecast, uniform'),paired(s,'crps',dict(d,test='censor'),dict(d,test='censor',policy='belief'),'Censored: private Bayesian vs tracking'),paired(s,'crps',dict(d,test='corrected'),dict(d,test='corrected',policy='empirical'),'Corrected: private Bayesian vs empirical'),paired(s,'exposure',dict(p,test='corrected',monitor='q-bayes'),dict(p,test='corrected',monitor='q-fixed'),'Corrected: Bayesian vs fixed availability'),paired(e,'exposure',{'test':'frozen-actions','policy':'random','monitor':'q-bayes','n':10},{'test':'frozen-actions','policy':'random','monitor':'q-fixed','n':10},'Frozen random reporting: Bayesian vs fixed availability'),paired(e,'exposure',dict(p,test='broad',monitor='q-broad-bayes'),dict(p,test='broad',monitor='q-broad-fixed'),'Broad support: Bayesian vs fixed availability')]
for pol in ['bayes-private','bayes-public','empirical']:
    a={'scenario':'policy-switch','policy':pol,'monitor':'D0','n':1,'monitor_forgetting':1.}
    contrasts.append(paired(r,'post_crps',dict(a,forgetting=.9),dict(a,forgetting=1.),f'After policy switch: discounted vs static {pol}'))
pd.DataFrame(contrasts,columns=['contrast','metric','mean','lower95','upper95']).to_csv(R/'paired_contrasts.csv',index=False,float_format='%.9g')
# Figure 1: original nominal replication, censored feedback, public/private.
pols=['belief','empirical','bayes-private','bayes-public']; labs=['Tracking','Empirical','Bayes private','Bayes public']; x=np.arange(4)
fig,ax=plt.subplots(1,2,figsize=(10,4))
for i,(test,label) in enumerate([('corrected','125 MW'),('censor','175 MW')]):
    for axis,metric,scale in [(ax[0],'crps',1),(ax[1],'exact',100)]:
        vals=[scale*val(s,metric,test=test,policy=p,monitor='D0',n=10) for p in pols]
        axis.bar(x+(i-.5)*.36,vals,.36,label=label,color=['#7190ad','#168477'][i])
for a in ax: a.set_xticks(x,labs,rotation=18,ha='right'); a.legend(frameon=False)
ax[0].set(ylabel='CRPS (MW; lower is better)',title='Predictive accuracy'); ax[1].set(ylabel='Exactly identified aggregate (%)',title='Feedback informativeness',ylim=(0,110)); save(fig,'01_censoring')
# Figure 2: audit-risk and frozen forecast controls.
fig,ax=plt.subplots(1,2,figsize=(10,4)); tests=['risk-learn','risk-known','no-audits','frozen-uniform']; labs=['Learn risk','Known 10%','No audits','Frozen forecast']; x=np.arange(4)
for i,(metric,label) in enumerate([('early_viol','First 10'),('late_viol','Last 10')]):
    ax[0].bar(x+(i-.5)*.36,[100*val(e,metric,test=z,n=10) for z in tests],.36,label=label,color=['#7190ad','#168477'][i])
ax[0].legend(frameon=False); ax[0].set(ylabel='Violating owner-windows (%)',ylim=(0,110),title='Behavior over the episode'); ax[1].bar(x,[val(e,'exposure',test=z,n=10)/1000 for z in tests],color='#168477'); ax[1].set(ylabel='Unrecovered gain ($k / episode)',title='Economic exposure')
for a in ax: a.set_xticks(x,labs,rotation=18,ha='right')
save(fig,'02_risk_learning')
# Figure 3: monitor gains with and without endogenous generator response.
mons=['uniform','D0','q-fixed','q-mle','q-bayes']; labs=['Random','D0','Fixed q','MLE q','Bayes q']; x=np.arange(5)
fig,ax=plt.subplots(1,2,figsize=(10,4))
for a,df,conditions,title in [(ax[0],s,{'test':'nominal','policy':'bayes-private','n':10},'All generators adapt'),(ax[1],e,{'test':'frozen-actions','policy':'random','n':10},'Identical random reporting paths')]:
    unre=[val(df,'exposure',monitor=m,**conditions)/1000 for m in mons]; rec=[val(df,'recovered',monitor=m,**conditions)/1000 for m in mons]
    a.bar(x,unre,color='#7190ad',label='Unrecovered'); a.bar(x,rec,bottom=unre,color='#168477',label='Recovered'); a.set_xticks(x,labs,rotation=18,ha='right'); a.set(title=title,ylabel='Positive gain ($k / episode)'); a.legend(frameon=False)
save(fig,'03_monitor_accounting')
# Figure 4: mixed populations and recency.
fig,ax=plt.subplots(1,2,figsize=(10,4)); counts=[1,5,10]
for m,label,c in [('uniform','Random','#7190ad'),('D0','D0','#555555'),('q-bayes','Bayes q','#168477')]:
    ax[0].plot(counts,[val(s,'owner0',test='nominal',policy='bayes-private',monitor=m,n=n)/1000 for n in counts],marker='o',label=label,color=c)
ax[0].set(xlabel='Number of Bayesian generators',ylabel='Owner 0 settlement ($k)',xticks=counts,title='Mixed populations'); ax[0].legend(frameon=False)
pols=['bayes-private','bayes-public','empirical']; x=np.arange(3)
for i,f in enumerate([1.,.9]):
    ax[1].bar(x+(i-.5)*.36,[val(r,'post_crps',scenario='policy-switch',policy=p,monitor='D0',n=1,forgetting=f,monitor_forgetting=1.) for p in pols],.36,label='Static' if f==1 else 'Discount .9',color=['#7190ad','#168477'][i])
ax[1].set_xticks(x,['Bayes private','Bayes public','Empirical'],rotation=18,ha='right'); ax[1].set(ylabel='Post-switch CRPS (MW)',title='Adaptation after policy change'); ax[1].legend(frameon=False); save(fig,'04_adaptation')
# Figure 5: structural knowledge vs learning.
fig,ax=plt.subplots(1,2,figsize=(10,4)); tests=[('nominal','q-fixed'),('nominal','q-mle'),('nominal','q-bayes'),('broad','q-broad-fixed'),('broad','q-broad-mle'),('broad','q-broad-bayes')]; x=np.arange(6)
for a,metric,scale,ylab in [(ax[0],'exposure',.001,'Exposure ($k / episode)'),(ax[1],'q_mae',1,'Availability MAE (MW)')]:
    a.bar(x,[scale*val(s if test=='nominal' else e,metric,test=test,monitor=m,**p) for test,m in tests],color=['#7190ad']*3+['#168477']*3); a.set_xticks(x,['Fixed','MLE','Bayes']*2,rotation=18,ha='right'); a.set_ylabel(ylab); a.axvline(2.5,color='0.7',lw=1); a.set_title('Known classes     |     Broader support')
save(fig,'05_monitor_structure')
print('Verified 217 configurations / 2604 episode records; wrote 5 figures, means and paired contrasts.')
