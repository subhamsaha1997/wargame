# Course presentation (Beamer)

The original 18-slide main talk and five backup topics follow the supplied slide plan. Four historical-input slides (experiments 81--85 and 87) follow the storage slide, giving 22 main frames plus nine backup frames, including the new optimizer and learner-sensitivity backup (B6).
B1 is split across four frames to show the complete theorem and proposition
statements legibly. The existing interactive HTML presentation is unchanged.

- wargame.tex — Beamer slide content, original report figure references and per-frame notes.
- beamerthemeleanmit.sty — supplied navy/coral theme, unchanged.
- speaker-notes.md — presentation-order speaker notes, including backups.
- Makefile — LuaLaTeX builds for the regular deck and presenter notes.

From the repository root:
    make -C presentation
    make -C presentation notes

Or from presentation/:
    latexmk -lualatex wargame.tex

The deck embeds report Figures 1--7 directly from ../results/figures/.
Where an individual panel is requested, the source clips the original PDF
to that panel; it never regenerates the plot. Table 1 retains all reported
entries, with D2 highlighted. Missing figure PDFs produce labeled placeholders.
The backup theorem statements are loaded directly from ../manuscript/course-theory.tex.
The slide numbers include the backup frames. The attached theme's Cormorant
Garamond fallback works without installing extra fonts.

Numerical values follow the supplied plan and latest report. In particular
the belief-violation percentages match the committed Figure 2(b), rather
than the older archived JSON summary. The 75 MW reporting threshold is
nameplate capacity, and the scenario comparisons are not general robustness
guarantees. No simulations or manuscript files are changed.

Run the notes build to obtain side-by-side slide and speaker-note pages
(wargame-notes.pdf). Use the regular deck (wargame.pdf) for projection.

## Historical-input extension

The four historical frames are included through `historical-fleet-slides.tex`; the first two use the existing Experiment 81--83 PDFs. The new window-scaling and certification frames are in `historical-window-slides.tex`, and the optimizer/learner backup is in `historical-window-backup.tex`.

The new charts use PGFPlots with coordinates taken from the committed baseline DAT files (rounded to six decimals in plot units). They compile directly with LuaLaTeX and do not require Gnuplot or generated figure PDFs. For alternative runs regenerate the independent Gnuplot diagnostics with `make historical-window` at the repository root; update the presentation coordinates and annotations together if replacing the baseline.

Build only the four historical main slides with `make -C presentation historical-preview`. See [the five-farm protocol](../docs/historical-fleet.md) and [the window-scaling protocol](../docs/historical-window-scaling.md) for the provenance, results and limitations. The two-hour control in Experiment 85 uses different learning and score representations from 81--84; the plots do not combine those outcomes. Verified-hour coverage, rather than audit-event count, is held fixed in the window-length comparison. Neither manuscript nor the interactive HTML presentation is changed.
