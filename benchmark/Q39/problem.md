# Q39. Outer Complexity of Adaptive Augmented Lagrangian Methods

## Problem setting

Consider

$$
\min_{x\in\mathbb R^n} f(x)+g(x)
\quad\text{subject to}\quad c(x)=0.
$$

Here $f$ is continuously differentiable and possibly nonconvex, $c:\mathbb R^n\to\mathbb R^m$ is continuously differentiable and may be nonlinear, and $g$ is proper, closed, and convex, possibly nonsmooth or extended-valued. Write $J(x)=Dc(x)$, with constraints indexed by rows. Define the residual

$$
\mathcal R(x,y)=\|c(x)\|+
\operatorname{dist}\big(-\nabla f(x)-J(x)^\top y,\partial g(x)\big).
$$

An outer iteration calls a certified inexact solver for $f+g+y^\top c+(\beta/2)\|c\|^2$, at a positive tolerance chosen by the method. The solver must return a point and a verifiable certificate of subproblem stationarity at that tolerance. You may specify this solver by its input-output contract. The outer loop may use exact values and first-order information to verify its decisions. Start with $x_1\in\operatorname{dom}g$, a finite $y_1$, and a positive initial penalty independent of the target accuracy.

## Required result

1. Specify an inexact augmented Lagrangian method with a nondecreasing penalty that adapts to observed feasibility progress. Form the full dual trial $y_k+\beta_k c(x_{k+1})$. A safeguard for the multiplier used in the next subproblem is allowed. State the penalty rule, inner tolerances and certificates, required regularity, known constants, and the multiplier used in the output test.
2. For every $\varepsilon\in(0,1]$, prove an explicit bound on the number of outer iterations to return an actual pair $(x,y)$ with $\mathcal R(x,y)\le\varepsilon$. The bound must hold for every trajectory admitted by your assumptions and solver contract. Quantify penalty growth and the inner accuracy requested. Account for possible runs that terminate with little penalty growth and runs that need repeated increases.
3. Count every outer subproblem invocation, including any retries or final certificate call. Report additional oracle work outside the subproblem solver, multiplier safeguards, and storage. The complexity of implementing the inner solver is optional for this task.

Seek a short outer bound with feasible progress-based penalty decisions and without requiring an accuracy-dependent large initial penalty. Stronger stated assumptions or weaker quantitative bounds remain admissible within the adaptive augmented Lagrangian setting. Describe the scope of any conditional guarantees.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and solver information), B (outer invocations, peak penalty and inner tolerances) and C (outer overhead) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
