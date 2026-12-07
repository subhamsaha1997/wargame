# Plotting the simulation data

The `plots/` directory contains one gnuplot script per simulation.
All scripts use the Lua–TikZ standalone terminal and write TeX to standard output.
The Makefile calls your fish function `gnuplot2luapdf` for each script and writes PDFs to `results/figures/`.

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

After generating datasets, from the project root:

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
gnuplot2luapdf plots/03-evasion-frontier.gp results/figures/frontier.pdf
set -e DATAFILE
```

The scripts default to the non-Slurm `results/<script-name>.dat` when `DATAFILE` is not set.
For the trajectory plot, the first 72 hours of Monte Carlo run 1 are shown by default; edit the x range to show the full month.
In the frontier plots, the vertical dotted line marks the gain at the target alarm probability along the simulated direction.
Error bars show one standard error across independent monthly replications.
The budget plot represents the fixed-policy illustration, not the Appendix C equilibrium.
The cone-comparison plot evaluates both tests at the same feasible deviation; the data also record the infeasible unrestricted reference direction.
