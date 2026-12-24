# Q61. Low-Cost History-Based Subspaces for Stochastic Bilevel Optimization

For $x\in\mathbb R^{d_x}$ and $y\in\mathbb R^{d_y}$, consider
$$\min_x\Phi(x),\qquad \Phi(x)=f(x,y^*(x)),\quad y^*(x)=\arg\min_y g(x,y).$$
The upper-level objective may be nonconvex, $g(x,\cdot)$ is uniformly strongly convex, and $\Phi$ is bounded below. State the regularity and statistical assumptions and the initialization your proof requires.

The only permitted queries are stochastic gradients, stochastic lower-level Hessian–vector products (HVPs), and mixed Jacobian–vector products (JVPs). Design a method that uses previously obtained information to select a low-dimensional subspace, and use it for bilevel optimization. Determine the history-based subspace for each round before observing that round’s fresh samples. You may choose the historical signal, subspace selection rule, estimator and optimization algorithm.

Prove a finite-time bound on the expected squared norm of the outer gradient at the actual output, and make explicit how the quality of the history-based subspace affects the bound. Give a quantitative comparison with redrawing a random subspace in every round, at the same state, with the same oracle and the same budget of projection directions. Account for the derivative queries, basis-selection work and peak storage required to reduce the error or attain the same guarantee. The research goal is to reduce basis-selection or derivative costs while preserving the stationarity guarantee, or to obtain a stronger stationarity guarantee with the same resources.

## Scoring

The comparison baseline is the best-known applicable result fixed before release. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. An eligible submission earns 10 base points.

In order of uncompensated loss, parity, strict net improvement and proved optimum, A and C earn 0, 10, 20, 30. B1 (finite-time stationarity) and B2 (history-dependent risk at a common state and direction budget) each use 0, 5, 10, 15. Full credit requires the necessary assumption boundary, an attained limit for the stated stationarity or risk comparison, or a proved optimal cost or cost tradeoff. A justified logarithmic gap is allowed for quantitative B1/B2/C certificates.
