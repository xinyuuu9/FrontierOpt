# Q30. Finite-Time Stationarity in Stochastic Bilevel Optimization

For $x\in\mathbb R^{d_x}$ and $y\in\mathbb R^{d_y}$, consider
$$\min_x\Phi(x),\qquad \Phi(x)=f(x,y^*(x)),\quad y^*(x)=\arg\min_y g(x,y).$$
The upper-level objective may be nonconvex, $g(x,\cdot)$ is uniformly strongly convex, and $\Phi$ is bounded below. State the regularity and statistical assumptions and the initialization your proof requires.

The functions $f,g$ are expectation objectives. Finite sums are a special case. At a chosen point, the basic oracle supplies conditionally unbiased stochastic gradients, lower-level Hessian–vector products, or mixed Jacobian–vector products. You may assume access to evaluations of the same sample at different points. Declare this as additional information and charge each evaluation. Design the algorithm.

Give an executable algorithm and its parameters. Specify which steps use single-point sampling and which evaluate the same sample at different points. Prove that the actual output satisfies $\mathbb E\lVert\nabla\Phi(x_{\mathrm{out}})\rVert^2\le\varepsilon$ and derive a finite-time query complexity bound. Make the dependence on noise, problem constants and initial quantities explicit. Account for each query type, additional operations and peak storage.

## Scoring

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and oracle access), B (finite-time stationarity and total queries) and C (implementation overhead) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff. An optimality certificate may have at most a justified logarithmic gap within the dimension and parameter range it certifies.
