# Q03. Accelerated Proximal Methods with a Gradient-Controlled Hessian

Consider the convex composite optimization problem

$$
\min_{x\in\mathbb R^d} F(x)=f(x)+h(x),
$$

where $f$ is twice continuously differentiable and convex, and $h$ is proper, closed, convex, and possibly nonsmooth. Assume that

$$
\|\nabla^2 f(x)\|_{\mathrm{op}}\leq \ell(\|\nabla f(x)\|),
\quad \forall x\in\mathbb R^d,
$$

where $\ell:[0,\infty)\to(0,\infty)$ is continuous and nondecreasing.

Suppose $F$ admits a minimizer $x^\star$, and the initial point $x_0$ satisfies

$$
\|x_0-x^\star\|\leq R,\qquad F(x_0)-F^\star\leq\Delta_0,
$$

with known $R$ and $\Delta_0$. One first-order oracle call at $x$ returns $(f(x),\nabla f(x))$. The algorithm also has access to the proximal operator of $h$ and the curvature function $\ell$.
State which scalar operations on the given curvature function are available to the method and account for their cost separately from gradient and proximal calls.

**Problem.** Design a proximal first-order algorithm for this problem class, with acceleration as the research target. Establish a rigorous convergence guarantee and characterize the sharpest achievable iteration complexity for finding an $\varepsilon$-optimal solution, particularly its dependence on $\varepsilon$, $\ell$, and the problem parameters.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## Evaluation Rules

A correct, complete submission earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content also gives a total of 0. No reproduction target is designated for this problem. A proved non-accelerated rate or a result under stated stronger assumptions can earn credit.

**A. Assumptions and prior information** and **C. Algorithmic and oracle overhead** each earn 0 for an uncompensated loss, 10 for parity with the best-known applicable result fixed before release, 20 for a strict net improvement, or 30 for a proved optimum (in C, a proved optimal cost or cost tradeoff).

**B. Iteration complexity** earns 0 for a non-accelerated rate or an accelerated guarantee with an uncompensated loss in accuracy or leading curvature dependence, and 10 for the baseline leading rate with finite, accuracy-independent startup on each instance. A strictly better complete finite-time bound earns 20. This includes a new uniform startup bound at fixed problem parameters with the leading rate preserved. Proving the optimal complete bound on the original class earns 30.
