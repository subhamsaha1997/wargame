# ACM e-Energy working draft

Open `main.pdf` for the anonymous review preview. The source is `main.tex`, with one input per section under `section/` and BibTeX entries in `references.bib`. The draft states five theorems and two propositions without proofs. It connects payoff identification from truthful awards to the audit capacity needed for deterrence and the behavior of learning generators. Detailed statistical test design remains outside this draft.

## Build

Run `make` here with TeX Live, latexmk, BibTeX, the ACM acmart class and ACM-Reference-Format bibliography style, and the ACM font packages installed. The checked-in preview was compiled with acmart 2.22 and a Latin Modern fallback. Pagination may change with the ACM fonts. Check the venue's current review options, metadata and bibliography before submission. This draft has no assigned DOI, ISBN or publication rights.

The three original manuscript figures use experiments 104, 106, 108, 109 and 111. The plot command also rebuilds five earlier benchmark figures. Experiments 105, 107, 110 and 112 supply further examples, comparisons and validation. To refresh the figures with the reference data, run these commands from this directory.

```sh
python ../sim/gb/market_plots.py
python ../sim/plot.py --results ../sim/results/paper --output-dir figures
make
```

The manuscript's numerical text and tables describe the reference configuration. If the settings change, check the estimates and intervals against the new DAT files before replacing figures. For provenance and experimental settings see [the simulation guide](../sim/README.md). The historical replay uses one fixed operating path and simulated strategic actions. The compensation rates are hypothetical. The verified benchmark assumes a separate capability measurement at no cost.

The British section uses [experiments 113–126](../sim/gb/README.md). Its figure reads the archived aggregate results. Actual notifications, bids, metering and accepted reductions support retrospective tests. Counterfactual reporting and inspections remain simulated. The draft uses relative paths within the paper directory. Keep draft and sim together when building.
