# Course presentation (Beamer)

The original 18-slide main talk and five backup topics follow the supplied slide plan. Three historical-input slides (experiments 81--84) follow the storage slide, giving 21 main frames plus eight backup frames.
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

The three additional frames are in `historical-fleet-slides.tex` and included automatically by `wargame.tex`. Their figures are under `../results/figures/81-*.pdf` through `84-*.pdf`. Build only these three slides with `make -C presentation historical-preview`. See [the five-farm protocol](../docs/historical-fleet.md) for the data provenance, results and limitations. The extra slides can be skipped if time is tight; they do not modify either manuscript.
