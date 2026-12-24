# Q60. Rank-Sensitive First-Order Complexity on the Stiefel Manifold

## Setting

Consider smooth nonconvex minimization over the standard Stiefel manifold with the metric induced by the ambient Frobenius inner product:

$$
\min_{X\in\mathcal M} F(X),\qquad
\mathcal M=\operatorname{St}(n,r)=\{X\in\mathbb R^{n\times r}:X^\top X=I_r\},\qquad
2\le r\le n.
$$

For a prescribed $X_0\in\mathcal M$, a deterministic algorithm first queries $X_0$ and may then query any $Q\in\mathbb R^{n\times r}$, feasible or not. One query returns $(\widetilde F(Q),\nabla\widetilde F(Q))$. Every reply comes from one fixed smooth ambient extension $\widetilde F$ of $F$, and every query is charged. The feasible output need not be a queried point.

## Standard Assumptions

$$
\widetilde F\in C^\infty(\mathbb R^{n\times r}),\qquad
F=\widetilde F|_{\mathcal M},\qquad
\sup_{X\in\mathcal M}\|\operatorname{Hess}F(X)\|_{\mathrm{op}}\le L,\qquad
F(X_0)-\inf_{\mathcal M}F\le\Delta .
$$

The smoothness budget is intrinsic. No quantitative smoothness or growth bound is imposed away from $\mathcal M$. Justify any additional conditions and state their effect on the problem or algorithm class.

## Research Objective

1. Determine how the worst-case query complexity of finding a feasible $Y$ with

   $$
   \|\operatorname{grad}F(Y)\|_F\le\epsilon
   $$

   depends on $n,r,L,\Delta,\epsilon$. In particular, identify when rank changes the complexity and in which parameter regimes.
2. Give a deterministic method and a proved upper bound, and establish an applicable lower bound or a rigorous obstruction that narrows the possible complexity. Seek matching bounds in the same setting and quantify any remaining gap. A refutation of a proposed rate must establish a corrected bound or limitation and address both the upper and the lower side of the task.
3. State dimension thresholds and accuracy regimes. Account for all objective-oracle calls and report the method's feasibility operations, auxiliary arithmetic, and memory separately from query complexity.

The comparison baseline is the best-known applicable result fixed before release. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. An eligible submission earns 10 base points.

A (assumptions and scope), U (upper query bound) and L (lower bound and its agreement with the upper bound) each earn 0 for an uncompensated loss, 20/3 for parity, 40/3 for a strict net improvement or 20 for a proved limit. Full A requires a sharp scope boundary. Full U requires an attained sharp upper bound up to universal constants across the claimed regime. Full L allows a justified logarithmic matching gap. A qualifying obstruction alone can satisfy the lower-side requirement and earn L = 0.

C (implementation overhead) earns 0 for an uncompensated increase, including a verified fixed-factor increase, 10 for parity, 20 for a strict net saving or 30 for a proved optimal cost or cost tradeoff.
