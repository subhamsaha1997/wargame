# Course presentation (Beamer)

Build the revised 29-frame main deck and 19 backup frames:

    make -C presentation
    make -C presentation notes
    make -C presentation learning-preview  # only the seven new learning slides

The deck retains the existing LeanMIT theme without overrides, the title and general system schematic (with optional local Flaticon icons), and the existing historical-input figures. It follows the revised report: general game, single-owner oracle, specialized fleet, learning, enforcement and window scaling.

## Figures and reproducibility

- Existing vector PDFs are embedded from results/figures; no report figures or simulation outputs are changed.
- The new learning and resilience figures use native vector PGFPlots. The coordinates in learning-figure-data.tex were extracted from the committed DAT files for experiments 88, 90, 93--96 and the experiment 74 summary JSON. No Gnuplot dependency or simulation rerun is needed.
- Experiment 88 uses adaptive-monitor arms and nonoverlapping ten-window averages; experiment 90 uses committed ten-window aggregates. The 95 matched arm comparison uses paired Monte Carlo intervals from results/learning-followup/contrasts.json. Experiment 96 retains the frozen-focal controls.
- The 480-hour historical replay uses fixed historical inputs and simulated reports, learning and audits; verified-hour coverage rather than event count is matched across window lengths.
- The old report PDFs are reused directly or clipped. The existing fallback produces a labeled placeholder if a source figure is missing. Build with the complete repository for projection.
- The checked-in wargame.pdf predates the three-RQ revision until regenerated with the commands above.

Detailed speaker notes are embedded in the frames. The supplementary material preserves the shared theorem statements, calibration, regret, policy switches, storage, optional auditing and scalable optimizer. PR #3 pilot results are not included as confirmatory findings.

The independent interactive HTML presentation is unchanged.

The seven learning frames were checked in a local XeLaTeX preview with the Latin Modern fallback font loaded by file path (the repository theme is unchanged). The full 48-frame deck and presenter-notes build require a complete checkout and a working font database.

Long-deck fix: the theme computes the bounded frame fraction before multiplying by paper width, avoiding TeX's dimension overflow at frame 36 in 16:9 format. This changes no theme styling. Local frame content has also been tightened in response to the LuaLaTeX overfull-box warnings.

The main deck now opens and closes with the report's three research questions. It includes the monitor objective, collective strategic behavior, and prototype workflow, with the historical-input extension explicitly distinguished from the course report. Existing theme and figure assets are unchanged.
