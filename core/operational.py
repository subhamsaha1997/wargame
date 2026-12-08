"""Synthetic fixed-mode, daily-neutral generator-storage reporting benchmark."""
from pathlib import Path
import numpy as np
import scipy
from scipy.optimize import linprog
from scipy.sparse import diags, hstack
from scipy.stats import chi2, ncx2

ETA_C, ETA_D, ENERGY, POWER, INITIAL, LINE = .9, .9, 30., 3., 12., 40.
ALPHA = .05
MODELS = ('aggregate', 'terminal SOC', 'full SOC', 'components')


def validate(horizon, window, runs, draws, seed, sigma):
    if horizon < 24 or horizon % 24 or window < 1 or horizon % window:
        raise ValueError('horizon must be a positive multiple of 24; window must divide horizon')
    if runs < 2 or draws < 1 or seed < 0 or not np.isfinite(sigma) or sigma <= 0:
        raise ValueError('runs >= 2, draws >= 1, seed >= 0 and finite sigma > 0 required')


def scenario(horizon, rng):
    """Pre-scheduled modes; nominal and alternative use identical mode limits."""
    t = np.arange(horizon)
    hour = t % 24
    days = horizon // 24
    # Independent day effects plus hourly innovations; synthetic, not calibrated.
    wind = np.clip(20 + 6*np.sin(2*np.pi*(hour+2)/24)
                   + np.repeat(rng.uniform(-4, 4, days), 24)
                   + rng.uniform(-3, 3, horizon), 8, 32)
    rivals = np.clip(19 + 5*np.cos(2*np.pi*(hour+3)/24)
                     + np.repeat(rng.uniform(-3, 3, days), 24)
                     + rng.uniform(-2, 2, horizon), 8, 30)
    price = (35 + 28*np.sin(2*np.pi*(hour-9)/24)
             + np.repeat(rng.uniform(-15, 15, days), 24)
             + rng.uniform(-8, 8, horizon))
    headroom = LINE-rivals
    b = np.zeros(horizon)
    mode = np.zeros(horizon, dtype=int)
    for day in range(days):
        start = day*24
        ch = rng.uniform(1., 2.5, 6)
        dis = rng.uniform(.8, 1.2, 6)
        dis *= ETA_C*ETA_D*ch.sum()/dis.sum()
        b[start:start+6] = -ch
        b[start+12:start+18] = dis
        mode[start:start+6] = -1
        mode[start+12:start+18] = 1
    g = np.minimum(wind, headroom-b)
    # Fixed component credit difference: generator receives 0.15 price more
    # per MW than storage, so the report gain is exactly weight @ h.
    weight = .15*price
    coefficient = np.where(mode == -1, ETA_C, 1/ETA_D)
    soc = INITIAL-np.cumsum(coefficient*b)
    return dict(t=t, wind=wind, rivals=rivals, price=price, headroom=headroom,
                mode=mode, g=g, b=b, soc=soc, weight=weight, coefficient=coefficient)


def optimize(s, weight=None):
    """Sparse LP: h shifts generator report by +h, battery report by -h.

    Variables are h and end-of-hour SOC deviation z; z[t]-z[t-1]=a[t]*h[t].
    Mode, daily terminal SOC and net export are held fixed. No physical delivery
    or market redispatch is inferred from feasibility of the alternative schedule.
    """
    g,b,mode,soc,a = (s[k] for k in ('g','b','mode','soc','coefficient'))
    n = len(g)
    blo = np.where(mode == -1, -POWER, 0.)
    bhi = np.where(mode == 1, POWER, 0.)
    lower = np.maximum(-g,b-bhi)
    upper = np.minimum(s['wind']-g,b-blo)
    delta = diags([np.ones(n), -np.ones(n-1)], [0,-1], shape=(n,n), format='csr')
    dynamics = hstack([-diags(a), delta], format='csr')
    # Zero bounds at each daily terminal automatically impose daily neutrality.
    zl,zu = -soc.copy(), ENERGY-soc.copy()
    zl[23::24] = zu[23::24] = 0.
    w = s['weight'] if weight is None else np.asarray(weight)
    opt = linprog(np.r_[-w,np.zeros(n)], A_eq=dynamics, b_eq=np.zeros(n),
                  bounds=list(zip(np.r_[lower,zl],np.r_[upper,zu])), method='highs')
    if not opt.success:
        raise RuntimeError(opt.message)
    h,z = opt.x[:n],opt.x[n:]
    return h,z


def shifts(h,z):
    """Mean observation changes in a window; terminal SOC is end-level only."""
    return (np.zeros(len(h)), np.r_[np.zeros(len(h)),z[-1]],
            np.r_[np.zeros(len(h)),z], np.r_[h,-h])


def power(shift, sigma, draws, rng):
    d = len(shift)
    cutoff = chi2.isf(ALPHA,d)
    mean = shift/sigma
    exact = ncx2.sf(cutoff,d,float(mean@mean))
    noise = rng.standard_normal((draws,d))
    alt = np.count_nonzero(np.sum((noise+mean)**2,axis=1)>cutoff)
    null = np.count_nonzero(np.sum(noise**2,axis=1)>cutoff)
    return exact,alt/draws,null/draws


def summarize(values):
    a = np.asarray(values,float)
    return a.mean(axis=0), a.std(axis=0,ddof=1)/np.sqrt(len(a))


def collect(horizon=168, window=4, runs=100, draws=100, seed=20261207, sigma=1.):
    validate(horizon,window,runs,draws,seed,sigma)
    nwin = horizon//window
    trajectory, windows, replicas = [], [], []
    for rep in range(runs):
        s = scenario(horizon,np.random.default_rng(np.random.SeedSequence([seed,55,rep,0])))
        h,z = optimize(s)
        g,b,soc = s['g'],s['b'],s['soc']
        alt_soc = soc+z
        gain = s['weight']*h
        if rep == 0:
            trajectory = list(zip(s['t']+1,s['wind'],s['rivals'],s['price'],s['headroom'],s['mode'],
                                  g,b,g+h,b-h,g+b,h,soc,alt_soc,gain,np.cumsum(gain)))
        rng = np.random.default_rng(np.random.SeedSequence([seed,55,rep,1]))
        results = np.empty((nwin,len(MODELS),3))
        for j in range(nwin):
            sl = slice(j*window,(j+1)*window)
            for k,shift in enumerate(shifts(h[sl],z[sl])):
                results[j,k] = power(shift,sigma,draws,rng)
                if rep == 0:
                    windows.append((j+1,(j+1)*window,k,float(gain[sl].sum()),*results[j,k],float(z[sl][-1])))
        replicas.append((rep+1,float(gain.sum()),float(np.max(np.abs(z))),*results.mean(axis=0).ravel()))
    arr = np.asarray(replicas)
    means,se = summarize(arr[:,3:].reshape(runs,len(MODELS),3))
    gm,gs = summarize(arr[:,1])
    return [
        ('trajectory','hour wind rivals price headroom mode g_nom b_nom g_claim b_claim aggregate h soc_nom soc_claim gain cumulative_gain',trajectory),
        ('first-replication-windows','window end_hour model gain power power_mc null_mc terminal_soc_delta',windows),
        ('replications','rep gain max_abs_soc_delta '+' '.join(f'm{k}_{v}' for k in range(len(MODELS)) for v in ('power','power_mc','null_mc')),replicas),
        ('summary','model power power_se power_mc power_mc_se null_mc null_mc_se mean_gain gain_se runs windows draws',[(k,means[k,0],se[k,0],means[k,1],se[k,1],means[k,2],se[k,2],gm,gs,runs,nwin,draws) for k in range(len(MODELS))]),
    ]


def save(path, horizon=168, window=4, runs=100, draws=100, seed=20261207, sigma=1.):
    blocks = collect(horizon,window,runs,draws,seed,sigma)
    path = Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8') as f:
        f.write(f'# 55-operational-storage-masking.py numpy={np.__version__} scipy={scipy.__version__}\n')
        f.write(f'# synthetic H={horizon} T={window} runs={runs} draws-per-window-model={draws} seed={seed} sigma={sigma} alpha={ALPHA}\n')
        f.write(f'# SOC initial={INITIAL} energy={ENERGY} charge/discharge power={POWER} eta_c={ETA_C} eta_d={ETA_D} shared line={LINE}\n')
        f.write('# mode=-1 charge, 0 idle, 1 discharge; b>0 discharge; h=g_claim-g_nom; net export unchanged; daily SOC equality.\n')
        f.write('# linear gain=0.15*synthetic-price*h; offline aggregate-null maximizer, not optimized against SOC/component screens.\n')
        f.write('# models 0 aggregate, 1 aggregate+end SOC, 2 aggregate+full SOC, 3 component-resolved; independent Gaussian noise per channel.\n')
        f.write('# summary averages window power within each trajectory, then across independent trajectories; SE across trajectories.\n')
        for i,(name,cols,rows) in enumerate(blocks):
            if i: f.write('\n\n')
            f.write(f'# block {i}: {name}\n')
            for j,col in enumerate(cols.split(),1): f.write(f'# column {j}: {col}\n')
            for row in rows: f.write(' '.join(f'{x:.12g}' for x in row)+'\n')
    return path
