# Manuscript figures

Keep the original simulation-generated gnuplot PDFs here, with these names:

- 56-canonical-directional-weights.pdf
- 57-canonical-blind-geometry.pdf
- 58-canonical-monitor-comparison.pdf
- 59-canonical-weight-misspecification.pdf
- 60-canonical-enforcement.pdf
- 61-canonical-mixed-masking.pdf
- 62-canonical-hybrid-observability.pdf

From the repository root, run `make paper` to generate them here. LaTeX reads this central directory.
Commit the PDFs with `git add -f results/figures/*.pdf`.
The LaTeX source reads only this directory.

The separate historical-input application uses `63-five-farm-application.pdf` (Appendix L). Generate it with `make five-farm DATA-63-five-farm-application=results/63-five-farm-application.dat`. The canonical figure list and `make paper` remain unchanged.

Appendix N adds seven synthetic multi-generator figures:

- 64-multi-stage-games.pdf
- 65-multi-censored-learning.pdf
- 66-multi-repeated-learning.pdf
- 67-multi-monitor-coverage.pdf
- 68-multi-audit-selection.pdf
- 69-multi-coupled-learning.pdf
- 70-multi-safe-screen.pdf

Generate these from the repository root with `make multi-generator`. Select job-ID datasets explicitly if multiple runs exist. The existing canonical and historical PDFs are unchanged.

Experiments 85--87 extend the historical-input fleet to longer windows. Generate their figures with `make historical-window PLOTTER=tools/gnuplot2luapdf.sh`. The figure stems match the three numbered scripts; explicitly select job-ID data if multiple runs exist. Neither manuscript uses these figures.
