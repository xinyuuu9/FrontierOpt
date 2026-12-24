# Q24. Decentralized Stochastic Bilevel Optimization

## Problem

There are \(N\ge 2\) agents. Agent \(i\) has access to its own stochastic functions and can communicate with its neighbors. Consider

\[
\min_{x\in\mathbb R^d}\Phi(x)
=f\bigl(x,y^\star(x)\bigr),\qquad
y^\star(x)\in\operatorname*{arg\,min}_{y\in\mathbb R^p}g(x,y),
\]

where

\[
f(x,y)=\frac1N\sum_{i=1}^N f_i(x,y),\qquad
g(x,y)=\frac1N\sum_{i=1}^N g_i(x,y),
\]

\[
f_i(x,y)=\mathbb E_{\xi_i}[F_i(x,y;\xi_i)],\qquad
g_i(x,y)=\mathbb E_{\zeta_i}[G_i(x,y;\zeta_i)].
\]

The distributions may differ across agents. The outer objective is not assumed convex. The lower problem is global: replacing its solution by separate local minimizers changes the task.

Design a decentralized algorithm and establish a finite-time convergence theory that explains how stochastic sampling, network connectivity, and heterogeneity affect its initial transient period and its subsequent convergence. The algorithm, analytic assumptions, parameter choices, and proof are to be supplied by the solver.

## Information and resources

An agent may sample its local data and evaluate available sample derivatives at its local query points. Permitted primitives are partial gradients of \(F_i,G_i\) and, when used, products of \(\nabla^2_{22}G_i\) or \(\nabla^2_{12}G_i\) with a supplied vector. State precisely which primitives the algorithm uses. Multiple derivative evaluations with a reused sample still count as multiple evaluations. First-order methods are permitted but are not mandatory.

Communication is restricted to edges of the stated network. Specify its connectivity model, any mixing operators, and the information available for tuning. Centralized gradient access, exact global averaging, exact inner minimization, and exact linear-system solutions are not free primitives. If a method needs such operations, implement them using the permitted resources and count their costs.

## Mandatory requirements

1. **A meaningful problem class.** State explicit, verifiable assumptions on the functions, solution mapping, stochastic oracles, heterogeneity, initialization, and network. Establish that \(y^\star(x)\) and the differentiable outer objective used in the theorem are well defined. The class must include genuinely coupled bilevel instances, heterogeneous agents, and nonzero sampling noise on noncomplete connected networks; it must not consist only of trivial or finitely enumerated instances. Any extra restrictions must be stated and will enter the assumption score. Assumptions that merely assert the desired conclusion or give access to an unknown solution do not satisfy this requirement.

2. **An executable algorithm.** Give updates or pseudocode, all auxiliary variables, initialization, sampling rules, communication operations, and admissible parameter choices. State the required knowledge of problem parameters and the horizon or target accuracy. Identify and bound approximation or solver errors introduced by the implementation.

3. **A complete convergence theorem and proof.** With \(\bar x_t=N^{-1}\sum_i x_{i,t}\), establish a nontrivial finite-time guarantee for

   \[
   \mathcal E_T=\frac1T\sum_{t=0}^{T-1}
   \mathbb E\bigl\|\nabla\Phi(\bar x_t)\bigr\|^2.
   \]

   An equivalent guarantee for a specified output is acceptable if its conversion to this criterion is justified. The bound must tend to zero for fixed admissible problem parameters as the budget increases. Expose the dependencies needed to assess the number of agents, connectivity, heterogeneity, conditioning, and any claimed improvement; identify the noise and initialization parameters hidden in constants. Derive a sufficient budget for \(\mathcal E_T\le\varepsilon\), where \(\varepsilon\) is a tolerance on the **expected squared gradient norm**. Neither a bound for the gradient norm nor a bound for its square may be substituted without conversion.

4. **Transient analysis.** Separate the leading stochastic term from the additional network, heterogeneity, and initialization terms. Derive a sufficient threshold after which the latter are controlled by the leading term, with its applicable parameter regime. If the method has no such regime, prove that fact for the stated bound and explain the obstruction. Parallel speedup and a shorter transient period are research targets, not additional eligibility gates. Distinguish a sufficient transient threshold from a necessary or optimal one.

5. **Complete resource accounting.** At the same target \(\varepsilon\), report per-agent derivative evaluations by primitive, sample draws, communication rounds, transmitted scalar words per edge, local arithmetic, and auxiliary storage. Include initialization, batches, inner iterations, approximation accuracy, and any required final processing. The virtual average \(\bar x_t\) may be used as an analysis output without claiming that an agent has computed it; producing a materialized global output requires its own communication accounting. A uniform random iterate may be used when its relation to \(\mathcal E_T\) is stated.

## Optional results

Lower bounds and necessity or optimality proofs are optional. The algorithm, finite-time upper bound, transient analysis and resource accounting remain mandatory. Charge per-step, setup and output overhead separately from a change in iteration budget.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

The nine items have equal weight. A covers function regularity, stochastic and heterogeneity conditions, and network conditions. B covers stochastic and parallel scaling, network effects and transient, and condition-number dependence. C covers communication, derivative and local work, and auxiliary storage. Each item earns 0 for an uncompensated loss, 10/3 for parity or no overall winner after comparison, 20/3 for a strict net improvement, or 10 for an attained and proved optimum. Jointly scored resources accept a proved optimal cost or cost tradeoff. Storage is scored separately.
