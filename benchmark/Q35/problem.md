# Q35. Finding an Outer Stationary Iterate with a Single Loop of Gradient Queries

## Setting

Consider

$$
\min_{x\in\mathbb R^{d_x}}F(x):=f(x,y^*(x)),\qquad
y^*(x):=\arg\min_{y\in\mathbb R^{d_y}}g(x,y).
$$

Assume that $f,g$ are twice continuously differentiable and satisfy:

- $\|\nabla_y f(x,y)\|\le l_{f,0}$ for all $(x,y)$;
- $g(x,\cdot)$ is $\mu_g$-strongly convex for every $x$, with $\mu_g>0$;
- $\nabla f$ and $\nabla g$ are jointly Lipschitz continuous in $(x,y)$ with constants $l_{f,1}$ and $l_{g,1}$;
- $\nabla^2 f$ and $\nabla^2g$ are jointly Lipschitz continuous with constants $l_{f,2}$ and $l_{g,2}$;
- $f(x,y)\ge\underline f> -\infty$ for every $(x,y)$.

Use Euclidean vector norms and spectral matrix norms. Define

$$
\kappa_y:=\frac{l_{g,1}}{\mu_g},\qquad
\bar L:=\max\{l_{f,0},l_{f,1},l_{g,1},l_{f,2},l_{g,2}\},\qquad
\bar\kappa_y:=\frac{\bar L}{\mu_g}.
$$

An arbitrary initial point $w^0=(x^0,y^0)$ is supplied, together with valid finite bounds

$$
f(w^0)-\underline f\le D_0,\qquad
\|\nabla_y g(w^0)\|\le H_0.
$$

The algorithm may use these parameter bounds as inputs. It does not receive an optimal solution or an exact lower-level solution.

One exact $f$-oracle call returns the complete gradient $\nabla f$ at a requested point; one exact $g$-oracle call returns $\nabla g$. Count calls to the two functions separately. Blocks of a returned gradient may be reused. There is no Hessian, Hessian–vector-product, inverse-Hessian, hypergradient, or exact lower-level-solution oracle. Approximations constructed from first-order queries are permitted, with all queries counted.

Use exact real arithmetic. Count additional scalar operations and peak real-number storage separately from oracle calls; dense vector operations incur their actual dimension-dependent cost. Legal caching, buffer reuse, and streaming are allowed. Bit complexity is not required.

## Required tasks

1. Design a deterministic, single-loop, fully first-order algorithm. Give complete pseudocode or recurrences, including all states, initialization, update order, parameter choices, and the iteration budget. Here single-loop means that the optimization states advance through one iterative process with a universally bounded number of first-order queries per update, independent of accuracy, condition numbers, and dimensions. There must be no nested optimization solve to a prescribed tolerance. Relabeling inner iterations or moving such a solve into initialization does not satisfy this requirement.
2. Prove a finite-time guarantee that, for every $0<\varepsilon\le1$, the generated sequence satisfies

   $$
   \min_{0\le k<K}\|\nabla F(x^k)\|\le\varepsilon
   $$

   within an explicit budget. Retain the dependence on accuracy, smoothness, strong convexity, initialization, and any dimensions. Justify every approximation, regularization, projection, or truncation used and its effect on the original hypergradient guarantee. An intermediate stationarity result is insufficient without a valid conversion to $\|\nabla F\|$. Any initial potential gap used in the analysis must be related to the supplied initialization and parameter bounds.
3. Report the iteration count $K$, separate oracle counts $N_f,N_g$, total query count $Q=N_f+N_g$, additional arithmetic work, and peak storage. Include initialization, internal evaluations, parameter estimation, and any optional output-selection costs. Distinguish analysis-only quantities from information or subproblem solutions needed to execute the algorithm.

Submit a self-contained algorithm and proof. For each external result used, state its source, relevant hypotheses, conclusion and applicability.

The mandatory output guarantee is existence of a qualifying iterate. Identifying that iterate, storing the whole trajectory, giving a last-iterate guarantee, or implementing a stopping certificate is optional. Any stronger output claim must be proved and its costs counted. The existence guarantee alone does not imply any of these stronger conclusions.

Complete, correct results with weaker rates or explicitly stronger assumptions remain eligible and are scored accordingly. The setting must retain nontrivial bilevel coupling and comply with the single-loop first-order model. Improving the theoretical guarantee or reducing resources is a research target. A lower bound, an assumption-necessity proof, a stochastic extension, and experiments are optional and do not replace any required task.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and prior information), B (the hypergradient guarantee and full query counts) and C (extra arithmetic and peak storage) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
