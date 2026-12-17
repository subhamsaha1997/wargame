import numpy as np

N = 10
A = ((0,0),(5,0),(0,5),(5,5),(-5,0),(0,-5),(-5,-5),(5,-5),(-5,5))
ACTIONS = np.array(A)
BASE = 10 + 5*(np.arange(N)%3)
M = (50,-15)
F = 1200


def capabilities(rng, runs):
    weather = rng.random((runs, 1, 2))
    return BASE[None, :, None] + 5*(rng.random((runs, N, 2)) < .25 + .5*weather)
