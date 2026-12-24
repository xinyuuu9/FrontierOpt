# Q45. Unified Accelerated-Gradient Dynamics: Exact Reductions, Lyapunov Theory, and Order-Level Comparisons

## Problem setting
Let $f:\mathbb R^n\to\mathbb R$ be $L$-smooth and $\mu$-strongly convex, with $0<\mu<L<\infty$, minimizer $x^*$, optimal value $f_*:=f(x^*)$, and condition number $\kappa=L/\mu$.

The following five recurrences and their stated initializations are inputs to the problem.

## Supplied algorithmic input

Use the following update equations as the algorithmic input to the research task. Variables belonging to different methods are not to be identified with one another unless such an identification is derived as part of the solution.

### Recurrence I

Given $x^0\in\mathbb R^n$, use the canonical $1/L$ step:

$$
x^{k+1}=x^k-\frac{1}{L}\nabla f(x^k),\qquad k\ge 0.
$$

### Recurrence II

Initialize $y^0=x^0$. For $k\ge 0$,

$$
y^{k+1}=x^k-\frac{1}{L}\nabla f(x^k),
$$

$$
x^{k+1}
=y^{k+1}
+\frac{\sqrt\kappa-1}{\sqrt\kappa+1}\bigl(y^{k+1}-y^k\bigr).
$$

### Recurrence III

Let

$$
\rho=1-\frac{1}{\sqrt\kappa},
$$

and define

$$
(\nu,\lambda,\gamma,\delta)
=
\left(
\frac{1+\rho}{L},
\frac{\rho^2}{2-\rho},
\frac{\rho^2}{(1+\rho)(2-\rho)},
\frac{\rho^2}{1-\rho^2}
\right).
$$

With two initial momentum states $\xi^{-1},\xi^0\in\mathbb R^n$, for $k\ge 0$ define

$$
\xi^{k+1}
=(1+\lambda)\xi^k-\lambda\xi^{k-1}-\nu\nabla f(x^k),
$$

$$
x^k=(1+\gamma)\xi^k-\gamma\xi^{k-1},
$$

$$
z^k=(1+\delta)\xi^k-\delta\xi^{k-1}.
$$

When a single starting point is desired, use the standard zero-momentum initialization $\xi^{-1}=\xi^0=x^0$. Equivalently, this is the index-shifted version of the common convention $\xi^0=\xi^1=x^0$.

### Recurrence IV

Initialize $y^0=x^0$ and set

$$
\gamma=\frac{\sqrt{8\kappa+1}+3}{2\kappa-2}.
$$

For $k\ge 0$,

$$
y^{k+1}=x^k-\frac{1}{L}\nabla f(x^k),
$$

$$
x^{k+1}
=y^{k+1}
+\frac{1}{2\gamma+1}\bigl(y^{k+1}-y^k\bigr)
+\frac{1}{2\gamma+1}\bigl(y^{k+1}-x^k\bigr).
$$

### Recurrence V

Given $x^0,x^1\in\mathbb R^n$, for $k\ge 1$,

$$
x^{k+1}
=x^k
-\frac{1}{(\sqrt L+\sqrt\mu)^2}
\left(2\nabla f(x^k)-\nabla f(x^{k-1})\right)
+\frac{L}{(\sqrt L+\sqrt\mu)^2}\left(x^k-x^{k-1}\right).
$$



Use the five displayed recurrences and their stated initializations. Derive and justify the proposed common representation and any exact reductions you claim.

State identifications between different methods must be proved. An augmentation may carry redundant or cached information, but its reachable-state restriction must reproduce the claimed observable trajectory. Reindexing must preserve which gradient is evaluated at which point and which previous gradients are cached. Do not infer the oracle cost of an *adaptive* variant from that of a constant-parameter special case: additional directional-derivative or gradient information must be priced and justified in the stated oracle model.

## 3. Research Objective

Develop a **low-dimensional, one-new-gradient-per-iteration** first-order framework that realizes as many of the five supplied methods as possible on the full class of $L$-smooth, $\mu$-strongly convex functions. The task has three coupled parts.

### 3.1 Exact algorithmic reductions

1. Introduce the unified state, update equations, parameter domain, required initialization, and the gradient-evaluation point. Explain how one new gradient is sufficient, including any cached-gradient initialization cost.
2. Supply an explicit parameter and state-transformation table for **each method claimed to be covered**. Derive the original recursions algebraically, including $k=0$ or $k=1$ startup and the definitions of all observable iterates. A formal resemblance between characteristic polynomials or identical asymptotic rates is not an exact reduction.
3. Specify exactly which initializations are covered. In particular, do not equate recurrence III's arbitrary $(\xi^{-1},\xi^0)$ or recurrence V's arbitrary $(x^0,x^1)$ with a zero-momentum/special-start trajectory unless that restriction is stated. An augmented mapping need only be reversible on its reachable invariant states, but any loss of information must be disclosed.

A **complete core submission** must cover recurrence I and at least **two distinct accelerated methods** from recurrence II, recurrence III, recurrence IV, and recurrence V. Coverage of all five is a reference benchmark for the assumptions/coverage score, not a condition for receiving a base score. Methods not covered must be listed, with the obstruction or limitation of the chosen representation explained.

### 3.2 Shared Lyapunov analysis

From $L$-smoothness and $\mu$-strong convexity, derive one nonnegative Lyapunov function or a *small parameterized family* that applies to **at least two accelerated instances** of the same unified iteration. Prove:

- the interpolation/descent and strong-convexity inequalities actually used;
- a single one-step inequality with its parameter-dependent residual terms and clearly stated sign conditions;
- an explicit contraction $V_{k+1}\le r(\kappa)V_k$ with $0<r(\kappa)<1$, together with initialization constants and a deduction for a specified observable quantity (e.g., $f(x^k)-f_*$ or a squared distance);
- the extent to which the resulting rate is accelerated as $\kappa\to\infty$, and any failure of contraction outside the displayed parameter region.

For each covered method, identify whether the result is a **Q-linear Lyapunov contraction**, an **R-linear bound for a primal quantity**, or a **quadratic-only spectral rate**. State the observable and hypotheses, and do not silently exchange these notions. For benchmark matching, the principal requirement is the **same type of conclusion and the same asymptotic rate order**: for recurrence I, a factor of the form $1-\Theta(1/\kappa)$, and for accelerated cases, a factor of the form $1-\Theta(1/\sqrt\kappa)$, with constants independent of $\kappa$ in the claimed regime. Reproducing a specific paper's exact factor, prefactor, or Lyapunov coefficients is **not required**. A rate proved only for quadratics does not establish a full-class guarantee. Optional stronger results may cover more methods, a larger stability region, a better asymptotic dependence, or a principled new variant.

### 3.3 Structural explanation and cost

Identify the fast but potentially unstable part of the iteration and the mechanism that stabilizes it. Explain quantitatively which one-step inequality terms control their tradeoff. Distinguish a provable improvement of the convergence guarantee from a numerical or heuristic observation.

Count new first-order oracle calls, cached gradient evaluations, vector-valued state storage, and non-oracle vector operations. Startup costs and any auxiliary state must be included. Algebraic reformulations do not reduce runtime overhead unless an implementable schedule demonstrates the saving.

## 4. Required submission

Provide a self-contained mathematical argument with: (i) one precisely specified unified algorithm; (ii) a per-method exact-reduction and initialization table; (iii) a shared potential and full one-step proof; (iv) a table of convergence guarantees (exact factors or asymptotic rate orders), their metrics, and valid $\kappa$ ranges for every claimed instance; (v) the dynamical interpretation and implementation costs.

Statements imported from the literature must include the theorem's assumptions, conclusion, and a proof of applicability; a bare citation is insufficient. No numerical experiment, simulation, or computer-algebra verification substitutes for the requested mathematical proof (symbolic calculations may check an algebraic identity).

## 5. Evaluation rules

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

The eligibility threshold is recurrence I and at least two distinct accelerated recurrences, with the required shared analysis. Compare exact initialized reductions in A, contraction and observable guarantees of the same theorem type in B, and executable oracle, arithmetic and storage costs in C. For full credit, prove the boundary of achievable initialized coverage in A or a sharp bound of the claimed theorem type in B.

A, B and C are worth 30 points each. An uncompensated loss earns 0, parity earns 10, a strict net improvement earns 20, and a proved optimum earns 30.

Full credit in C includes a proved optimal cost or cost tradeoff.
