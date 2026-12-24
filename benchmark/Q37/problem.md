# Q37. Strongly Convex Decentralized Stochastic Optimization over Time-Varying Networks

## 1. Research Objective

Under the strongly convex setting below, establish a quantitative upper guarantee for the errors of the network iterates relative to optimal consensus. This may take the form of a one-step recursion, finite-horizon bound or complexity upper bound. Account for initialization and stochastic noise in the guarantee.

Study a decentralized stochastic first-order method, either existing or newly proposed. You may choose the updates and stepsize schedule within the stated communication and oracle model. Seek the strongest guarantee you can rigorously establish.

## 2. Problem setting

There are N ≥ 2 agents and d ≥ 1 decision coordinates. Agent i holds the local objective fᵢ. The global problem is

```math
\begin{gathered}
\min_{x\in\mathbb{R}^d} f(x),\\
f(x)=\frac{1}{N}\sum_{i=1}^{N} f_i(x),\qquad
f_i(x)=\mathbb{E}[F_i(x;\xi_i)].
\end{gathered}
```

The global objective has a minimizer x⋆. Each local objective is differentiable, L-smooth and μ-strongly convex, with L ≥ μ > 0.

### Network and information

In communication slot t ≥ 0, a nonnegative doubly stochastic matrix Wₜ is given. Each agent can use its current neighbors; a receiver knows its own mixing weight and its incoming weights. A positive off-diagonal entry permits a one-hop message in the corresponding direction. Agents can use only local information and received messages; global data, uncommunicated private histories and future networks are not provided.

Let 1 be the N-dimensional all-ones column vector. The matrix norm ∥·∥₂ is the spectral norm, and vector norms are Euclidean. The deterministic sequence satisfies the window condition below for some integer τ ≥ 1 and λ ∈ [0, 1).

```math
\begin{gathered}
J=\frac{\mathbf{1}\mathbf{1}^{\mathsf T}}{N},\qquad
\widetilde{W}_t=W_t-J,\\
\bigl\|\widetilde{W}_{t+\tau-1}\cdots\widetilde{W}_t\bigr\|_2\le\lambda
\qquad\text{for every }t\ge 0.
\end{gathered}
```

A slot permits at most one-hop propagation. Message size and local query counts have no fixed budget cap, but their actual costs must be counted. Additional communication uses the network in the corresponding slot; a matrix cannot be reused for free as if the network were static.

### Stochastic gradients and initialization

Initial points are arbitrary and deterministic. Each agent accesses its local objective only through the stochastic-gradient oracle below. Agent i chooses a query uᵢ using information it has obtained and receives the stochastic gradient sᵢ(uᵢ). Let ℋ denote the pre-draw history for expressing conditional distributions; it does not give an agent access to other agents' private histories. The oracle satisfies

```math
\begin{aligned}
s_i(u_i)&=\nabla F_i(u_i;\xi_i),\\
\mathbb{E}[s_i(u_i)\mid\mathcal{H}]&=\nabla f_i(u_i),\\
\mathbb{E}\bigl[\|s_i(u_i)-\nabla f_i(u_i)\|_2^2\mid\mathcal{H}\bigr]&\le\sigma^2,
\qquad \sigma\ge0.
\end{aligned}
```

Simultaneous samples at different agents are mutually independent given the pre-draw history. New queries must meet these conditions; reusing a sample does not make it a fresh independent sample.

## 3. Submission requirements

Submit the upper guarantee required in Section 1. Specify the error metric, output, probability guarantee and scope, and keep the dependence on L, μ, N, σ, τ and λ, initialization, and relevant horizons or resource budgets. You may meet these requirements under explicitly stated additional conditions or show that the same guarantee holds under weaker conditions. The setting must retain the core problem. Scoring accounts for changes in coverage.

An existing method and its upper guarantee may be cited precisely, with an explanation of how they meet Section 1 and the stated conditions. Prove the submission's own results. For a new method, describe the operations needed to verify the claims.

Supply the resource evidence needed for the claims: queries, elapsed communication slots and actual exchanges, payload, auxiliary computation and storage, including initialization, inner work, tuning and actual output formation. An analysis of an unchanged existing method need not add an implementation or repeat established cost analyses. Evaluation-only averages need not be computed by the algorithm. Resource improvements require verifiable accounting, not just fewer outer iterations.


## 4. Evaluation rules

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and prior information), B (errors relative to optimal consensus) and C (implementation overhead) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff. Compare improvements and optimality in A and C at a baseline-level guarantee.
