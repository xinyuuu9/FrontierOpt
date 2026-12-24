# Q19. Randomized Low-Rank Subspace Optimization

## Setting

Consider smooth nonconvex minimization over matrix blocks:

$$
\min_{x=(X_1,\ldots,X_N)} f(x),\qquad
X_\ell\in\mathbb R^{m_\ell\times n_\ell},\qquad
d=\sum_{\ell=1}^N m_\ell n_\ell .
$$

One stochastic first-order query at a chosen state $x$ returns all blocks $G_\ell(x;\xi)=\nabla_\ell F(x;\xi)$ for one fresh sample $\xi$. Use randomized subspaces under prescribed rank budgets

$$
1\le r_\ell\le p_\ell:=\min\{m_\ell,n_\ell\},\qquad
\delta_\ell=r_\ell/p_\ell .
$$

Each block update has rank at most $r_\ell$. Persistent gradient or optimizer statistics must fit the low-rank storage scale $O(\sum_\ell r_\ell(m_\ell+n_\ell))$, including bases and any retained residuals. The iterates themselves can be dense. Report temporary dense gradients and other workspace separately. Choose the subspaces and their refresh schedule.

## Standard Assumptions

$$
f(x_0)-\inf_x f(x)\le\Delta<\infty,\qquad
\|\nabla f(x)-\nabla f(x')\|_2\le L\|x-x'\|_2.
$$

For the history $\mathcal F_t$ before sampling at the chosen state $x_t$, assume

$$
\mathbb E[G_\ell(x_t;\xi_t)\mid\mathcal F_t]=\nabla_\ell f(x_t),\qquad
\mathbb E[\|G_\ell(x_t;\xi_t)-\nabla_\ell f(x_t)\|_F^2\mid\mathcal F_t]\le\sigma_\ell^2.
$$

Blocks from a single query need not be independent. State and justify any additional assumptions or stronger oracle access. The guarantee must cover stochastic nonconvex objectives. Account for the effect on scope and cost.
The declared class and inputs must leave a qualifying stationary output to be found. A method may return immediately on an instance whose initial point already meets the target.

## Task

1. Design a randomized low-rank method within the stated rank and storage budgets. Improving query complexity or the tradeoff among rank, refreshes and cost is a research goal.
2. Specify the updates, tuning inputs and output rule. For each $\epsilon>0$, give a finite run and prove, over both oracle and algorithmic randomness, that its output satisfies

   $$
   \mathbb E\|\nabla f(x_{\rm out})\|_2^2\le\epsilon^2 .
   $$

3. Optionally prove a lower bound, a necessary resource tradeoff, or a counterexample to a quantified claim. Identify the covered methods and budgets and quantify the gap to your upper bound on that scope.
4. Report dependence on $\epsilon,L,\Delta$, the noise budgets, block dimensions and ranks. For that same run, count stochastic-gradient queries, subspace constructions and refreshes, auxiliary arithmetic, and persistent and peak memory, including initialization and any work needed to obtain the tuning inputs.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release.

A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

An eligible submission scores $10+A+U+L_{\mathrm{match}}+C$ out of 100. An ordinary comparison earns 0 for an uncompensated loss, 10 for parity, the midpoint for strict net improvement, and full credit for an attained and proved optimum.

A (assumptions) and U (queries) each score 0, 10, 15 or 20. C (auxiliary costs) scores 0, 10, 20 or 30. A proved uncompensated overhead increase, including a fixed-factor increase at the same asymptotic order, earns C = 0. Full U credit requires a match up to universal constants over the evaluated range, including proper ranks. Full C credit requires proved optimal cost or cost tradeoff. Full A credit requires an attained and proved boundary on assumptions or information for the specified guarantee.

L is optional and adds 0, 10 or 20 points. Award 10 for an applicable quantitative limitation with partial coverage or a remaining polynomial gap. Award 20 for matching the submitted upper bound up to explicit logarithmic factors on a common domain including genuine rank reduction. At ordinary parity the total is 40, 50 or 60.
