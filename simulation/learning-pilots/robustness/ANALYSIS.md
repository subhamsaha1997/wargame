# Learning, information and monitoring — revised experimental findings

**Scope.** Synthetic shared-capacity reporting game; 10 generators, 50 two-hour windows, 125 MW connection, 50 inspections, $1,200 fine and +50/-15 USD/MWh margins unless stated. The original generator-only and joint pilots have 480 and 1,680 recorded episodes, respectively (240 overlapping D0 runs). The follow-up has 2,604 recorded runs in 217 arms, each with 12 paired seeds (base 20261211, separate from the initial campaigns). Some follow-up arms overlap. These are exploratory model results, not evidence of misconduct or calibration to actual electricity markets. See [model details and reproduction](ROBUSTNESS_README.md).

## 1. Main findings at a glance

| Question | Evidence | Interpretation |
|---|---|---|
| Does learning a law improve forecasts? | Initial homogeneous D0 CRPS: tracking 13.61, empirical 10.51, Bayes private 10.07, Bayes public 8.70 MW. | Accumulating evidence helps prediction; the original exact-observation update simply remembers the last value. |
| Does public rival wind help? | Initial public/private CRPS difference -1.37 MW [−1.52, −1.22]; against stationary rivals -2.00 [−2.18, −1.83]. | Conditional information reduces physical uncertainty. It does not reveal strategic choices. |
| Does better prediction guarantee better payoffs? | Initial homogeneous public/private settlement difference -$1,398 [−$1,936, −$860]; focal stationary-rival difference +$113 [−$77, +$303]. | Prediction loss and payoff are different; rival behavior and audit risk are endogenous. |
| Does a better monitor need to learn? | Original joint private Bayesian population exposure: random $34,086, D0 $30,092, fixed q $21,063, Bayesian q $20,771. | Most improvement comes from structural information and expected-recovery ranking; incremental learning is modest. |
| Do declining violations mean objective deterrence? | Fresh known-random-risk control: 99.0% violations, compared with 50.4% under learned risk. | Subjective action-specific risk learning is a material mechanism; not convergence to equilibrium. |
| Does learning survive censoring? | At 175 MW, CRPS 30.07 tracking vs 7.91 private Bayes. | Parametric likelihood can generalize from partial feedback. |

## 2. Statistical mechanisms and strategic incentives

**Prediction versus persistence.** For iid rival aggregate reports S with variance v, the last-value forecast has squared error 2v, the true-mean forecast v, and the sample mean from n independent past observations v(1+1/n). This illustrative calculation explains why the original tracking policy can be weak under stationary random opponents. Temporal persistence can reverse the comparison; the experiment with persistent wind is a check, not a general theorem. The total variance identity Var(S)=E[Var(S|W)]+Var(E[S|W]) explains why observing aggregate rival wind W can improve conditional predictions. It is a statement about optimal predictors, not every fitted model.

**Feedback.** Given a positive report l and known K, the award k=min(l,K l/(l+S)) gives S=K l/k−l if k<l, and S≤K−l otherwise. Exact likelihood is the candidate probability mass at S; full acceptance contributes its CDF at K−l. The new Bayesian policies accumulate evidence over 28 candidate (location offset, dispersion) pairs, rather than assigning the next aggregate to the latest realization. Private wind uses the synthetic conditional expected rival availability; public wind observes realized aggregate rival availability. Both use discrete bin probabilities. The empirical comparator is an online fractional-count heuristic, not an exact censored MLE.

**Economic payoff.** A unilateral action with deterministic positive gross gain G and inspection probability p has expected incremental settlement (1−p)G−pF. Under nominal uniform p=.10, positive gains below $133.33 are disfavored in this simplified comparison. The nominal stage gain upper bound $247.41 yields sufficient weak deterrence at p≥17.1%, not a necessary threshold or equilibrium claim. Under uncertain gain and audit risk the correct objective is E[G−I(max(G,0)+F)] for a nontruthful action. The robustness engine fixes max(E[G],0) versus E[max(G,0)] using the product of interval forecast marginals, but still approximates the relationship between gains and inspections. Equal exploration (.08) does not equalize reward feedback or initialization.

**Competition.** In congestion before physical clipping, k_i=K l_i/sum(l), so its own derivative is positive, K S_i/(l_i+S_i)^2, while another owner's derivative is negative, −K l_j/(sum(l))^2. Proportional simultaneous increases cancel share gains but may incur sanctions. This is an incentive mechanism, not proof of collusion, a social-welfare loss, or a Nash equilibrium. Increasing the number of adaptive owners also changes inspection targeting and rivals' realized behavior.

## 3. High censoring: the most distinctive Bayesian result

![CRPS and exact-observation fraction](figures/01_censoring.svg)

| Policy | CRPS, 125 MW | CRPS, 175 MW | Exact feedback, 125 MW | Exact feedback, 175 MW |
|---|---:|---:|---:|---:|
| Tracking | 13.94 | 30.07 | 98.0% | 40.8% |
| Empirical | 10.03 | 25.24 | 98.0% | 26.1% |
| Bayes private | 9.66 | 7.91 | 98.2% | 28.8% |
| Bayes public | 8.32 | 6.39 | 98.2% | 29.6% |

At 175 MW, private Bayes minus tracking CRPS is −22.16 MW, paired 95% CI [−24.22, −20.09]. At 125 MW the corrected private Bayes minus empirical difference is −0.38 [−0.84,+0.09], so the latter comparison is inconclusive in the fresh sample. The 175 MW arm changes both congestion incentives and censoring; it is not a pure identification of the effect of censoring alone. Exact feedback fractions also depend on actions. Under persistent synthetic wind, tracking CRPS improves from 13.94 to 12.61; empirical 9.88, private Bayes 9.33 and public Bayes 8.48. The latter still outperform tracking in this test.

## 4. Random monitoring, learning traps and controls

![Audit-risk and frozen-forecast controls](figures/02_risk_learning.svg)

Random inspections use uniform allocation; D0 uses a 10% uniform branch and a 90% ranked branch based on the binary standardized residual alarm (random tie-breaking). D0 does not learn parameters. D2 updates economic-weight residual priorities. The nominal D0 threshold is −2 log(.005), i.e. 10.60 for the sum of two squared independent standardized residuals. The branch probabilities are not literal fixed counts per run. With tied scores, D0 can behave similarly to random monitoring.

For all ten private-wind Bayesian owners, the fresh uniform-monitor controls show:

| Control | Violating owner-windows | Exposure | Owner 0 net settlement |
|---|---:|---:|---:|
| Learns action-specific risk | 50.4% | $33,888 | $12,156 |
| Knows actual 10% risk | 99.0% | $85,387 | $11,290 |
| No audits, known zero risk | 99.0% | $94,725 | $18,808 |
| Frozen rival forecast, learns risk | 30.6% | $21,918 | $14,045 |

The learned-risk update p_new(a)=.8 p_old(a)+.2 I is applied only to the selected action. One inspection at p=.10 increases the estimate to .28, which can discourage choosing that action again and hence limit corrective evidence. This is a plausible learning-trap mechanism; no formal self-confirming equilibrium diagnostic was run. Known minus learned violations is +48.58 percentage points [44.56,52.61]. Frozen minus learned settlement is +$1,889 [$1,179,$2,599] despite worse CRPS (12.18 vs 9.76). The logged early/late risk is an average of chosen-action estimates, not a complete calibration diagnostic; even the known-risk arm updates unused estimates in the engine. No-audit is a different budget control, not an equal-budget design.

## 5. Monitor gains: structural information, targeting and behavior

![Positive gain accounting](figures/03_monitor_accounting.svg)

Let G+ be positive unilateral reporting gains and I inspection. Exposure E=sum((1−I)G+) equals raw positive gain minus recovery. Report the absolute E, reduction 1−E_design/E_random, recovery share recovered/raw, and incremental reduction relative to the fixed-q model. Ratios are undefined when denominators are zero (truthful controls). The aggregate ratios use ratios of configuration means, not means of seed-level ratios. Frozen reports compare targeting without induced changes in generator behavior.

In the initial joint homogeneous Bayesian-private population, D0 to Bayes-q reduces exposure by $9,321 (31.0%); $8,643 (92.7%) is accounted for by lower gross positive gain and $678 by additional recovery. This is an accounting decomposition, not causal proof of deterrence. Relative to random, D0 reduces exposure 11.7%, fixed-q 38.2%, Bayes-q 39.1%. Fixed-q to Bayes-q is an additional ~$292 or 1.4% of fixed-q exposure; original paired CI [−$574,−$9]. In the corrected fresh sample the incremental difference is −$119 [−$500,+$262], which does not establish superiority.

Frozen random reports: all monitors have the same gross gain $27,013. Random recovers 9.8%, D0 10.0%, D2 12.1%, fixed q 28.4%, Bayes q 28.3%. Bayesian minus fixed exposure is +$33 [−$41,+$107]. Fixed q can perform well without learning. It uses the stipulated two-point capability support and known reporting action set, along with a noisy reference and an expected-recovery objective. These are stronger assumptions than D0 uses.

Why fixed q is competitive against random stationary rivals: marginally P(q=b)=P(q=b+5)=1/2. Uniform independent deviations −5,0,+5 imply that ambiguous report l=b can arise from (q=b,delta=0) or (q=b+5,delta=−5) with equal probability; hence P(q=b+5|l=b)=1/2, exactly the fixed model's initial parameter. The same argument holds at l=b+5. The noisy reference still informs individual q, but there is less parameter bias to remove. Learning introduces finite-sample variance (MSE=bias²+variance). Common weather and targeted sampling complicate full conditional inference; the symmetry is marginal, not a claim of perfect specification given every available signal. Adaptive reporting changes P(l|q,history), thus P(q|l,history), making inspection learning potentially useful. Initial stationary-rivals private-Bayes exposure: fixed $18,621, Bayes $18,758, MLE $18,855. The fixed model is competitive, not a universal optimum.

## 6. Learning population and changing rivals

![Mixed population and strategy-change results](figures/04_adaptation.svg)

In fresh D0 arms with one, five or ten Bayesian private learners and remaining owners random, owner 0 settlement is $14,998, $13,555, $12,166 respectively; fleet exposure is $24,692, $28,424, $31,730. These are paired comparisons for one fixed focal owner, not average learner earnings or a general claim about all opponent mixtures. Other arms use truthful or fixed-strategic rivals.

With nine rivals switching from random to fixed (+5,−5) at window 26, discounted evidence (lambda=.9) reduces post-switch CRPS: private 21.76→12.79; public 21.53→11.24; empirical 22.66→14.58. Discounting old posterior weights is an adaptation heuristic, not static-parameter Bayes. In stationary D0 controls it mildly worsens CRPS. Monitor recency is not consistently beneficial. See the complete recency means and paired contrasts.

## 7. Weaker structural knowledge and noise

![Known capability classes versus broader conditional model](figures/05_monitor_structure.svg)

The broader monitor knows only q∈{l−5,l,l+5}, not the class-specific two-point physical support; MLE and Bayes estimate categorical probabilities using verified availability and reference likelihood. Under private Bayes generators, broad fixed, MLE, Bayesian exposure is $22,108, $23,017, $22,532 and MAE is 2.151, 1.646, 1.789 MW. Broad Bayesian versus fixed exposure +$424 [−$373,+$1,220]. Better availability predictions do not imply better inspection decisions. The known-class bars are nominal; the broad arms use corrected scoring, so their contrast is descriptive (not a strictly isolated support ablation). The known-class fresh nominal and corrected Bayesian policy vectors match for the relevant fixed/Bayes arms; the nominal MLE arm lacks a separately corrected counterpart.

A third capability type is introduced after window 25; original two-point monitor can fail on reports outside its support. A clipped-edge baseline and reference-based out-of-support fallback are explicitly implemented stress variants, not unchanged original monitors. The broad model continues to operate, although it assumes a known ±5 MW reporting deviation. Under doubled reference SD after 25, fixed and Bayesian availability MAE rise from 1.733 and 1.337 to 1.793 and 1.393 MW, respectively. Inverse-probability weighted learning yields worse MAE (1.540) and higher exposure in the tested case. Conditional selection assumptions, variance inflation and nominal noise misspecification remain concerns. Weighted/power updating is not an ordinary posterior.

## 8. What remains open

- **Decision optimality:** calculate evaluator-only counterfactual myopic regret with current rival reports, audit rule and budget, and oracle inspection recovery under matched paths. Current scoring assumes product interval marginals and approximates gain–audit dependence.
- **Learning dynamics:** distinguish risk calibration and avoidance traps from objective deterrence. Equalize initialization, feedback and exploration if causal attribution to algorithm is sought. Test longer horizons and equilibrium diagnostics separately.
- **Data realism:** synthetic two-point availability and fixed two-interval prices are not calibrated market data. Persistent weather tests are a limited improvement. Use historical block resampling of the existing wind-availability proxies and prices, or calibrated correlated continuous availability bounded by nameplate, preserving the explicit strategic reporting simulation. Neither was implemented here.
- **Uncertainty:** 12 fresh paired seeds, nominal unadjusted t intervals, multiple exploratory comparisons; further validation on prespecified holdouts is needed. No inference of actual market misconduct or full dynamic equilibrium.

## 9. Reproduction and data navigation

- [Original generator and joint experiments](../README.md), [generator means](../results/generator_means.csv), [joint means](../results/joint_means.csv).
- [Follow-up methodology](ROBUSTNESS_README.md); [analysis code](analyze_results.py).
- Complete arm means: [stress](results/stress_means.csv), [extra controls](results/extra_means.csv), [recency](results/recency_means.csv); [selected paired contrasts](results/paired_contrasts.csv).
- Compressed exact archived episode CSVs: [stress](results/stress_results.csv.gz), [extra](results/extra_results.csv.gz), [recency](results/recency_results.csv.gz). The analysis script reads them directly; the original runners regenerate uncompressed files. All 217 arms have 12 seeds; all audit counts and exposure identities pass the analysis assertions. SHA-256 checksums record archived bytes.

The principal contribution is not universal Bayesian superiority. The experiments distinguish statistical forecasting, structural information, decision quality, learning about sanctions and collective adaptation. In particular, the known-risk counterfactual qualifies earlier claims of deterrence, and the censored-feedback experiment provides stronger support for the finite-hypothesis Bayesian learner.
