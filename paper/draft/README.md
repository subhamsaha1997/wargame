# ACM e-Energy working draft

Open `main.pdf` for the anonymous review preview. The source is `main.tex`, with one input per section under `section/` and BibTeX entries in `references.bib`. Each of the five theorems and two propositions is followed by its proof. The identification and compensation arguments are in [learnability.tex](section/learnability.tex). The learning bound and quota construction are in [deterrence.tex](section/deterrence.tex). It connects payoff identification from truthful awards to the audit capacity needed for deterrence and the behavior of learning generators. Detailed statistical test design remains outside this draft.

## Build

Run `make` here with TeX Live, latexmk, BibTeX, the ACM acmart class and ACM-Reference-Format bibliography style, and the ACM font packages installed. The checked-in preview was compiled with acmart 2.22 and a Latin Modern fallback. Pagination may change with the ACM fonts. Check the venue's current review options, metadata and bibliography before submission. This draft has no assigned DOI, ISBN or publication rights.

## Rebuilding the manuscript figures

The four vector figures use the same gnuplot Lua/TikZ conventions as the course report. The compiled PDFs are in `figures/`, so ordinary manuscript builds only need the draft directory. To refresh the figures from the archived DAT files, keep `sim/` alongside `draft/` and run the following commands here.

```sh
make figures
make
```

Figure generation requires Python 3, gnuplot with the Lua TikZ terminal, and pdfLaTeX with TikZ, preview, ucs and Latin Modern. The builder generates the gnuplot support files in a temporary directory. No downloads or simulations are needed. Set `PYTHON=python3` when invoking make if necessary.

| Figure | Source experiments |
|---|---|
| [Compensation](../sim/plots/compensation.gp) | 104 and 106 |
| [Identification](../sim/plots/identification.gp) | 108 and 109 |
| [Learning](../sim/plots/paid-learning.gp) | 111, estimates and block traces |
| [British market](../sim/plots/market.gp) | 124 and 125 |

The manuscript's numerical text and tables describe the reference configuration. If the settings change, check the estimates and intervals against the new DAT files before replacing figures. For provenance and experimental settings see [the simulation guide](../sim/README.md). The historical replay uses one fixed operating path and simulated strategic actions. The compensation rates are hypothetical. The verified benchmark assumes a separate capability measurement at no cost.

The British section uses [experiments 113–126](../sim/gb/README.md). Its figure reads the archived aggregate results. Actual notifications, bids, metering and accepted reductions support retrospective tests. Counterfactual reporting and inspections remain simulated.
