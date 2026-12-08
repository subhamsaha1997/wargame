# Manuscript figures

Keep the original simulation-generated gnuplot PDFs here, with these names:

- 56-canonical-directional-weights.pdf
- 57-canonical-blind-geometry.pdf
- 58-canonical-monitor-comparison.pdf
- 59-canonical-weight-misspecification.pdf
- 60-canonical-enforcement.pdf
- 61-canonical-mixed-masking.pdf
- 62-canonical-hybrid-observability.pdf

From the repository root, run `make paper-copy` to reuse existing PDFs
from results/figures, or `make paper` to generate them here.
Commit the PDFs with `git add manuscript/figures/*.pdf`.
The LaTeX source reads only this directory.

The separate historical-input application uses `63-five-farm-application.pdf` (Appendix L). Generate it with `make five-farm DATA-63-five-farm-application=results/63-five-farm-application.dat`. The canonical figure list and `make paper` remain unchanged.
