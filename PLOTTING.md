# Plotting the simulation data

The `simulation/plots/` directory contains one gnuplot script per simulation.
All scripts use the Lua–TikZ standalone terminal and write TeX to standard output.
The Makefile calls your fish function `gnuplot2luapdf` for each script. All plot PDFs go to `results/figures/` (report composites to `results/figures/report/`).

## Prerequisites

Install fish, gnuplot with the Lua–TikZ terminal and its LaTeX support files, latexmk, and LuaLaTeX.
Ensure that fish can autoload your function in a noninteractive shell.
If the function is currently defined in an interactive fish session, save it once:

```fish
funcsave gnuplot2luapdf
fish -c 'functions -q gnuplot2luapdf; and echo "function available"'
```

Your function creates fixed names such as `temp.tex` and deletes `temp*`.
The Makefile invokes it inside a fresh temporary directory, then moves only the resulting PDF into the figures directory.
This prevents parallel runs from sharing temporary names or deleting project files.
The Makefile runs the plot recipes sequentially.

## Make figures

After generating datasets, from the project root. `make` requires data for every plot, including 29–47, 48–54 and 56–62; use individual targets if you have only some datasets:

```sh
make list
make
```

For each experiment, the Makefile accepts either its ordinary filename, such as `results/03-evasion-frontier.dat`, or a Slurm output such as `results/03-evasion-frontier-12345.dat`.
If more than one matching file exists, the Makefile stops and asks you to choose rather than silently selecting a run.
Select a specific run for one figure:

```sh
make results/figures/03-evasion-frontier.pdf \
  DATA-03-evasion-frontier=results/03-evasion-frontier-12345.dat
```

For `make` with many ambiguous datasets, supply a `DATA-<script-name>` assignment for each one.
Use `DATA_DIR=/path/to/data` to search elsewhere or `FIGURE_DIR=/path/to/figures` to change the PDF directory.
Plots are rebuilt when requested so that the choice of a job-ID dataset is checked every time.
No simulation is run by the Makefile.

For a single script without make, from the project root in fish:

```fish
set -gx DATAFILE results/03-evasion-frontier-12345.dat
gnuplot2luapdf simulation/plots/03-evasion-frontier.gp results/figures/frontier.pdf
set -e DATAFILE
```

The scripts default to the non-Slurm `results/<script-name>.dat` when `DATAFILE` is not set.
For the trajectory plot, the first 72 hours of Monte Carlo run 1 are shown by default; edit the x range to show the full month.
In the frontier plots, the vertical dotted line marks the gain at the target alarm probability along the simulated direction.
Error bars show one standard error across independent monthly replications.
The budget plot represents the fixed-policy illustration, not the Appendix C equilibrium.
The cone-comparison plot evaluates both tests at the same feasible deviation; the data also record the infeasible unrestricted reference direction.


## Plots for experiments 16–28

The new plots use the same `make` workflow as 01–15. For example, to use a particular Slurm output:

```sh
make results/figures/16-compliance-opportunity.pdf \
  DATA-16-compliance-opportunity=results/16-compliance-opportunity-32141529.dat
```

To build plots 16–28 from one job-ID-suffixed file per experiment, even when the repository's default data files are present, run this in Bash from the project root:

```bash
for number in {16..28}; do
  matches=(results/"$number"-*-[0-9]*.dat)
  if [ "${#matches[@]}" -ne 1 ] || [ ! -f "${matches[0]}" ]; then
    printf 'Expected one Slurm data file for experiment %s; select it explicitly.\n' "$number" >&2
    continue
  fi
  data=${matches[0]}
  base=${data##*/}
  stem=${base%-*}
  make "results/figures/$stem.pdf" "DATA-$stem=$data" || break
done
```

If an experiment has more than one Slurm output, the loop skips it; select the desired file with the single-figure command above. The output name has no job ID, so making the same plot again replaces its earlier PDF.

The plot for 19 selects wind margin 3 and charge 6, comparing compensation of 0 and 3. The plot for 20 compares state of charge 1 and 5 MWh. The plot for 22 compares line capacities 15 and 20 MW, and 25 selects 12 remaining windows. These are specific slices of the annotated data, not all of the rows. For 21, symbols are offset horizontally within each case so coincident values remain visible. Plot 27 uses its left axis for gain and right axis for probabilities. In plot 28, price cases are shown as points because their rows are interleaved.

All of these are synthetic examples; 16–20 and 27–28 use the one-period plant model. Plot 24 is based on a finite-grid optimization with a numerical residual check, and 25 compares fixed policies rather than solving the full monitor policy problem. See `docs/claims.md` for the model boundaries.


## Historical-input plots 29–35

Prepare and run the historical experiments first; their data are not included in this repository. Use the same `make` workflow and select a job-ID file explicitly when needed. Plot 29 compares paired net settlements, 30–32 visualize simulated reporting and monitoring, and 33–35 show the upstream dispatch and information comparisons. See `docs/historical.md` for the assumptions and input provenance.


## Generator–monitor plots 36–47

Prepare upstream data and run the corresponding experiments first. Figure 36 shows one SOC trajectory and simulated report/monitor events. Figures 37–45 cover payoff sensitivity, screens, strategic responses, budgets, masking, learning, robustness and policy choice. Figure 46 illustrates a terminal-neutral affine masking example; Figure 47 compares the cone-constrained frontier under synthetic negative correlation. The physical and informational assumptions differ across experiments; see `docs/generator-monitor.md`.

The revised labels use the manuscript's true weights `c`, predictable weights `c_hat`, residual-screen rejection probability and evasion terminology. Figures 38 and 40 show finite-grid values, not continuous linear-gain theorem values; Figure 40 also shows a distinct best-response utility. Figure 45 adds a monitor-objective panel so policies can be compared even when their selected probabilities coincide. Its plotted slice uses daily budget 3; the objective is the assumed gross reporting gain plus audit cost. Figure 36 is an SOC example rather than the manuscript's availability game.

Existing 36–47 `.dat` files retain their original column positions and can be replotted without rerunning the simulations. To inspect the maximizing deviations and independent holdout power added to 38 and 40, regenerate those datasets; their new fields are appended after the original columns.

## Supplementary plots 48–54

These seven Lua–TikZ plots use the same Makefile and DATAFILE convention.
Experiments 48–52 each produce a multi-panel supplementary figure; 53–54 are supplementary
figures. Each .dat contains annotated numeric blocks separated by two blank
lines; plot scripts select them via gnuplot index. No Matplotlib or plotting
on compute nodes is needed. For example:

```sh
make results/figures/50-predictable-weight-comparison.pdf \
  DATA-50-predictable-weight-comparison=results/50-predictable-weight-comparison-12345.dat
```

See docs/manuscript-numerical.md for the block map and modeling scope.
The uncertainty bars in 48–54, where present, are pointwise 1.96 Bernoulli
standard errors of raw-noise Monte Carlo estimates, not monthly replications.

## Canonical manuscript plots 56–62

Run only the manuscript simulations locally with
`python simulation/run-all.py --paper-only --paper-runs 20000`, or submit the
seven canonical jobs in experiments.toml via slurm-tui. Each produces
one indexed .dat file. Then use:

```sh
make paper
make paper PLOTTER=tools/gnuplot2luapdf.sh
make results/figures/58-canonical-monitor-comparison.pdf FIGURE_DIR=results/figures \
  DATA-58-canonical-monitor-comparison=results/58-canonical-monitor-comparison-12345.dat
```

The second command is an optional POSIX plotter that does not require your
fish function; both use gnuplot's Lua-TikZ terminal and LuaLaTeX. Use the
first command if you prefer your existing workflow. The Makefile refuses
ambiguous run selections. The seven PDFs correspond to the active figure environments in the manuscript.
Run `make manuscript` after plotting: LaTeX reads the exact filenames in
`results/figures/` only. If you generated PDFs in a separate directory, use `make paper-copy FIGURE_DIR=path/to/figures PAPER_FIGURE_DIR=results/figures` to copy canonical figures unchanged.
Track the final figure PDFs together with the manuscript source (use `git add -f` for new ignored PDFs).
Missing files are marked pending in source-only builds. No replacement
graphics are generated.
`make supplementary` builds only the older 48–54 figures.

## Multi-generator figures (64–70)

Use `make multi-generator` to build all seven new Lua–TikZ PDFs into `results/figures/`, or individual existing Makefile targets with explicit `DATA-<stem>` paths. These figures use the same job-ID selection rule as the earlier plots. The `.dat` baseline files are checked in; per-run JSON sidecars are not needed for plotting. The separate legacy `simulation/multi-generator/*.gp` plots remain optional.
