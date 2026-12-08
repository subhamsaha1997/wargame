# Interactive research presentation

[Open the standalone presentation source](interactive-wargame.html).

This presentation illustrates the generator–monitor reporting game, its gain-oriented statistical benchmark, enforcement, and observability results. It is a companion to [the manuscript](../manuscript/README.md), not a replacement for the proofs or numerical experiments. Slides 1–6 are controlled illustrations; slide 7 is a separate historical-input case study.

## Running the presentation

Clone or pull the repository and open `presentation/interactive-wargame.html` directly in Firefox or Chrome. No web server, Python environment, JavaScript build, or network connection is required. GitHub normally displays HTML as source rather than executing it, so download the file or open the local copy.

```sh
git pull
firefox presentation/interactive-wargame.html
```

Each slide has its own live parameters. **Play animation** sweeps the primary parameter, **Pause animation** freezes it, and **Reset** restores the slide defaults. Moving a slider or changing a selector pauses playback. Use the tabs or Previous/Next controls to navigate. Presentation mode hides the explanatory material; Full screen uses the browser's fullscreen API where supported.

| Shortcut | Action |
| --- | --- |
| Left / Right arrow | Previous / next slide |
| Space | Play or pause |
| R | Reset current slide |
| P | Toggle presentation mode |

Keyboard shortcuts are inactive while an input or selector has focus, so its normal keyboard controls still work. Space also retains native button behavior when a button has focus.

## Slide-by-slide guide

### 1. Minimax geometry — Align the test with economic gain

**Question:** Why should the monitor weight reporting errors according to their economic gain rather than their magnitude alone?

The left panel shows the common blind disk in a two-dimensional whitened space, the aligned blind half-space, and the omnibus blind region. A is the aligned gain-extreme point and O is the omnibus gain-extreme point in that two-dimensional example. The right panel compares the dimension-dependent omnibus-to-aligned linear frontier ratio.

- Change the gain direction (15–75 degrees) or play its sweep: the supporting point and detection boundary rotate with it.
- Change tolerated alarm probability (0.20–0.95): the common blind radius and omnibus radii change.
- Select comparison dimension (2, 24, 168, or 1024): the numerical comparison changes, while the geometric drawing remains explicitly two-dimensional.

At zero tolerance and single-tail level 0.05, the aligned normalized frontier is the standard-normal quantile sum; the omnibus normalized frontier is the radius derived from noncentral chi-square power. With target alarm probability 0.8, the 168-dimensional ratio is about 2.87. These are ambient linear-surrogate frontiers; the gain-extreme alternatives must be feasible to obtain the corresponding bounded-report result. See the manuscript's minimax geometry and omnibus comparison.

**Transition:** The geometry says which direction to screen, but the direction itself must come from an economic reporting mechanism.

### 2. Reporting gain — Why overstatement can pay

**Question:** How can a false availability report change settlement profit?

One focal generator has true capability 20 MW, rivals report 30 MW, the shared limit is 40 MW, and the margin is 50 USD/MWh. Changing the report changes the proportional allocation, subject to actual capability; it does not increase physical capability.

- Sweep overstatement from 0 to 15 MW and observe the allocated export, exact settlement gain and alarm probability.
- Change the reference-error standard deviation (0.5–10 MW) to see the effect of measurement precision.
- Change the fixed fine (0–500 USD) to compare expected violation utility at the selected deviation.

The monitor uses a single Gaussian tail at level 0.05, audits every alarm, performs no nonalarm audits, and disgorges the illicit gain in addition to the fixed fine. The payoff calculation is exact for this stylized one-hour allocation; unused capacity is not redistributed. Expected utility here is evaluated at the selected report, not maximized over all reports.

**Transition:** The local economic gain weights determine which reporting directions matter to the test.

### 3. Weight uncertainty — A missed incentive survives better measurements

**Question:** Can better reference measurements compensate for an incorrect economic weight?

The illustrative two-hour linear payoff has true weights (30, 60), while the monitor uses (30, 60 m₂). Each overstatement is bounded by 8 MW. The plot compares exact bounded optimization of the linear surrogate under true and misspecified screening weights.

- Set the second weight multiplier m₂ to 1 to recover the oracle weights.
- Reduce m₂ to zero and decrease the reference-error SD toward its minimum of 0.05 MW; the omitted second direction retains its 480 USD linear gain opportunity.
- Play the reference-error sweep to compare both frontiers over the evaluated precision range.

The errors are independent Gaussian, the single-tail level is 0.05, the tolerated alarm probability is 0.8, and tolerance is zero. The multiplier is m₂, distinct from the normalized fine κ. This controlled example does not estimate gain weights from historical data.

**Transition:** Even a well-designed statistical test leaves some profitable deviations; sanctions must make them unattractive.

### 4. Enforcement — Sanctions change the best response

**Question:** What fine makes honesty an optimal response to the monitor's policy?

The figure displays normalized expected violation utility as a function of normalized gain μ. The marker identifies the maximizing violation or the honest outside option. The side panel reports the required normalized fixed fine, its binding deviation, and the alarm probability at that deviation.

- Sweep the normalized fixed fine κ = f₀/σc (0–12).
- Change the proportional fine θ (0–5) or the probability of auditing an alarm (0.20–1).
- Compare the chosen fine to the calculated deterrence threshold and watch the maximizing deviation change.

The domain is 0 < μ ≤ 6, with zero tolerance, a single tail at 0.05, no nonalarm audits, perfect audit verification, and disgorgement. Honesty yields zero utility and wins ties. With full alarm audits and θ = 0, the normalized fixed fine is approximately 3.472. Monetary fines scale with gain uncertainty for a fixed normalized domain. The calculation uses the linear surrogate, not exact nonlinear settlement optimization.

**Transition:** The audit policy must also account for the interaction between directional tests.

### 5. Tail suppression — A second test can be strategically neutralized

**Question:** Does triggering an audit on either directional alarm necessarily strengthen deterrence?

The two density plots illustrate the overstatement and withholding scores. The overstatement score's mean remains fixed when only the neutral opposite-score shift is varied. The union alarm probability and the normalized deterrent fine update accordingly.

- Sweep the neutral shift b from 0 to 10 score standard deviations, holding normalized profitable gain fixed.
- Change μ from 0.05 to 3 to examine the resulting alarm probabilities.

The illustration assumes independent directional Gaussian scores, a nominal system budget of 0.05 split into two tails of 0.025, full alarm audits, no nonalarm audits, and an attainable neutral shift within the report cap. The fine uses the linear-surrogate domain 0 < μ ≤ 6. As the opposite tail's probability vanishes, the normalized fine approaches the single-Bonferroni-tail threshold of approximately 6.433. The independence assumption is specific to this illustration; the manuscript also treats correlated directional scores.

**Transition:** A different failure arises when the measurements themselves cannot distinguish gain-bearing component claims.

### 6. Component meters — Measure the quantity that carries economic gain

**Question:** Why can aggregate metering fail to identify economic gain even with perfect measurements?

Two fixed-mode battery discharge intervals illustrate an aggregate-null, terminal-neutral claim reallocation. The generator claim deviations are (a, −a) and battery claim deviations are (−a, a), so the total claim is unchanged in both intervals and the terminal energy is unchanged. The stipulated component gain-weight difference is (3, −1) USD/MWh, yielding linear gain 4a.

- Sweep reallocation magnitude a between 0 and 2 MW.
- Switch from aggregate-only to aggregate-plus-generator verification to reveal the component residuals.

The baseline generator claim is 10 MW, baseline discharge 2 MW, discharge efficiency 0.9, initial stock 12 MWh, illustrative capacity 20 MWh and power limit 4 MW. The stock trajectories are feasible implied claim trajectories, not observed redispatch. This simplified two-hour visualization illustrates gain identification; it is not the manuscript's separate 24-hour numerical battery benchmark.

**Transition:** The first six slides isolate mechanisms using prescribed inputs. The final slide asks how economic incentives vary when the operating inputs are historical.

### 7. Five-farm day — Economic incentives change through the operating day

**Question:** How do the same reporting incentives vary across five owners and actual operating conditions?

The final scene uses April 12, 2025 historical wind high sustained limits (HSL) and ERCOT West Hub prices, along with simulated compliant requests for the five Anchor wind owners. Each focal owner is considered separately; the other four owners' net requests remain fixed. The connection limit is 156.95 MW.

- Play or step through the operating hours (00:00–23:00 local time).
- Select WIND1–WIND5 to change the focal owner.
- Read the counterfactual total claims, congestion regime, price, and directional gain weights; observe how the incentive changes between overstatement, withholding, and no local gain.

The display is based on the [pinned upstream hourly dataset](https://github.com/alcohol-freeWhisky/colocated-wind-storage-wargame/blob/2c542f3d733c2d76a79e57013b801dced9c2a47c/results/strategic_violations/hourly.csv) (Git blob `5d431030a66cc16e9d7d990365958e01c0aced43`), with rival requests rounded to six decimal places in the embedded illustration. The date was selected for illustration, not as a representative day. Wind HSL is a modeled availability proxy; rival requests are simulated, not observed flows. The scene does not infer actual misreporting, model joint redispatch, or estimate verification noise.

The full 20-day analysis is [experiment 63](../docs/five-farm-application.md) and is separate from the controlled benchmarks in Appendix K. The live illustration does not rerun the 100-window optimization.

## Suggested talk sequence

For an audience new to the problem, start with slide 2 to motivate economic reporting gain, then return to slide 1 for the central minimax result. Continue with slides 3–6 to explain information limits, enforcement and observability. End with slide 7 to connect those mechanisms to historical operating conditions, followed by the aggregate findings from Appendix L and future work on joint wind-storage dispatch, private-weight learning, and multi-owner monitoring.

The HTML is self-contained (inline SVG, CSS, JavaScript and embedded selected-day data). No manuscript compilation, simulation rerun, or external plotting dependency is needed.
