# Q21. Global Gradient Clipping for Smooth Nonconvex Optimization

## 1. Research Objective

Study how gradient clipping gives provable optimization guarantees when stochastic gradients have a finite $\alpha$-moment for $1<\alpha\le2$, but may have infinite variance.

Let $\mathcal F_{k-1}$ be the history before query $k$, including the choice of $x_{k-1}$. A query returns $g_k$ satisfying

$$
\mathbb E[g_k\mid\mathcal F_{k-1}]=\nabla f(x_{k-1}).
$$

No finite second moment is required when $\alpha<2$. One sampled gradient vector is one oracle call; batching, estimation of unknown parameters, and repeated calls must be charged.

## 2. Smooth nonconvex objectives and global moments

Let $f:\mathbb R^d\to\mathbb R$ be differentiable, bounded below by $f_\star$, and $L$-smooth in Euclidean norm. Write $\Delta_0=f(x_0)-f_\star<\infty$. For every allowed adaptive query,

$$
\mathbb E[\|g_k\|_2^\alpha\mid\mathcal F_{k-1}]\le G^\alpha.
$$

This bounds the total stochastic gradient, not only the centered noise. Study global clipping

$$
\operatorname{clip}_{\tau}(g)
=\min\{1,\tau/\|g\|_2\}g,\qquad
\operatorname{clip}_{\tau}(0)=0,
$$

or a rigorously specified modification using the same oracle. The target is an output $x_{\rm out}$ with

$$
\mathbb E\|\nabla f(x_{\rm out})\|_2^2\le\varepsilon^2.
$$

Give a finite-time guarantee for general $\alpha\in(1,2]$, explain its degradation as $\alpha\downarrow1$, and verify the bounded-second-moment endpoint $\alpha=2$. Make the dependence on $L,\Delta_0,G,\alpha,d$, and $\varepsilon$ explicit.

## 3. Required submission

1. Specify the algorithm, initialization, thresholds, step sizes, tuning information, and output rule. Known parameter bounds are allowed as declared inputs. Charge the cost of estimating them when they are unknown.
2. Prove conditional bounds on the clipping bias and clipped second moment. Establish finite-time convergence and a target-accuracy query bound.
3. Specify the output law and prove the stated accuracy for the returned point.
4. If comparing global and coordinate clipping, align objective classes, moment assumptions, accuracy, and outputs. Different upper bounds alone do not prove a lower bound or a separation.
5. Report per-query and cumulative non-oracle arithmetic, parameter and threshold storage, peak memory, and the costs of forming the output, averaging, projection, and pilot samples whenever used.
6. State all assumptions, the full parameter dependence, and the scope of any extension. A worst-case query lower bound is optional. Support every optimality claim with a compatible proof or a justified transfer.

State any additional assumptions and tuning information. The required upper guarantee must cover the moment range in Section 2, including noise with finite α-moment and potentially infinite variance for 1<α<2. A narrower result may supplement that guarantee.

## 4. Scoring

The comparison baseline is the best-known applicable result fixed before release.

A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

An eligible submission scores $S_N=10+A_N+B_N+C_N+D_N$ out of 100. An ordinary comparison earns 0 for an uncompensated loss, 10 for parity, the midpoint for strict net improvement, and full credit for an attained and proved optimum.

A (assumptions), B (upper guarantee) and D (non-oracle overhead) each score 0, 10, 15 or 20. Full B credit requires matching the attainable query bound over the entire required moment range, including the second-moment endpoint. Full D credit requires proved optimal cost or cost tradeoff. Full A credit requires an attained and proved boundary on assumptions or information for the specified guarantee.

C is optional and adds 0, 10, 20 or 30 points. Award 10 for an applicable worst-case query lower bound increasing as accuracy tightens. Award 20 if it also quantifies a heavy-tail loss or matches the accuracy exponent of an attainable full-model bound on a nondegenerate interior interval. Award 30 for matching an attainable full-model upper bound there in all active principal parameters up to stated logarithmic factors. Ordinary parity gives 40 before this award.

For each imported result, identify its source and version and justify the assumptions, conclusion and transfer used here.
