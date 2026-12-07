"""Finite-grid one-period wind and storage model; all quantities are synthetic."""
from dataclasses import dataclass
import numpy as np

@dataclass(frozen=True)
class Plant:
    wind: float = 10.0
    line: float = 10.0
    power: float = 5.0
    energy: float = 5.0
    duration: float = 1.0
    efficiency: float = 1.0
    step: float = 0.5

    def capacity(self, generation):
        return max(0., min(self.power, self.efficiency*self.energy/self.duration,
                           self.line-generation))

    def generation_grid(self):
        return np.arange(0., min(self.wind, self.line) + self.step/2, self.step)

    def awards(self):
        return np.arange(0., self.power + self.step/2, self.step)


def optimize(plant, price, reserve_price, charge=0., fixed_award=None,
             require_compliance=False):
    """Enumerate feasible export and awards; shortage is not a physical output.

    Exports are baseline wind only; battery baseline is zero. The resource can
    provide reserve only within all three physical bounds. The action grid is
    an approximation and does not model intertemporal charging or recourse.
    Ties prefer less shortage and then smaller awards.
    """
    awards = plant.awards() if fixed_award is None else [float(fixed_award)]
    candidates = []
    for generation in plant.generation_grid():
        cap = plant.capacity(generation)
        for award in awards:
            short = max(0., award-cap)
            if require_compliance and short > 1e-9:
                continue
            profit = price*generation + reserve_price*award - charge*short
            candidates.append((profit, -short, -award, generation, award, cap))
    if not candidates:
        return None
    profit, minus_short, _, gen, award, cap = max(candidates)
    return dict(profit=profit, generation=gen, award=award,
                capacity=cap, shortage=-minus_short)


def shared_control(headroom, maximum, margin, payment, charge, wind_share, transfer=0.):
    """Wind controls curtailment; storage chooses an offer on a finite grid.

    Wind honors an offer if its compensation and deficiency liability cover the
    forgone wind margin; ties honor. Battery pays the complementary charge and
    transfer for curtailed wind. Ties choose the smallest award.
    """
    choices = []
    for award in np.linspace(0., maximum, 101):
        curtailed = max(0., award-headroom)
        honor = transfer + wind_share*charge >= margin
        shortage = 0. if honor else curtailed
        storage_profit = payment*award - transfer*(curtailed if honor else 0.) \
                         - (1.-wind_share)*charge*shortage
        choices.append((storage_profit, -award, shortage, float(honor), curtailed))
    profit, negaward, short, honor, curtail = max(choices)
    return -negaward, short, profit, honor, curtail
