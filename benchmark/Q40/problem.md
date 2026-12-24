# Q40. Deterministic End-to-End Complexity of Adaptive Augmented Lagrangian Methods

## Problem setting

Solve the deterministic nonlinear equality-constrained composite problem

$$
\min_{x\in\mathbb R^n} f(x)+g(x)
\quad\text{subject to}\quad c(x)=0,
$$

where $f$ is continuously differentiable and possibly nonconvex, $c:\mathbb R^n\to\mathbb R^m$ is continuously differentiable and may be nonlinear, and $g$ is proper, closed, convex, and exactly proximable. Let $J(x)=Dc(x)$. You can query exact $\nabla f(x)$, $c(x)$, $J(x)$, and $\operatorname{prox}_{t g}(v)=\arg\min_z\{g(z)+\|z-v\|^2/(2t)\}$ for $t>0$. If your method uses function values or other auxiliary evaluations, specify their access and count them.

For an actual primal-dual output pair use

$$
\mathcal R(x,y)=\|c(x)\|+
\operatorname{dist}\big(-\nabla f(x)-J(x)^\top y,\partial g(x)\big).
$$

The method starts at $x_1\in\operatorname{dom}g$ with finite $y_1$ and a positive initial penalty independent of the target accuracy.

## Required result

1. Design or analyze a deterministic inexact augmented Lagrangian method. The penalty is nondecreasing and responds to observed feasibility progress. The dual trial uses $y_k+\beta_k c(x_{k+1})$, and a safeguard may be applied before the next inner solve. Give the updates, an implementable first-order inner solver, tuning, initialization, and stopping certificates. State which multiplier is returned.
2. Prove that the method returns $(x,y)$ with $\mathcal R(x,y)\le\varepsilon$ for every $\varepsilon\in(0,1]$ under the declared assumptions. Justify inner termination and the residual at the returned point. Any smoothness or boundedness used for a trial step must apply at the points needed by its proof.
3. Give a quantitative end-to-end work bound. Report outer iterations and counts of gradient, constraint, Jacobian, proximal, and any value evaluations, including initialization, all inner iterations and rejected trials, and the output test. For first-order and proximal work use the sum of these primitive counts and also give their breakdown. Report auxiliary arithmetic and peak storage separately, identifying any linear algebra or preprocessing.

Seek a smaller end-to-end complexity bound, weaker assumptions, or less auxiliary work. Proximal gradient and other first-order inner solvers are allowed. Additional conditions and valid weaker bounds remain admissible for the nonlinear nonconvex composite task.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and solver information), B (total primitive work at the returned residual) and C (auxiliary arithmetic and storage) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
