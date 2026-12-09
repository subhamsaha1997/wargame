# Theory following the single-generator–monitor benchmark

## 1. A minimal multi-generator reporting game

Let owner i's physical availability be q_i, report l_i, and S_i = sum_{j != i} l_j. Use proportional scheduling

    k_i(l_i,S_i) = min(l_i, K l_i/(l_i+S_i)),
    x_i(l_i,S_i) = min(q_i,k_i(l_i,S_i)).

A positive-margin owner's incremental exact settlement gain is G_i(l_i,S_i) = M_i[x_i(l_i,S_i)-x_i(q_i,S_i)]. Other report-dependent charges and enforcement are separate terms in utility. Simultaneous reports are based on owner-specific histories, not contemporaneous rival reports. The market clears after reports; the monitor's verification reference uses new information. The single-generator payoff is recovered by fixing the rival aggregate.

### Proposition 1 (Aggregate sufficiency and dominance)

For a one-hour price-taking payoff with charges that depend on rivals only through S_i, any two rival action profiles with the same sum induce the same payoff and own accepted schedule. If M_i >= 0 and there are no report-dependent charges or penalties, the maximal report is weakly dominant. For M_i <= 0, the minimal report is weakly dominant.

Proof. The payoff factors through S_i; k_i and x_i are nondecreasing in l_i. Multiplication by the margin gives the monotonicity. This is a stage result; future information or rival responses can distinguish current actions and individual opponents.

### Proposition 2 (A contractive reporting game)

In the symmetric report-charge environment q=20, K=30, M=50, l_i in [20,40], and charge 12(l_i-20), the realized export equals 30 l_i/(l_i+S_i), including the saturation endpoint. The unique continuous best response is

    B(s) = clip(sqrt(125 s)-s, 20, 40).

The simultaneous best-response mapping on [20,40]^2 is a contraction in sup norm with factor at most 1/4, so it converges globally to (31.25,31.25). The five-point report grid instead has the strict dominant action 30 and unique equilibrium (30,30).

Proof. The second derivative of the revenue term is negative, and the interior first-order condition is 1500 s/(l_i+s)^2=12. The unclipped derivative in s is sqrt(125)/(2 sqrt(s))-1, with absolute value at most 1/4 on [20,40]; clipping is nonexpansive. Banach's fixed-point theorem gives uniqueness and convergence. By symmetry the fixed point solves l=1500/(4*12)=31.25. The grid assertion follows by comparing the five possible payoffs for every rival grid action (included in results/multi-generator/summary.json). This theorem concerns best response with observed rival actions, not Q-learning with partial information.

### Proposition 3 (Exact cycles from a shared congestion charge)

For the congestion game q=20, K=30, M=50, reports in [10,40], and charge 50(l_i+l_j-30)_+ per owner, the unique best response is

    B(s) = clip(30-s,10,20).

After one simultaneous update, both actions lie in [10,20]. On this square, the map is F(a,b)=(30-b,30-a), so F^2 is the identity. Every point with a+b=30 is a Nash equilibrium; every other point on the square is on a period-two orbit. Sequential updates (one owner then the other) reach equilibrium in one sweep from the full box.

Proof. Below congestion, the export increases at unit slope up to q. Above congestion, its marginal revenue is strictly less than 50 while the congestion charge has marginal cost 50. Thus the optimum occurs at the congestion boundary when feasible and below the physical cap, or at the nearest relevant bound. Substitution yields F^2 and the sequential result. The finite grid inherits these properties. This is an explicit equilibrium-versus-update-order result; no numerical convergence assumption is needed.

## 2. Partial market feedback

### Proposition 4 (Exact observation and censoring)

For a positive report l, observing the accepted schedule k identifies S=K l/k-l when 0<k<l. If k=l it identifies only S<=K-l. A zero report gives no information via this observation.

If the owner observes only x=min(q,k), q>0, l>0, then x<min(q,l) identifies S=K l/x-l. If x=min(q,l)>0, it supplies S<=K l/min(q,l)-l. If q=0 or l=0, x=0 is uninformative. Additional observed fees or aggregate publications can change these conclusions. With noisy feedback these are likelihoods rather than exact identifications.

Proof. Invert the proportional allocation in the binding, uncapped case. In the capped case k>=x and l>=x, so K l/(l+S)>=x. These are equivalent to the inequalities above. The focal owner's report determines the observation threshold, making information endogenous to action.

### Proposition 5 (Self-confirming wrong beliefs)

For the two fixed stochastic types in experiment 2, the wrong-type prior 0.95 induces greedy request 10 MW. Both rival reports 10 and 20 give full acceptance, so the likelihood ratio equals one and the posterior remains unchanged indefinitely. Yet the true expected optimal report is 20 MW, with payoff 925 instead of 500 USD per round.

Proof. For the initial predictive mixture, P(S=20)=0.1+0.8(0.95)=0.86. Enumerating payoffs shows that 10 uniquely maximizes expected utility. Under either type the schedule equals the requested 10 for this action. Bayesian updating therefore leaves the prior unchanged, and induction gives the result. Under the true type, the expected payoff of 20 is 0.9*1000+0.1*250=925.

If independent exploration has constant positive probability and samples the entire action grid, informative observations occur infinitely often almost surely. Every action >=15 distinguishes the two possible rival reports in this example. The informative rival samples are independent with the true type's distribution (actions chosen before the draw). Their log likelihood ratio has strictly positive expected log evidence for the true type, equal to the corresponding KL divergence. Hence the posterior on the true type tends to one almost surely. This consistency statement relies on the stationary, correctly specified two-type model and persistent exploration, not on simultaneously adaptive opponents.

## 3. Repeated-game learning and coordination

The report-charge stage game has truthful joint payoff (750,750), deviation payoff 780 against a truthful rival, and strict dominant-strategy Nash payoff (630,630). Thus the standard repeated-game incentive condition for sustaining the joint optimum by credible reversion to the stage Nash outcome is discount >= (780-750)/(780-630)=0.2. This establishes theoretical feasibility of repeated-game coordination in the synthetic game, not that a learning algorithm finds it or that it is unlawful collusion.

For a frozen stationary policy profile with previous report pair as state s, evaluate the policy's discounted value V_i and optimal unilateral response W_i against the fixed rival policy:

    V_i(s)=U_i(pi_i(s),pi_j(s))+gamma V_i(s'),
    W_i(s)=max_a [U_i(a,pi_j(s))+gamma W_i(s'_a)].

The operators are contractions for gamma<1. The diagnostics compute (1-gamma)(W_i-V_i), first on recurrent states and then on all 25 states. Zero all-state gap verifies no profitable unilateral policy deviation in this fully observed finite repeated game. A zero on-path gap alone does not establish sequential rationality off path. A high recurrent joint payoff does not establish equilibrium or anticompetitive conduct.

The experiment shows how sensitive the conclusion is to evaluation: 21/50 longer memory-one runs pass the approximate on-path above-Nash diagnostic, but 0/50 pass the all-state one. A high-payoff memoryless policy with no response to history is not supported by repeated-game incentives; the simple myopic sample-average baseline reaches stage Nash in 96/100 runs. This motivates studying convergence, coverage and equilibrium diagnostics before inferring coordination.

## 4. Learning-independent monitor guarantee

Fix one hour and overstatement u_i>=0. Condition on joint pre-report information, including all agents' histories and available randomized policy actions when necessary. The verification error is centered Gaussian with SD s_e>0, and its conditional law is unaffected by the vector of reports. The monitor runs a one-sided residual test at level alpha_i; for u_i>0,

    beta_i(u_i)=Phi(u_i/s_e-z_(1-alpha_i)).

For audit on every alarm, no audit friction, exact disgorgement of G_i and a fixed fine f_i, the expected incremental stage payoff relative to truthful reporting, holding the contemporaneous rivals fixed, is

    G_i(u_i,S_i) - beta_i(u_i)[G_i(u_i,S_i)+f_i].

### Proposition 6 (Uniform stage deterrence)

With bounded report domain and nonnegative margins, let the admissible rival aggregate set be S_i in C_i. Define

    f_i^* = sup_{S_i in C_i, u_i>0 feasible}
            max(0,G_i(u_i,S_i)[1/beta_i(u_i)-1]).

Then f_i>=f_i^* makes truth a weak stage best response uniformly over these rival reports, irrespective of the generators' learning algorithms. A strict margin in the inequality ensures strict preference for truth on positive-gain deviations; any zero-gain positive report is also strictly worse if the fine is positive. Bonferroni allocation sum_i alpha_i<=alpha_fleet controls the fleet honest-point alarm rate without cross-owner independence.

Proof. Divide the inequality for nonpositive expected incremental utility by beta_i>0 and maximize over the stipulated feasible domain. The result is pointwise in realized rival reports; it remains valid after expectation over any learned rival beliefs. Bonferroni follows by the union bound. Conditional calibration is required; adaptive actions cannot predict the verification error.

An analytic sufficient fine follows from the single-generator concavity lemma. For q_i>0 and fixed positive margin, the positive marginal gain at truth satisfies

    c_i(S)=M_i K S/(q_i+S)^2 * 1{q_i+S>K}
          <= M_i K/(4 q_i).

Consequently G_i(u,S)<=c_max u, and

    f_i^* <= s_e c_max sup_{0<mu<=u_max/s_e}
             max(0,mu[1/Phi(mu-z_(1-alpha_i))-1]).

In the one-hour fee-free benchmark, c_max=18.75 USD/MW, s_e=5 MW, alpha_i=0.025. The continuous envelope gives 603.06 USD; exhaustive exact grid maximization gives 411.12 USD at l=25, S=20. The gap reflects discretization and concavity, not an error in the scalar formula. The envelope remains valid over all nonnegative rival aggregates, even outside the numerical grid.

For the full two-hour monitor ablation, direct finite payoff enumeration proves strict stage dominance of truth; for the deliberately omitted hour it proves strict dominance of the corresponding overstatement profile. This connects the observed adaptive behavior to the existing misspecified-weight mechanism without assuming any particular learner discovers the exact best response.

### Limitation: stage guarantees are not dynamic equilibrium guarantees

Today's report may change tomorrow's rival policies, information, prices, or audit budget. A uniform stage guarantee alone does not imply optimal dynamic truthfulness. If the conditional expected continuation advantage of a deviation (relative to truth) is bounded above by B>=0 in money, a sufficient stage-plus-continuation condition is

    f_i >= sup_{S_i,u_i>0} max(0,(G_i(u_i,S_i)+B)/beta_i(u_i)-G_i(u_i,S_i)).

This follows by adding B to the expected stage payoff difference before dividing by beta. With a valid continuation bound at every history, a finite-horizon one-deviation argument can establish truthfulness; establishing a useful B for adaptive rivals and an audit-budget state is an open task. With B=0 the pointwise single-window formula is recovered. The result is a sufficient condition, not a solved Bayesian dynamic equilibrium.

## 5. Next proof and experiment targets

1. Extend aggregate sufficiency to sufficient beliefs over future aggregate requests, specifying when individual latent states matter.
2. Analyze convergence of coupled beliefs and best responses, including self-confirming equilibria, under action-dependent censoring. The fixed-opponent consistency proof is not sufficient.
3. Establish quantitative regret/decision-loss bounds under misspecified opponent models, and distinguish stage convergence from recurrent-policy equilibrium.
4. Replace the deliberate monitor-coverage ablation with predictable uncertain gain weights and joint multi-owner false-alarm/audit allocation. Include independent verification and continuation effects explicitly.
5. Add heterogeneous wind and price inputs, then battery states and endogenous settlement only after the synthetic proofs and diagnostics are stable.

These are proposed directions rather than novelty claims. The above propositions are derived for this benchmark and should be checked against existing potential-game, partial-monitoring, self-confirming-equilibrium and repeated-game literature before positioning a paper.
