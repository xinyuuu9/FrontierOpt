# Q49. Decay rate and error floor under a finite query budget

For $x\in\mathbb R^{d_x}$ and $y\in\mathbb R^{d_y}$, consider
$$\min_x\Phi(x),\qquad \Phi(x)=f(x,y^*(x)),\quad y^*(x)=\arg\min_y g(x,y).$$
The upper-level objective may be nonconvex, $g(x,\cdot)$ is uniformly strongly convex, and $\Phi$ is bounded below. State the regularity and statistical assumptions and the initialization that your proof requires.

You may query exact block gradients, lower-level Hessian–vector products (HVPs), and mixed Jacobian–vector products (JVPs). Each block-gradient evaluation or product with a single vector counts as one query. Design your own algorithm. Let $\mu$ denote the lower-level strong convexity constant and $L$ the joint gradient Lipschitz bound used in your analysis. Report $\kappa=L/\mu$ and the other regularity constants. If you use different scales, give the conversion.

Design a method and prove that its actual output under a finite budget $T$ satisfies the stationarity bound
$$\mathbb E\lVert\nabla\Phi(x_{\mathrm{out}}(T))\rVert^2\le U(T)+R,
\qquad U(T)\to0,\quad R\ge0.$$
The budget $T$ is the sum of the query counts over all query types, including initialization. Give the decay term and the guaranteed error floor, and identify the accuracies certified by the same scheme. Report the count for each query type, additional operations, and peak storage separately. If you impose restrictions, such as a per-iteration budget or excluding HVPs, state them and explain the resulting benefits. You may establish $R=0$. Proving that arbitrary accuracy can be attained is a goal for improvement.

## Scoring

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

A compares assumptions and C overhead. B1 compares finite-budget decay and B2 the guaranteed error floor and resources needed to attain it. In quantitative optimality proofs for B1, B2 or C, justify any gap of at most a logarithmic factor on positive quantities. A zero floor must be achieved as stated. Full credit in A requires a necessary assumption boundary. B1 and B2 require an attained limit for their own guarantee at the registered typed budgets and initialization.

| Dimension | Weaker | Parity | Strict net improvement | Proved optimum |
| --- | --- | --- | --- | --- |
| A · Assumptions | 0 | 10 | 20 | 30 |
| B1 · Finite-budget decay | 0 | 5 | 10 | 15 |
| B2 · Error floor | 0 | 5 | 10 | 15 |
| C · Algorithmic overhead | 0 | 10 | 20 | 30 |

Full credit in C includes a proved optimal cost or cost tradeoff.
