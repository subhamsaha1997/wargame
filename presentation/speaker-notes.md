# Wargame presentation — speaker notes

23 main slides (19 opening and original-topic slides plus four historical-input slides); 6 backup topics (B1 is split into four frames, nine backup frames total). The Beamer source contains slide content, figure references and per-frame notes. The original 12–15 minute talk can be supplemented with the four historical-input slides; backup frames are for questions.

## 1. Strategic Availability Misreporting and Statistical Surveillance

**Speaker notes.** Introduce the research topic and authors. The next slide establishes the physical system, market mechanism and monitoring relationship before discussing incentives.

## 2. Strategic reporting at a shared export connection

**Speaker notes.** We study a strategic reporting problem at a shared, capacity-constrained export connection. Wind owners privately know their availability. Simultaneous reports determine proportional allocation, subject to the physical capability and export limit. The market price (or net margin) determines the settlement incentives. Accepted schedules and settlement provide owners with feedback about other reports; audits and sanctions also affect subsequent decisions. The monitor receives reports and noisy verification references and commits scarce audit resources. The schematic distinguishes physical flows, information and enforcement. It is a conceptual model, not an actual grid or a prescribed number of owners; market clearing and monitoring are distinct functions, not necessarily distinct institutions.

**Source:** Course report §§1–3; study schematic.

## 3. Wind owners can profit by misreporting availability, and audits are scarce

**Speaker notes.** The central distinction is that better statistical detection need not induce better strategic behavior. The two directions of misreporting have distinct motives. When generation is profitable and the line is congested, a higher claim can increase an owner's share. When production is loss-making, withholding can improve the settlement. The Rockaway case involved conventional units, not wind, and is not evidence of wind curtailment gaming. The penalties and disgorgement are rounded here as in the plan. ISO New England's wind GADS threshold concerns nameplate capacity; our modeled capabilities do not establish the actual nameplate rating.

**Source:** Course report §2; FERC Docket IN25-10-000, Apr. 8, 2026; ISO-NE Planning Procedure 14, effective Mar. 1, 2025.

## 4. Five questions

**Speaker notes.** These questions organize the talk. We begin by determining which reports are profitable and what the monitor can infer from available measurements. We then ask what happens when owners learn rather than solve the game exactly. Audit allocation, disruption robustness and enforceable deterrence follow from that distinction. The theoretical results are conditional benchmarks; finite games let us check equilibrium and cycles exactly; the fleet simulations test learning and resource constraints with paired random realizations. The approach is deliberately mechanism-focused rather than an empirical market reconstruction.

**Source:** Course report §1.

## 5. The game: owners report, the line is shared proportionally, the monitor audits on a budget

**Speaker notes.** Each owner chooses a signed deviation from privately known capability. Other owners' aggregate claims determine its accepted allocation; physical availability caps the delivered power. Audits reveal true capability, recover positive unilateral reporting gain and impose the fixed fine on a violation. Exposure is the positive gain that escapes recovery, not social welfare loss. The monitor commits before reports and can choose an audit subset subject to its resource limit. The worst-equilibrium objective defines the stage commitment problem; we compare policies rather than solve the full dynamic equilibrium.

**Source:** Course report §3, game and audit commitment.

## 6. Timeline and information

**Speaker notes.** The order of moves is important. The monitor commits, private capabilities are drawn, and owners report simultaneously without knowing current rival reports. A congested accepted schedule can be inverted to identify the rival aggregate. Full acceptance instead reveals only an upper bound, so an owner's feedback is censored. The monitor sees references after reports and then decides audits. The fleet has a large joint action space despite the deliberately small two-interval local action space. Adaptive histories and continuous references enlarge the information state further.

**Source:** Course report §3; fleet implementation.

## 7. Which way to cheat depends on congestion and the sign of the margin ★

**Speaker notes.** Lemma 1 differentiates realized export, including the physical capability cap, rather than just the accepted allocation. Positive margins create an incentive to overstate when the shared line is congested and rival claims are positive. Negative margins can make withholding profitable. With no audits, the directional extremes are weakly dominant in the product action grid. The surprising physical outcome is that the no-audit Nash benchmark leaves 355 MWh unused, whereas fixed overstatement mainly reallocates scarce awards. This distinguishes private gain from physical inefficiency.

**Source:** Course report Lemma 1; Fig. 2; Experiment 71.

## 8. Generic anomaly detection loses to gain-aligned detection, and more data can't fix blind directions ★

**Speaker notes.** Theorem 1 concerns a linear gain under a specified Gaussian observation model. If the gain is identifiable and a least-favorable deviation is feasible, a gain-aligned scalar test attains the minimax evasion frontier. If profitable directions lie in the observation null space, reducing noise cannot distinguish them. Omnibus testing spreads power across dimensions; at the illustrated 168-hour benchmark, its evasion bound is about 2.9 times the aligned bound. These are gain bounds at fixed tolerated detection power, not realized equilibrium earnings.

**Source:** Course report Theorem 1, Propositions 1–2, Fig. 1, Experiment 58.

## 9. Learners adapt and exploit gaps rather than converge ★

**Speaker notes.** Belief learners infer rival claims from exact or censored schedules and estimate audit probabilities. Action-value learners update from their own net settlements. We compare both against truth, random reports, fixed overstatement and the unmonitored Nash policy. The horizon comparison uses cold starts, so falling violations indicate adaptation, not proof of convergence. The omitted-hour experiment shows exploitation of a deliberately blind score. The stationary-prior experiment explains why costly exploration helps: without it, the chosen action provides no information and none of the incorrect priors recover.

**Source:** Course report Fig. 2, Experiments 65, 67, 71–72. The violation rates match the latest report and committed Fig. 2(b); older archived summary differs.

## 10. Above-Nash payoffs don't mean collusion, and update timing decides convergence ★

**Speaker notes.** The fee game is a prisoner's dilemma among owners, with the same delivered energy at truth and at the Nash profile. The charge is a transfer, not a loss of production. A distinct congestion-charge game produces simultaneous best-response cycles; changing the update order is enough to remove those cycles in this benchmark. In the repeated fee game, high realized payoffs alone are insufficient evidence of collusion or equilibrium. The frozen-policy deviation diagnostics test whether unilateral deviations are profitable, on the realized path and across all states.

**Source:** Course report Fig. 3; Experiments 64 and 66.

## 11. Attackers and defenses

**Speaker notes.** The attacks vary which signed actions an owner is permitted to choose and which learning algorithm selects them. D0 is the original omnibus-alarm design. D1 introduces economic weighting, D2 estimates weights from audited labels, and D3 adds a protected uniform branch to guarantee an audit-probability floor when the resources allow it. The adaptive design is our performance recommendation for these scenarios, while D3 targets a different theoretical objective. Optional audits may reduce work during truthful operation by declining low-ranked candidates; the forced-policy certificate cannot automatically be transferred to them.

**Source:** Course report §§6–8; fleet policy definitions.

## 12. How you rank audits matters more than how sophisticated the statistics are ★

**Speaker notes.** The left panel varies the audit budget, and the right panel separates alarm-based selection, continuous severity, economic weighting and learning. At the smaller budget, D2 improves on binary D0 and uniform selection by a substantial amount. With 100 audits, the continuous omnibus score gives even lower exposure than either weighted variant. This is why we should not attribute the whole gain to statistical learning. Prioritizing scarce audits by severity has an operational effect distinct from constructing an economically aligned statistical test. The comparison is specific to the tested fleet.

**Source:** Course report Fig. 4, Experiments 73 and 76.

## 13. A deterrence guarantee costs performance ★

**Speaker notes.** The sufficient condition compares the protected uniform audit probability with the largest profitable unilateral deviation divided by gain plus fine. At fixed audit resources, the fine grows with fleet size. For the nominal gain bound, 50 audits cannot support the certificate at the given fine, whereas 100 can. The guarantee is about strict stage best responses for forced policies, not dynamic behavior. Exploring learners sometimes violate despite it, and uniform audits recover less from actual violators than targeted audits. The observed violation rate is consistent with the belief learner's exploration floor.

**Source:** Course report Proposition 3, Fig. 5(a); Experiment 75.

## 14. When the defense changes, learners adapt

**Speaker notes.** The switch experiment uses the same paired histories through the midpoint and changes only the defense afterward. The belief learner and action-value learner experience different audit outcomes and revise their behavior; their episode exposure falls under the switch. Fixed overstatement does not adapt. Its raw positive gain is unchanged, and recovery changes very little, so its exposure is essentially unchanged. This is stronger evidence of behavioral response to enforcement than a comparison of unrelated runs, but it does not establish convergence or a dynamic equilibrium.

**Source:** Course report Fig. 5(b); Experiment 77.

## 15. D2 is robust to shifts, noise, rare events and a different attacker, but miscalibration floods the alarms ★

**Speaker notes.** The table uses the archived Experiment 74 values, with D2 highlighted. It is lowest or near tied for lowest across the five tested contested conditions; D1 is slightly lower under shift. The alternative learner is weaker in this benchmark, so this is not a guarantee against stronger adversaries. Doubling noise without recalibration causes a sharp increase in the pooled truthful-owner alarm rate; the conditional post-midpoint rate is higher. The optional-audit experiment exposes a cost tradeoff: less nominal auditing can mean more contested exposure.

**Source:** Course report Table 1, Fig. 6(b); Experiments 74 and 78.

## 16. Storage turns a detectable deviation into an invisible one ★

**Speaker notes.** The storage extension isolates two mechanisms, rather than solving a full fleet game with batteries. A forward energy transfer changes the feasible operating schedule and can increase reporting advantage. Separately, opposite wind and battery deviations preserve aggregate net claims and terminal energy, leaving a blind observation direction. The aggregate-only test therefore has no power above its nominal level. Measuring the state-of-charge trajectory or individual components restores some information. These known-direction diagnostics illustrate the null-space theorem; they do not assign a monetary gain to component ambiguity under aggregate settlement.

**Source:** Course report Fig. 7; Experiments 79–80.

## 17. Historical operation creates both congestion and profitable withholding

**Speaker notes.** This extension replaces synthetic availability and prices with the chronological historical-input trajectories from the upstream five-farm study. Unlike Experiment 63, all owners now report simultaneously and the model recomputes proportional clearing. The top traces show total availability and the price proxy. The heatmap shows the signed gain of a feasible five-megawatt deviation against truthful rivals, not observed violations. Congestion and negative prices make both reporting directions relevant. We use the full twenty-day sample; each replication changes only the simulated monitoring and learning randomness.

**Source:** Experiment 81; pinned upstream compliant wind HSL and ERCOT price records.

## 18. Continuous audit ranking still wins on historical inputs ★

**Speaker notes.** Each arm replays the same operating hours with one hundred paired random tapes. The daily plot illustrates behavior, not asymptotic convergence. Without audits the belief learner violates frequently; D0 and D2 reduce this substantially. The no-audit Nash and fixed policies retain much greater exposure under auditing. At matched ten-percent coverage, D2 improves on D0, with a paired exposure difference of minus 1883 USD and a Monte Carlo interval from minus 2225 to minus 1541 USD. Continuous omnibus ranking remains competitive; the learned weights do not establish an advantage over it.

**Source:** Experiments 82--83, 100 paired replications; fixed historical trajectory.

## 19. Longer windows weaken the benefit of adaptive surveillance ★

**Speaker notes.** Experiment 85 reuses the same five farms and 480 historical hours, regrouped into nonoverlapping windows of 2, 4, 6, 8, 12 and 24 hours. All reports within a window precede feedback. The 100 paired tapes vary simulation randomness, not the historical sample. The ten-percent comparison holds verified owner-hours fixed, not audit-event counts. The new algorithms are used even at T=2, so do not combine absolute outcomes from experiments 81–84 with the new curve. The D2 exposure reduction relative to D0 falls from 30.2% to 1.3%, with paired Monte Carlo intervals excluding zero at all six dimensions. Continuous omnibus remains competitive. The curve is not an empirical measurement of the theoretical fourth-root penalty: reporting horizon, feedback frequency and gain-to-fine ratio change together. The 24-hour replay has only twenty decision windows.

**Source:** Experiment 85; docs/historical-window-scaling.md.

## 20. Enforcement must scale with the reporting opportunity ★

**Speaker notes.** Experiment 84 established a targeting cost for D3: at 20% coverage and a 1200 USD fine, 64.6% of two-hour windows were certified; exposure was 2129 USD versus 1504 USD for D2. Experiment 87 uses the new scalable policies for all dimensions. The conservative gain bound is five times the sum of absolute margins, so it grows with T at approximately constant average absolute margins. Scaling the fine to 600T USD offsets the rising inclusion requirement. At T=24 and 20% verified-hour coverage, the fixed fine certifies no windows; the scaled fine of 14400 USD certifies 65% and reduces D3 exposure from 36937 to 109 USD (D2: 93 USD with the scaled fine). D3 has higher exposure than D2 in every tested arm. This is a sufficient stagewise certificate, not dynamic truthfulness, an optimal window or a real-world fine recommendation.

**Source:** Experiments 84 and 87; Proposition 3; docs/historical-window-scaling.md.

## 21. Prototype

**Speaker notes.** The repository contains the Python clearing environment, fixed and learning agents, original and revised monitors, scenario definitions, and a paired-seed runner. The experiment IDs correspond to numbered scripts, and experiments.toml provides the Slurm-TUI configuration for cluster runs. Results are stored centrally as numerical DAT tables, JSON diagnostics and Gnuplot-generated figures. We check physical feasibility, audit budgets and conditional inclusion probabilities, including the independent Monte Carlo check shown here. The QR code opens the repository, where the course report and reproducible numerical protocol are available.

**Source:** Course report §9; repository README and experiment configuration.

## 22. Five surprises ★

**Speaker notes.** The first two surprises are statistical: a multidimensional anomaly test can be expensive in economic terms, and measuring an uninformative channel more accurately cannot resolve an unidentified direction. The third and fourth concern resource allocation. Continuous ranking is powerful, while uniform coverage is valuable for guarantees but may cost recovery. The fifth concerns learning: high payoffs and recurrent behavior are not sufficient evidence of equilibrium or collusion. Together they suggest designing the detector, audit allocation and strategic incentives as a coupled system rather than separate modules.

**Source:** Course report Figs. 1–7 and conclusions.

## 23. Answers and open problem

**Speaker notes.** The main lesson is that statistical power, audit recovery and equilibrium incentives are different objectives. The theory identifies when economic gain is observable and when a coverage floor is sufficient for strict stage deterrence. The experiments show adaptation, cycles and exploitable monitoring gaps, and they support continuous prioritization under scarce resources in the studied setting. We recommend calibration checks and protected coverage when formal guarantees are required. Longer reporting windows weaken the improvement from adaptive scores relative to binary alarms, and scaling the fine with the window restores much of the stagewise certificate at matched verified-hour coverage. These experiments do not isolate the dimension penalty or establish an optimal window or real-world fine. The remaining theoretical problem is optimal dynamic commitment with forward-looking owners who can manipulate both future beliefs and remaining audit resources.

**Source:** Course report §9; Figs. 1–7; Experiments 85 and 87.


---

# Backup slides

## B1 — Theorem 1: Minimax gain surveillance

**Speaker notes.** The key distinction is identification versus precision. If the gain vector has a component in the kernel of the observation map, the corresponding feasible deviations have identical reference distributions. Otherwise the generalized least-squares gain estimate has variance given by the pseudoinverse information matrix. A level-constrained scalar threshold controls the compliant set, and a feasible least-favorable point supplies a matching lower bound for every test. The statement also explains why additional information improves precision only in identifiable directions.

**Source:** Course report Theorem 1 (verbatim shared statement).

## B1 — Proposition 1: Omnibus dimension penalty

**Speaker notes.** The omnibus test thresholds the squared whitened residual norm. Under a deviation this has a noncentral chi-square law, so its blind region is a radial ellipsoid. The economically most valuable feasible point is aligned with the covariance-weighted gain direction. In high dimension the null threshold fluctuates on the square-root-of-dimension scale, requiring noncentrality on that same scale for fixed power. Taking the square root gives the fourth-root penalty in gain. This asymptotic comparison requires feasible gain-extreme deviations.

**Source:** Course report Proposition 1 (verbatim shared statement).

## B1 — Proposition 2: Misspecified gain weights

**Speaker notes.** Predictable estimated weights can retain conditional Gaussian calibration even when they are economically inaccurate. The multiplicative comparison bounds true evasion when every estimated weight remains close to the corresponding true gain weight, subject to the covariance and box assumptions. A missing coordinate is qualitatively different: if the estimated weight is zero on a feasible profitable hour, the score is insensitive to that deviation. Reducing measurement noise cannot repair a score that deliberately excludes the relevant economic direction.

**Source:** Course report Proposition 2 (verbatim shared statement).

## B1 — Proposition 3: Strict stagewise deterrence

**Speaker notes.** A deviation produces positive gain at most the stated bound. Conditional on the full report profile, an audit recovers that gain and adds the fine. A lower bound on inclusion therefore bounds every deviation's expected incremental payoff. Uniform selection from all owners gives a report-independent audit floor when the forced quota is filled. Strict inequality makes truth strictly preferable in the stage game. The claim does not control continuation payoffs, optional quota spending, or externally imposed exploration.

**Source:** Course report Proposition 3 (verbatim shared statement).

## B2 — Running-example parameters

**Speaker notes.** The default fleet configuration deliberately uses two intervals so both signs of the economic margin can appear in the same reporting window. Every owner has nine signed reporting actions. Availability is a private binary draw around an owner-specific base, driven by common weather. The reference errors are independent at the nominal standard deviation. The capacity, fine and budget are illustrative model parameters, not calibrated market estimates. Separate campaigns vary horizons, audit budgets, fines, operational parameters, noise and the learner type.

**Source:** Course report §3 running example; Experiment 71–78.

## B3 — Certification frontier calculation

**Speaker notes.** The gain bound is obtained by enumerating feasible capability, rival aggregate and deviation values independently per interval, then summing the maxima. A uniform branch samples from all ten owners, so the mean inclusion floor is the mixture probability times the quota divided by fleet size. Rearranging the strict deterrence inequality gives the fine threshold. These examples use mean pacing over the default horizon; D3 checks the actual remaining budget at every window. Recompute the gain bound after operational changes, and do not interpret an infeasible sufficient condition as an impossibility theorem.

**Source:** Course report Proposition 3, Fig. 5(a), Experiment 75.

## B4 — The 19% noise false-alarm calculation

**Speaker notes.** The D0 threshold is calibrated using the nominal reference variance. Doubling the actual standard deviation multiplies the nominal standardized squared norm by four, raising the post-midpoint conditional false-alarm probability to 26.6 percent. The reported 19 percent pools truthful reports across the whole episode. Because the strategic learner changes its reporting behavior, the fraction of truthful reports after the midpoint is not one half. The weighted calculation uses the report's 71.3 percent post-midpoint share and the empirical nominal rate as an approximation.

**Source:** Course report §8; Experiment 74 and report-number diagnostic.

## B5 — Learner details

**Speaker notes.** The belief agent maintains marginal distributions for the rival aggregate rather than estimating every competitor's policy. An exact curtailed award gives a point observation, whereas full acceptance restricts the support. Its audit estimate is action-specific and its payoff score is approximate. The action-value agent compresses the private capability profile to a four-context state and updates the chosen action from observed net settlement. The two agents use different exploration rates, feedback representations and initialization. Neither computes counterfactual payoffs or forward-looking equilibrium continuation values.

**Source:** Course report §5; simulation/multi-generator/fleet.py.

## B6 — Scalable reporting optimization and learner sensitivity

**Speaker notes.** With a fixed nonzero count m, the empirical audit probability is fixed. The count-conditioned surrogate is nondecreasing in summed expected gain, so sorting the best feasible nonzero hourly actions and evaluating prefix sums gives an exact surrogate optimizer in O(T log T), rather than enumerating 3^T actions. Experiment 86 checked 100 seeded instances each at T=2,4,6,8 (400 total); maximum numerical gap below 1.2e-13. This is not an exact best response to the true audit law. The factored action-value learner allocates window sanctions equally across hours and uses local capability/price contexts. At T=24 under D2, its exposure is about 3019 USD compared with 43652 USD for the belief learner, despite frequent window violations. This is sensitivity to learning representation and credit assignment, not convergence or equilibrium.

**Source:** Experiments 85–86; docs/historical-window-scaling.md.
