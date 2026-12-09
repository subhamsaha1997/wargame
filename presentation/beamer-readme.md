# Course presentation (Beamer)

The opening now separates the title and general strategic-reporting schematic. Four historical-input slides (experiments 81--85 and 87) follow the storage slide, giving 23 main frames plus nine backup frames, including the optimizer and learner-sensitivity backup (B6).
B1 is split across four frames to show the complete theorem and proposition
statements legibly. The existing interactive HTML presentation is unchanged.

- wargame.tex — Beamer slide content, original report figure references and per-frame notes.
- opening-slides.tex — title page and conceptual schematic; optional local Flaticon PNGs are documented in [icons/README.md](icons/README.md).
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
Both Beamer entry points inherit the current LeanMIT theme's progress bar,
frame numbering, title styling, margins and section/subsection hooks without
local overrides. The slide numbers include the backup frames. No section-divider frames are inserted. The title and schematic occupy separate numbered frames, followed by the original motivation and subsequent content.
Serif mode activates the main font selected by the theme (Cormorant Garamond,
with the Latin Modern fallback).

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

## Figure colors

Presentation-only historical figures match the report's existing Okabe--Ito categorical scheme: Uniform blue (`#0072B2`), D0 orange (`#E69F00`), D1 green (`#009E73`), D2 reddish purple (`#CC79A7`), and D3 gray (`#666666`). Continuous omnibus uses Okabe--Ito sky blue (`#56B4E9`). Belief/action-value comparisons use the report Fig. 2(b) blue/orange pairing; where both learner and defense are compared, hue denotes defense and line/marker style denotes learner. Signed gains interpolate between Okabe--Ito blue (`#0072B2`) and vermilion (`#D55E00`) through white at zero. Fine magnitudes use sky blue, blue and black with distinct markers and line styles. The report's neutral gray is retained for D3. No ColorBrewer hues are used. Markers and dashes distinguish closely spaced curves. The Beamer theme and figures already shared with the report are unchanged.

The inline PGFPlots colors are in `figure-colors.tex`. The Gnuplot recipes for experiments 81--87 and the optional `python tools/preview-historical-fleet.py` renderer use the same mapping. The committed 81--84 PDFs were regenerated with the optional LuaLaTeX renderer.
