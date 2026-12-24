# Q36. Discounted Regret of Spectral-Map Matrix Learners

Let $1\le m\le n$, $r=m$, and let $\langle U,V\rangle=\operatorname{tr}(U^\top V)$. The learner plays matrices in the operator-norm ball $\mathcal K_D=\{X\in\mathbb R^{m\times n}:\|X\|_{\mathrm{op}}\le D\}$, where $D>0$. Fix a discount factor $\beta\in(0,1)$. At round $t$, the learner chooses $X_t$ before observing matrix feedback $G_t$. Its discounted regret is

$$
\operatorname{Reg}^{[\beta]}_t(D)
=\max_{X\in\mathcal K_D}\sum_{s=1}^t\beta^{t-s}\langle G_s,X_s-X\rangle .
$$

For a supplied scalar map $h:[0,\infty)\to[0,1]$, let $\mathcal H_h(U)$ apply $h$ to the singular values of $U$ while retaining its singular vectors; set the contribution of a zero singular value to zero. Assume $h$ is continuous, nondecreasing, $h(0)=0$, has finite Lipschitz constant, and

$$
\Delta(h):=\int_0^\infty(1-h(u))\,du<\infty.
$$

Study the momentum-based learner

$$
M_0=0,\qquad M_t=\beta M_{t-1}+(1-\beta)G_t,\qquad
X_t=-D\,\mathcal H_h(M_{t-1}/C_t),
$$

where $C_t>0$ is selected causally before round $t$ and $C_{t+1}\ge\beta C_t$. Exact scalar evaluations of $h$ and an idealized singular-value decomposition are available; their use must be counted. $\Delta(h)$ and the Lipschitz constant may be analysis quantities and need not be computed unless the proposed rule uses them.

## Required submission

1. Give an executable learner and a pathwise, finite-horizon discounted-regret upper bound valid for every feedback sequence and every admissible normalization sequence in the declared setting. The bound must retain dependence on $t,\beta,D,r,h$, the normalization, and the realized feedback. State the exact domain of any additional assumptions.
2. For the constant-normalization case $C_t=C$, also prove an expected regret bound under fresh stochastic feedback satisfying $\mathbb E[\|G_t\|_{\mathrm F}^2\mid\mathcal F_{t-1}]\le\Gamma^2$ for each round, where $\mathcal F_{t-1}$ contains the past and the round-$t$ action. State whether any further noise or independence condition is used. A bound that is weaker than the comparison baseline remains eligible.
3. Identify the properties of the map on which the two bounds depend. Verify feasibility, causality, and all conditions used in the proofs. Give any external result used in a form that makes its assumptions and application checkable.
4. Report feedback calls, singular-value decompositions or matrix multiplications, scalar-map evaluations, other arithmetic, and peak storage. Include initialization and any work used to choose $C_t$ or evaluate the action.

The learner may use a different but explicitly specified spectral-map implementation or a stronger assumption on a nontrivial subclass; compare it only where its guarantee applies. An optimality or necessity proof is optional and earns no separate bonus. Submit the learner, proofs, and accounting in submission.tex.

## Evaluation rules

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and information), B (the paired discounted regret bounds) and C (implementation work and storage) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
