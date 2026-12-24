# Q26. Component Query Complexity of Finite-Sum Bilevel Optimization

For $x\in\mathbb R^{d_x}$ and $y\in\mathbb R^{d_y}$, consider
$$\min_x\Phi(x),\qquad \Phi(x)=f(x,y^*(x)),\quad y^*(x)=\arg\min_y g(x,y).$$
The upper-level objective may be nonconvex, $g(x,\cdot)$ is uniformly strongly convex, and $\Phi$ is bounded below. State the regularity conditions, statistical assumptions, and initialization that your proof requires.

$$f(x,y)=\frac1m\sum_{j=1}^{m}f_j(x,y),\qquad
g(x,y)=\frac1n\sum_{i=1}^{n}g_i(x,y).$$

The oracle provides indexed access to component gradients and, for lower-level components, to Hessian–vector products (HVPs) and mixed Jacobian–vector products (JVPs). For one component at one point, each evaluation of one gradient block or one product with a single vector counts as one query. Design the algorithm.

The stated problem class must include instances in which the lower-level solution varies with the upper-level variable, this variation affects the derivative of the outer objective, and components of a finite sum can have different gradients. If the algorithm uses the lower-level solution or the exact hypergradient, it must compute each such quantity using the permitted queries and count their cost.

Give an implementable algorithm and its parameter choices. Prove a finite-time guarantee for the point $x_{\mathrm{out}}$ it actually returns, namely $\mathbb E\lVert\nabla\Phi(x_{\mathrm{out}})\rVert^2\le\varepsilon$. Specify how the total query count depends on $m,n,\varepsilon$ and the problem constants. Report initialization costs, the number of queries of each type, additional computation, and peak storage separately. Charge a full pass for all component queries it actually makes.

## Scoring

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and oracle access), B (stationarity and total indexed queries) and C (implementation overhead) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff. An optimality certificate may have at most a justified logarithmic gap within the dimension and parameter range it certifies.
