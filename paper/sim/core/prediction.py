"""Fixed reports, common draws and private information controls (93)."""
from functools import lru_cache
import numpy as np
from scipy.special import logsumexp
from .owners import N, THETA, GRID, model, BASE, ACTIONS, feedback_mask

@lru_cache(None)
def models():
    private = np.array([[model(i,h) for h in (0,1)] for i in range(N)])
    public = np.zeros((N,N,len(THETA),len(GRID)))
    for i in range(N):
        for j,(down,up) in enumerate(THETA):
            dist = np.array([1.])
            for _ in range(N-1):
                dist = np.convolve(dist,[down,1-down-up,up])
            for h in range(N):
                start = (BASE.sum()-BASE[i])//5+h-(N-1)
                public[i,h,j,start:start+len(dist)] = dist
    return private, private.mean(axis=1), public


class Predictor:
    def __init__(self, method, runs):
        self.method = method
        self.b = np.full((runs,N,2,len(GRID)),1/len(GRID))
        self.count = self.b.copy()
        self.logpost = np.full((runs,N,2,len(THETA)),-np.log(len(THETA)))

    def predict(self, high):
        private, unconditional, public = models()
        if self.method in ('bayes','prior'):
            self.laws=private; self.group=high
        elif self.method == 'unconditioned':
            self.laws=unconditional[:,None]; self.group=np.zeros_like(high)
        elif self.method == 'public':
            self.laws=public; self.group=high.sum(axis=1,keepdims=True)-high
        else:
            return self.b
        posterior=np.exp(self.logpost)
        for i in range(N):
            for h in range(self.laws.shape[1]):
                active=self.group[:,i]==h
                self.b[:,i][active]=posterior[:,i][active]@self.laws[i,h]
        return self.b

    def update(self, mask):
        if self.method in ('prior','frozen'):
            return
        if self.method in ('track','empirical'):
            mass = (.98*self.b+.02/len(GRID) if self.method=='track' else self.b)*mask
            mass /= mass.sum(axis=-1,keepdims=True)
            if self.method == 'track':
                self.b = np.where(mask.all(axis=-1,keepdims=True),self.b,mass)
            else:
                self.count += mass*(~mask.all(axis=-1,keepdims=True))
                self.b = self.count/self.count.sum(axis=-1,keepdims=True)
        else:
            likelihood=np.empty_like(self.logpost)
            for i in range(N):
                for h in range(self.laws.shape[1]):
                    active=self.group[:,i]==h
                    likelihood[:,i][active]=mask[:,i][active]@self.laws[i,h].T
            with np.errstate(divide='ignore'):
                self.logpost += np.log(likelihood)
            norm = logsumexp(self.logpost,axis=-1,keepdims=True)
            if not np.isfinite(norm).all():
                raise ValueError('feedback outside model support')
            self.logpost -= norm



def forecast(runs, seed, horizon, capacity, method):
    cap, exp = [np.random.default_rng(s) for s in np.random.SeedSequence(seed).spawn(2)]
    predictor = Predictor(method, runs)
    path = []
    for _ in range(horizon):
        weather = cap.random((runs, 1, 2))
        high = (cap.random((runs, N, 2)) < .25 + .5*weather).astype(int)
        q = BASE[None, :, None] + 5*high
        belief = predictor.predict(high)
        chosen = exp.integers(len(ACTIONS), size=(runs, N))
        exp.random((runs, N))  # consume the unused exploration draw as in 93
        report = q + ACTIONS[chosen]
        total = report.sum(axis=1, keepdims=True)
        rival = total - report
        award = np.minimum(report, capacity*report/total)
        mask, exact = feedback_mask(report, award, capacity)
        crps = 5*((belief.cumsum(axis=-1) - (GRID >= rival[..., None]))**2).sum(axis=-1)
        path.append(np.stack([crps.mean((1, 2)), (~exact).mean((1, 2))], axis=-1))
        predictor.update(mask)
    return np.stack(path, axis=1)
