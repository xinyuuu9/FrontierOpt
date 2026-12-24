# Q56. Full-Gradient Stationarity for a Subspace-Refresh Recursion

## 1. Setting

Consider smooth nonconvex matrix optimization

$$
\min_{W\in\mathbb R^{m\times n}} f(W),
\qquad f(W)\ge f_\star,
\qquad \Delta_0=f(W_0)-f_\star<\infty.
$$

The initialization $W_0$ is deterministic, and $f$ is $L$-smooth:

$$
\|\nabla f(W)-\nabla f(W')\|_F\le L\|W-W'\|_F.
$$

Let $\mathcal F_t^-$ contain the optimization history before sampling at step $t$. The stochastic-gradient oracle satisfies

$$
\mathbb E[\widehat G_t\mid\mathcal F_t^-]=\nabla f(W_t),
\qquad
\mathbb E[\|\widehat G_t-\nabla f(W_t)\|_F^2\mid\mathcal F_t^-]\le\sigma^2,
\qquad
\|\widehat G_t\|_F\le G\quad\text{a.s.}
$$

The variance and almost-sure bounds have different roles and must both be tracked. No convexity, PL condition, isotropic noise, gradient alignment, or low-rank-gradient assumption is imposed.

Fix $1\le r\le\min\{m,n\}$ and an integer refresh interval $\tau\ge1$. The baseline refreshes the left subspace by a thin top-$r$ SVD of the **current** stochastic gradient:

$$
P_t=\operatorname{TopSVD}_r(\widehat G_t)\quad\text{when }t\in\{0,\tau,2\tau,\ldots\},
$$

and sets $P_t=P_{t-1}$ otherwise. Ties may be resolved by any rule.

## 2. Given matrix recursion

Analyze the following full-parameter matrix recursion. Write every initialization and timing convention explicitly. Set

$$
R_t=P_t^\top\widehat G_t,\qquad
Z_t=\widehat G_t-P_tR_t.
$$

Initialize $M_{-1}=V_{-1}=\widetilde V_{-1}=0\in\mathbb R^{r\times n}$. At every step, with entrywise powers, maxima, products, and divisions,

$$
M_t=\beta_1M_{t-1}+(1-\beta_1)R_t,
$$
$$
V_t=\beta_2V_{t-1}+(1-\beta_2)R_t^{\circ2},
\qquad
\widetilde V_t=\max\{\widetilde V_{t-1},V_t\},
$$

$$
c_t=\frac{\sqrt{1-\beta_2^{t+1}}}{1-\beta_1^{t+1}},
\qquad
N_t=c_tM_t\oslash(\sqrt{\widetilde V_t}+\epsilon_{\rm ad}).
$$

It forms the current column ratios

$$
k_{t,j}=\frac{\|N_{t,:,j}\|_2}{\|R_{t,:,j}\|_2+\epsilon_{\rm ad}},
\qquad K_t=\operatorname{diag}(k_t),
$$

and updates

$$
W_{t+1}=W_t-\eta\bigl(P_tN_t+Z_tK_t\bigr).
$$

Here $\beta_1,\beta_2\in[0,1)$, $\epsilon_{\rm ad}>0$, and $\eta>0$. There is no norm-growth limiter or extra global direction multiplier in the baseline. A submission may analyze a precisely stated variant, but must first identify how it differs from this recursion.

## 3. Research Objective

Investigate whether the recursion in Section 2 converges under the assumptions above. Use a full-gradient stationarity criterion, for example

$$
\mathcal E_T=\frac1T\sum_{t=0}^{T-1}\mathbb E\|\nabla f(W_t)\|_F^2,
$$

or a clearly stated deterministic/noisy alternative. Your result must take an explicit position:

1. **If the baseline converges:** prove a finite-time bound, state all additional conditions, and derive its dependence on all parameters used by the stated recursion. Derive the best convergence rate obtainable from your bound by choosing $\eta$ and $\tau$ (and any other tunable hyperparameters), together with the corresponding iteration, oracle, and accuracy complexity.
2. **If the baseline does not converge:** give a concrete counterexample satisfying the stated oracle and objective assumptions, prove the failure, and then give a smallest justified modification within a declared comparison class and parameter regime that restores convergence. Prove the modified method and derive its best rate and hyperparameter dependence. Identify every recursion or timing change and justify any minimality claim against the declared alternatives.

Do not hide a dependence on $\sigma$, $G$, $\tau$, or a hyperparameter inside an $O(\cdot)$ constant when claiming a best rate. Clearly separate stochastic and deterministic regimes and state whether the rate is for an average iterate, a uniformly sampled output, or another explicitly defined output.

## 4. Counterexample and proof requirements

On the nonconvergence route, the failure construction and justified correction in Section 3 are both mandatory. On the convergence route, a counterexample to a stronger claim or to a conclusion obtained by dropping a stated condition is optional.

## 5. Resource accounting

Report costs for the original recursion and, when the chosen route uses a modified method, for that method.

* stochastic-gradient calls and any additional samples used for basis selection;
* the number of thin-SVD basis constructions, including initialization, and the declared dense or truncated SVD work and workspace;
* ordinary-step and refresh-step arithmetic, including projections, residual formation, moment updates;
* persistent optimizer state, stored bases, full parameter/gradient arrays, peak temporary workspace, and output storage separately;
* work and memory at the same declared horizon for each method analyzed, and at the target accuracy for each method with a proved convergence bound, using one compatible choice of $\eta,\tau$ and other hyperparameters; when the original recursion has no accuracy certificate, state that its cost to reach the target is uncertified.

## 6. Evaluation

The comparison baseline is the best-known applicable result fixed before release. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content also gives a total of 0. No reproduction target is designated for this problem. An eligible submission earns 10 base points.

A (assumptions and information) and B (the full-gradient guarantee) each earn 0 for an uncompensated loss, 10 for parity, 20 for a strict net improvement or 30 for an attained and proved limit in the admissible class. C (overhead) uses 0, 10, 15 and 20 on the same scale, with full credit for a proved optimal cost or cost tradeoff.

D adds 10 once for a verified counterexample under Section 4.
