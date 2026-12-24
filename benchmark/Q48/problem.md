# Q48. Condition-number dependence in deterministic bilevel optimization

For $x\in\mathbb R^{d_x}$ and $y\in\mathbb R^{d_y}$, consider
$$\min_x\Phi(x),\qquad \Phi(x)=f(x,y^*(x)),\quad y^*(x)=\arg\min_y g(x,y).$$
The upper-level objective may be nonconvex, $g(x,\cdot)$ is uniformly strongly convex, and $\Phi$ is bounded below. State the regularity and statistical assumptions and the initialization that your proof requires.

You may query exact block gradients, lower-level Hessian–vector products (HVPs), and mixed Jacobian–vector products (JVPs). Each block-gradient evaluation or product with a single vector counts as one query. Design your own algorithm. Let $\mu$ denote the lower-level strong convexity constant and $L$ the joint gradient Lipschitz bound used in your analysis. Report $\kappa=L/\mu$ and the other regularity constants. If you use different scales, give the conversion.

Give an executable algorithm, its initialization and parameter choices, and a finite-time proof that its output satisfies $\lVert\nabla\Phi(x_{\mathrm{out}})\rVert^2\le\varepsilon$. The algorithm may select its output at random, in which case the bound is on the expected squared gradient norm. Derive a total query bound that includes initialization, making explicit its dependence on $\kappa$, $\varepsilon$, and the initial errors. Report the count for each query type, additional operations, and peak storage separately.

## Scoring

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

A compares assumptions, B total query complexity for the squared-gradient accuracy, and C typed queries, arithmetic and storage at that guarantee. In a quantitative optimality proof for B or C, a justified gap of at most a logarithmic factor is permitted on explicitly stated parameters. Full credit in A requires a necessary assumption boundary. In B it requires attaining the query limit over algorithms with the permitted exact oracle.

A, B and C are worth 30 points each. An uncompensated loss earns 0, parity earns 10, a strict net improvement earns 20, and a proved optimum earns 30.

Full credit in C includes a proved optimal cost or cost tradeoff.
