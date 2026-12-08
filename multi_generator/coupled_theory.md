# Coupled learning and safety-constrained surveillance

This note follows the single-generator statistical and scalar enforcement theory. It formalizes the two-owner experiments in [coupled.md](coupled.md). Statements below concern the stipulated model; no novelty or general equilibrium-convergence claim is made.

## 1. Timing and feasible information

Let H_t denote the joint pre-report history, including public context, privately known availabilities and announced monitor weights. Each owner uses only its own observable history and availability. Reports are simultaneous. Let J_t additionally include the chosen reports (and policy randomization when needed), so verification randomness remains fresh after conditioning. Conditional on J_t, each residual has independent Gaussian error across the two hours with covariance s_e^2 I; report actions and learning cannot alter that conditional law. Cross-owner independence is used for simulation draws, not the union bound. An audit reveals own q and the monitor already knows all submitted reports.

For owner i, a nonnegative score vector w_i=(w,1-w), w in [0,1], is selected from monitor pre-report information. Let u_i be its actual report increment, G_i the exact incremental settlement payoff at fixed rivals, and a_i the audit indicator. With alpha_i=0.025 and z=Phi^{-1}(1-alpha_i),

    beta_i(u,w)=Phi( w_i^T u / (s_e ||w_i||_2) - z ),
    Lambda_i(u,w)=p_N+(1-p_N) beta_i(u,w).

Here p_N=0.05 and all alarms are audited. Conditional on J_t the audit indicator has mean Lambda_i. The score need not be aligned with true private gains.

### Proposition 1. Conditional calibration under adaptive screening

If weights are predictable, nonzero and the conditional Gaussian law holds, then for a truthful owner the conditional alarm probability is alpha_i at every history. The probability of at least one false alarm among truthful owners in the current window is bounded by sum_i alpha_i, even when other owners misreport.

Proof. Under truth the standardized weighted residual is conditionally standard normal. Thresholding it yields alpha_i. For the set of truthful owners (fixed given J_t), apply the union bound and then take conditional expectations. This is a per-window statement; it does not control the probability of ever flagging a truthful owner over an indefinite horizon without a separate sequential allocation.

## 2. Predictable gain-weight estimation with selectively observed labels

Let C_i=c_i(q_i,S_i) be the vector of true local gains at truthful availability with rivals fixed. The audit reveals C_i; it is otherwise missing. Let A_i be the audit indicator and Lambda_i=Pr(A_i=1 | J_t). Then Lambda_i>=p_N>0. Since q and rivals determine u and the announced rule, Lambda_i can be computed from the audited record.

### Proposition 2. An unbiased audit-weighted estimating equation

    E[A_i C_i / Lambda_i | J_t] = C_i,
    E[A_i / Lambda_i | J_t] = 1.

Consequently, for any bounded pre-report monitor feature X, E[X A_i C_i / Lambda_i]=E[X C_i]. The naive audited-label target generally differs from the population target; within a public context it is E[Lambda_i C_i]/E[Lambda_i]. For bounded labels, the audit-weighted label has conditional second moment ||C_i||^2/Lambda_i, bounded by ||C_i||^2/p_N.

Proof. C_i and Lambda_i are J_t-measurable and E[A_i|J_t]=Lambda_i. The second-moment identity follows from A_i^2=A_i. Iterated expectations give the feature result. In contrast, conditioning on inclusion tilts the distribution by Lambda_i, which depends on private q, reporting action and monitor weights. The exponentially weighted stabilized ratio in the experiment is not itself exactly unbiased and does not converge to a fixed population target when the target is nonstationary. This result also does not apply when audit probabilities are misspecified or labels cannot be reconstructed.

For the fixed-population validation, c=18.75 only when q=S=20, otherwise zero. Thus first and second hour population targets are 18.75*(0.8)^2=12 and 18.75*(0.2)^2=0.75. First-hour audits are more likely when q=20; hence naive averaging over audited windows overweights positive first-hour gains. The validation quantifies that effect separately from closed-loop adaptation.

## 3. Stage regret under opponent prediction

For own type q, report action u and announced w, write the conditional expected incremental utility

    V_i(u;d,w)=(1-Lambda_i(u,w)) sum_h E_d[g_h(q_h,u_h,S_h)] - Lambda_i(u,w) f,

with V_i(0)=0. For this additive settlement and audit law, marginal distributions d_h suffice to compute V; rival-hour correlations do not affect this one-stage expectation. This sufficiency need not hold for nonlinear window payoffs, report-dependent joint audit laws, or continuation values.

### Proposition 3. A decision-focused error bound

For every action u let B_h(u) bound the range of g_h(q_h,u_h,S_h) over the feasible rival domain (zero when u_h=0). Let d_h and d'_h be true and predicted marginal distributions. Then

    |V(u;d,w)-V(u;d',w)|
       <= (1-Lambda(u,w)) sum_h B_h(u) TV(d_h,d'_h).

If the owner chooses u_hat to maximize V under d', and u_star maximizes it under d, its regret is at most the sum of the two right-hand sides for u_star and u_hat, and hence at most 2 max_u sum_h B_h(u) TV(d_h,d'_h).

Proof. The difference of expectations of a bounded function is at most its range times total variation distance. The audit term is independent of the rival distribution conditional on u,w. Add and subtract the two predicted utilities and use the maximizing property of u_hat. This provides a direct bridge between statistical prediction and economic quality. It is a one-stage bound, not a learning rate theorem. In particular, errors may change a near-indifferent action while leaving regret small.

## 4. Uniform deterrence with learned weights

For fixed fine f, define the safe-screen set

    W_f={w: for every admissible (q,S,u!=0),
              (1-Lambda(u,w)) G(q,S,u) - Lambda(u,w) f <= 0}.

Equivalently, with positive Lambda,

    f >= F(w)=max_{q,S,u!=0} G(q,S,u)(1/Lambda(u,w)-1).

The maximum is over a bounded finite domain here. In a continuous model use supremum and the exact nonlinear gain, or a valid upper envelope from the single-generator concavity lemma.

### Proposition 4. Learning-independent stage guarantee

If at every window the monitor chooses a predictable weight in W_f, truth is a weak stage best response for every owner against every admissible realized rival report profile, irrespective of the belief-update or decision-learning algorithm. If f>F(w) for all permitted weights, truth is strict. The result holds conditional on each history, and therefore after averaging over any beliefs about the other owners.

Proof. By the definition of W_f the conditional expected incremental payoff of each nonzero report is nonpositive, pointwise in q,S,u. Strict inequality in the fine implies strictly negative utility because Lambda>0. Take expectations over rival reports and histories without changing the inequality. The assertion compares unilateral current reports holding contemporaneous rivals fixed (simultaneous move). It does not constrain exogenous exploratory actions or guarantee optimal dynamic truthfulness when reports change future rewards.

### Proposition 5. Exact safe interval in the symmetric two-hour benchmark

Let u in {(0,10),(10,0),(10,10)}, q_h in {10,20}, S_h in {10,20,30}. Exact enumeration gives maximum gains 150,150,300 USD respectively; these maxima are jointly feasible for the corresponding action. The worst-case threshold is therefore

    F(w)=max(150*(1/Lambda((10,0),w)-1),
             150*(1/Lambda((0,10),w)-1),
             300*(1/Lambda((10,10),w)-1)).

It is symmetric around w=0.5 and nonincreasing on [0,0.5]. Hence equal weights minimize the worst-case fine over nonnegative normalized linear scores; a symmetric safe interval exists iff f>=F(0.5), and any learned candidate can be projected into it.

Proof. On [0,0.5] the smaller coordinate has normalized signal w/sqrt(w^2+(1-w)^2), which increases with w; the other coordinate has larger signal, so the weak-coordinate 150 USD requirement dominates the other single-coordinate requirement. The two-hour signal 10/(s_e sqrt(w^2+(1-w)^2)) also increases with w on this interval. Lambda increases with the signal, so both binding candidates decrease. Symmetry gives the second half. The conclusion concerns this class of linear tests and symmetric finite uncertainty set, not all possible statistical tests or a general correlated covariance.

Using SD=5, p_N=0.05, p_A=1 and alpha=0.025, independent SciPy enumeration gives F(0.5)=307.334062, F(0.2)=1136.287705, F(0.36)=579.938047 USD. At f=600 the safe interval is approximately [0.352666,0.647334]. We implement the slightly narrower interval [0.36,0.64] to provide a strict margin. At f=250 no linear weight of this form gives uniform stage deterrence; the fact that pure Bayesian stage equilibria are truthful under equal weights is a different, belief-dependent statement.

This is the core design distinction: learning a gain estimate and certifying a screen against economically feasible deviations are separate operations. The projected policy retains predictable adaptive estimation and a pointwise certificate; it is not necessarily optimal for expected detection or audit cost.

## 5. What is still open

Stage deterrence does not establish dynamic deterrence. A report may alter the opponent posterior, future monitor weights, or budget. If a valid bound B on the conditional expected continuation advantage of any current deviation is known, replace the safe inequality by (1-Lambda)G-Lambda f+B<=0, as in the earlier note. Deriving nontrivial continuation bounds, especially under a scarce audit budget, is open. Uniform stage screening cannot by itself imply convergence of beliefs or policies; the simulations are finite-horizon myopic learning experiments. Extending the safe-screen characterization to heterogeneous owners, correlated residuals, mixed signs and report-dependent physical redispatch, and checking novelty against robust detection and learning-in-games literature, remain future work.
