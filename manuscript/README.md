# Generator–monitor manuscript

The main text uses a running wind-generator example and a co-located battery extension. It states the principal results in accessible language; the original formal model, statements, proofs, numerical protocol, sequential audit game and notation are retained in `appendix.tex`. References remain in `main.tex`.

## Build

From the repository root:

```sh
cd manuscript
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

No external graphics are required. The commented FIGURE SLOT markers in the main text identify where to insert your own simulation-produced gnuplot PDFs. No generated figures, PDFs or LaTeX build products are tracked here.

## Reproduce the numerical benchmark

From the repository root, with the existing NumPy/SciPy environment:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python manuscript/benchmark.py --seed 20261207 --draws 20000
```

This writes annotated whitespace-delimited datasets and summary.json to manuscript/results/ (ignored by Git); use --output-dir to retain other runs. The code is the same canonical benchmark used to calculate the values in the manuscript. It is separate from numbered experiments 01–54 and the unmerged operational extension (55); it does not replace those experiments or change experiments.toml. No plotting package is used.

| Dataset | Intended gnuplot figure slot |
|---|---|
| 01-weights.dat | fig:sim-weights |
| 02-geometry.dat | fig:sim-geometry |
| 03-power.dat, 03-dimension.dat, 03-noise.dat | fig:sim-monitor |
| 04-weights.dat | fig:sim-misspec |
| 05-fines.dat, 05-response.dat, 05-utility.dat | fig:sim-enforcement |
| 06-masking.dat | fig:sim-masking |
| 07-trajectory.dat, 07-meter.dat | fig:sim-hybrid |

The benchmark uses a full 168-hour statistical window, AR(1) reference noise, and a separate 24-hour terminal-neutral hybrid case. It evaluates realized-law worst-case bounds and the complete-information scalar enforcement benchmark. The private-covariance extension is analytical, not a simulated Bayesian game. A dedicated manuscript CI workflow checks the source build and runs the canonical benchmark; the existing experiment CI is unchanged.
