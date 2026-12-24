# Q04. Fixed-Penalty Augmented Lagrangian Methods

*An Open Research Task on Multiplier Boundedness and Complexity*

Consider the smooth nonconvex nonlinear equality-constrained problem

$$
\min_{x\in\mathbb{R}^n} f(x)\qquad\text{subject to}\qquad c(x)=0,
$$

where $f:\mathbb{R}^n\to\mathbb{R}$ and $c:\mathbb{R}^n\to\mathbb{R}^m$ are continuously differentiable and the feasible set is nonempty. Let $A(x):=[\nabla c_1(x),\ldots,\nabla c_m(x)]$.

Study the accuracy and cost achievable with a fixed penalty and the classical multiplier update below.

1. **Classical multiplier updates and boundedness.** Retain the update based on the true nonlinear constraint residual. For the deterministic problem, prove the stated uniform bound.

    $$
    \lambda_{k+1}=\lambda_k+\rho\,c(x_{k+1}),\qquad
    \sup_{k\ge0}\left\lVert\lambda_k\right\rVert\le C_\lambda<\infty.
    $$

    The fixed penalty $\rho>0$ and bound $C_\lambda$ must be independent of the target accuracy and iteration horizon. Derive multiplier boundedness from the algorithm and problem conditions, rather than assume it.

2. **Deterministic convergence and complexity.** Define the Karush-Kuhn-Tucker (KKT) residual

    $$
    \mathcal{R}(x,\lambda)^2
    :=\left\lVert\nabla f(x)+A(x)\lambda\right\rVert^2+\left\lVert c(x)\right\rVert^2.
    $$

    For every $\varepsilon\in(0,1)$, return an actual primal-dual iterate $(x_{k_*},\lambda_{k_*})$ with $\mathcal{R}(x_{k_*},\lambda_{k_*})\le\varepsilon$. Provide quantitative iteration and total first-order oracle bounds. Vanishing KKT residuals and full-sequence convergence under suitable additional conditions are further research goals.

3. **Extension to stochastic objectives.** For $f(x)=\mathbb{E}_\xi[F(x;\xi)]$, retain deterministic constraints and the same multiplier update. Return an actual iterate $(x_R,\lambda_R)$ satisfying

    $$
    \mathbb{E}[\mathcal{R}(x_R,\lambda_R)^2]\le\varepsilon^2
    $$

    Prove quantitative expected bounds for iterations, stochastic-gradient evaluations, constraint evaluations, and Jacobian evaluations. Count each sample-gradient evaluation, including evaluations that reuse a sample.

    Prove a bound on the stochastic multiplier sequence, uniform in the iteration index and independent of target accuracy and horizon. State its probabilistic meaning. A proved bound weaker than almost-sure boundedness satisfies this requirement.

Both deterministic and stochastic parts are required, including the stated iterate-accuracy guarantees, quantitative cost bounds, and multiplier boundedness. Complete quantitative bounds of different strengths are eligible. Existing algorithms may be used. The primal update, regularity assumptions, and proof techniques remain open. Provide explicit updates, precise assumptions, and proofs of the stated guarantees.
The assumptions may narrow the class. They must leave a primal–dual point meeting the required residual tolerance to be determined.

For the implementation-cost comparison in C, report each main operation’s peak work in one scheduled step, amortized work at a common horizon, and total work to the target. Include setup, failed attempts and restarts, use expected totals in the stochastic case, and report peak live storage.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## Evaluation Rules

A correct, complete solution to both the deterministic and stochastic problems earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

The remaining 90 points cover **A. Regularity, initialization and required information**, **B. Multiplier bounds and full complexity**, and **C. Per-step work and peak storage**. Each earns 0 for an uncompensated loss, 10 for parity with the best-known applicable result fixed before release, 20 for a strict net improvement at the same guarantee, or 30 for a proved optimum (in C, a proved optimal cost or cost tradeoff).
