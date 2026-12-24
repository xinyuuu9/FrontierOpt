# Q22. Coordinate Gradient Clipping for Strongly Convex Optimization

## 1. Research Objective

Study how gradient clipping gives provable optimization guarantees when stochastic gradients have a finite $\alpha$-moment for $1<\alpha\le2$, but may have infinite variance.

The requested result is a theorem about clipped stochastic-gradient methods.

Let $\mathcal F_{k-1}$ be the history before query $k$, including the choice of $x_{k-1}$. A query returns $g_k$ satisfying

$$
\mathbb E[g_k\mid\mathcal F_{k-1}]=\nabla f(x_{k-1}).
$$

No finite second moment is required when $\alpha<2$. One sampled gradient vector is one oracle call; batching, estimation of unknown parameters, and repeated calls must be charged.

## 2. Strongly convex objectives and coordinate moments

Let $\mathcal X=\prod_{i=1}^d[a_i,b_i]$ be a supplied nonempty compact box with $a_i<b_i$, and let $f$ be differentiable on a neighborhood of $\mathcal X$ and $\mu$-strongly convex on $\mathcal X$. Let
$x^\star\in\arg\min_{x\in\mathcal X}f(x)$ and $x_0\in\mathcal X$.
At queries in $\mathcal X$, assume

$$
\mathbb E[|g_{k,i}|^\alpha\mid\mathcal F_{k-1}]\le B_i^\alpha,
\qquad i=1,\ldots,d,
\qquad B_i\ge0.
$$

No smoothness or independence across coordinates is imposed in this setting. Define coordinate clipping by

$$
[\operatorname{CClip}_{\boldsymbol\tau}(g)]_i
=\operatorname{sgn}(g_i)\min\{|g_i|,\tau_i\}.
$$

All queries and the returned point must lie in $\mathcal X$. The algorithm may use coordinatewise Euclidean projection onto the given box.

Produce an output $\bar x_K\in\mathcal X$ with a proved bound on

$$
\mathbb E[f(\bar x_K)-f(x^\star)],
$$

and derive its query complexity for an objective-gap target $\delta>0$. Expose the role of $\|B\|_2$, $\alpha$, $\mu$, dimension, and any initialization or domain quantities.

The moment assumptions and strong convexity are required on the supplied box. The projected method may use its known endpoints.

## 3. Required submission

1. Specify the algorithm, initialization, thresholds, step sizes, tuning information, and output rule. Known parameter bounds are allowed as declared inputs. Charge the cost of estimating them when they are unknown.
2. Prove conditional bounds on the clipping bias and clipped second moment. Establish finite-time convergence and a target-accuracy query bound.
3. Justify the output averaging and, if projection is used, its effect on the objective-gap guarantee.
4. Explain how the coordinate moment vector affects clipping. In a global-clipping comparison, the comparator scales a nonzero gradient $g$ by $\min\{1,\tau/\|g\|_2\}$ and returns zero at $g=0$. Align the objective class, moment assumptions, accuracy, and output. Different upper bounds alone do not prove a lower bound or a separation.
5. Report per-query and cumulative non-oracle arithmetic, parameter and threshold storage, peak memory, averaging, and any projection or pilot-sample costs. Include storage for the supplied vector $B$.
6. State all assumptions, the full parameter dependence, and the scope of any extension. A worst-case query lower bound is optional. Support every optimality claim with a compatible proof or a justified transfer.

State the source, version, assumptions, conclusion, and applicability of each imported result.

The upper theorem must apply in arbitrary dimension to coordinate moment bounds that can differ, allow dependence across coordinates, and cover the stated heavy-tail range. Declare any other restrictions. A one-dimensional family may be used for a lower bound.

## 4. Scoring

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

A_S (assumptions), B_S (upper bound) and D_S (overhead) each earn 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 15 for a strict net improvement, or 20 for an attained and proved optimum. D_S accepts a proved optimal cost or cost tradeoff. The optional query lower bound C_S earns 0 if absent, weaker or inapplicable, 15 at the applicable reference level, 22.5 for a strict strengthening, or 30 for an attained and proved query limit.
