# Q34. Certifying the Outer Gradient from Primal and Dual Residuals

## Setting

Consider the nonconvex–strongly-convex bilevel problem

$$
\min_{x\in\mathbb R^{d_x}}F(x):=f(x,y^*(x)),
\qquad
y^*(x):=\arg\min_{y\in\mathbb R^{d_y}}g(x,y).
$$

Assume that $f$ is continuously differentiable and $g$ is twice continuously differentiable. For finite constants $l_{f,0},l_{f,1},l_{g,1},l_{g,2}\ge0$ and $\mu_g>0$, assume:

- $\|\nabla_y f(x,y)\|\le l_{f,0}$ for every $(x,y)$;
- $g(x,\cdot)$ is $\mu_g$-strongly convex for every $x$;
- $\nabla f$ and $\nabla g$ are jointly Lipschitz continuous in $(x,y)$ with constants $l_{f,1}$ and $l_{g,1}$, respectively;
- $\nabla^2g$ is jointly Lipschitz continuous with constant $l_{g,2}$.

Use Euclidean vector norms and spectral matrix norms, and write $\kappa_y=l_{g,1}/\mu_g$. Define

$$
\mathcal L(x,y,\lambda):=f(x,y)+\lambda^\top\nabla_y g(x,y),
\qquad \lambda\in\mathbb R^{d_y},
$$

and the unscaled residuals

$$
r_x:=\|\nabla_x\mathcal L(x,y,\lambda)\|,\qquad
r_y:=\|\nabla_y\mathcal L(x,y,\lambda)\|,\qquad
r_c:=\|\nabla_y g(x,y)\|.
$$

The multiplier is unrestricted. This is a theorem about stationarity transfer; no optimization algorithm or oracle implementation is prescribed.

## Required tasks

1. Justify existence, uniqueness, and the differentiability properties of $y^*(x)$ needed to differentiate $F$. Establish the equivalence between the bilevel feasible graph and the constraint $\nabla_y g(x,y)=0$, and derive the relevant derivatives of $F$ and $\mathcal L$.
2. Establish and prove a uniform quantitative bound on $\|\nabla F(x)\|$ in terms of $(r_x,r_y,r_c)$. State the complete dependence on the problem parameters, including any dimension dependence. A bound of the form $a r_x+b r_y+c r_c$ is admissible, but the coefficients must be finite, independent of $(x,y,\lambda)$ within the declared scope, and explicitly justified. Other forms are allowed if their guarantees can be compared under the same residual definitions. Do not assume exact lower-level feasibility or exact multiplier stationarity.
3. Derive sufficient residual tolerances for $\|\nabla F(x)\|\le\varepsilon$, for any $\varepsilon>0$, including the case of unequal residual tolerances. State the exact-stationarity implication and the quantifiers and parameter ranges of the approximate guarantee. A qualitative implication at zero residual does not replace the quantitative result.

Submit a self-contained proof. State any additional conditions or restrictions on the evaluation points or multipliers. Complete, nontrivial results under explicitly stronger conditions remain eligible, with their restricted scope reflected in scoring; relaxing conditions or improving the bound is a research target. All three tasks remain mandatory within the declared scope. A result restricted to exact feasibility alone does not complete Task 2.

An optimality or necessity proof is optional. It must specify the problem class, parameter budgets, residual convention, range of evaluation points, and comparison tolerance. A hard-instance subfamily may be used if it satisfies all relevant conditions. Cited results must be identified by source and version, with their relevant hypotheses, conclusion, and applicability explained.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (solution-map assumptions and scope), B (the two primal residual coefficients) and C (infeasibility amplification and tolerance conversion) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum.
