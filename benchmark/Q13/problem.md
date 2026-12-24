# Q13. Decentralized Smooth Consensus Optimization

## 1. Research Objective

Study decentralized first-order methods for the problem below and establish the strongest quantitative convergence results you can justify. The main target is global linear convergence of the local iterates to optimal consensus from arbitrary initial points, with explicit information and resource requirements.

You may analyze an existing method or propose a new one. A rigorous refutation of a convergence claim, together with a precise corrected statement, is also an accepted route.

## 2. Problem setting

There are n ≥ 2 agents on a fixed connected undirected graph G = (V, E), and the decision dimension is p ≥ 1. Agent i privately holds a differentiable function fᵢ: ℝᵖ → ℝ. The objective is

```math
\min_{x\in\mathbb{R}^p}\bar f(x),\qquad
\bar f(x)=\frac{1}{n}\sum_{i=1}^{n}f_i(x).
```

Each fᵢ is convex on ℝᵖ and has an Lᵢ-Lipschitz gradient for some Lᵢ > 0.

```math
\|\nabla f_i(u)-\nabla f_i(v)\|_2
\le L_i\|u-v\|_2 \qquad\text{for all }u,v\in\mathbb{R}^p.
```

The objective f̄ has a minimizer x⋆ and is restricted strongly convex with respect to x⋆ with some constant μ > 0.

```math
\bigl\langle\nabla\bar f(x)-\nabla\bar f(x^\star),x-x^\star\bigr\rangle
\ge \mu\|x-x^\star\|_2^2\qquad\text{for every }x\in\mathbb{R}^p.
```

Each agent starts at an arbitrary deterministic point xᵢ⁰ ∈ ℝᵖ. Let Xᵏ ∈ ℝ^(n×p) stack the local iterates row-wise. Optimal consensus is X⋆ = 1(x⋆)ᵀ, where 1 is the n-dimensional all-ones column vector. Vector norms are Euclidean and ∥·∥_F is the Frobenius norm.

An agent may query its own exact gradient at points chosen from its available information and exchange messages with its neighbors. It initially knows its incident edges and any locally supplied weights. Other agents' uncommunicated information, global function evaluations, higher-order oracles and global spectral data are not supplied by default. Declare any additional information or oracle access used.

One communication round permits at most one-hop propagation. Algorithms may use additional local queries, communication rounds and finite-dimensional messages, with their actual costs counted. Mixing weights and auxiliary states, if used, are part of the method and must be specified sufficiently for verification.

## 3. Submission requirements

Complete one of the following routes:

- Give a method and a quantitative upper guarantee controlling its local iterates' errors relative to optimal consensus. Specify the output, error measure, initialization coverage, valid parameters and, for a randomized method, the probabilistic meaning of the guarantee.
The upper bound must establish progress toward optimal consensus from a nonoptimal start on the claimed class.
- Give a rigorous counterexample or impossibility result for an explicitly quantified convergence claim about a method or method class within this setting, and establish the precise correction or limitation you can prove. Failure of one method must not be presented as impossibility for every decentralized method.

Keep relevant dependence on n, p, Lᵢ, μ, network properties, method parameters, initialization and the horizon or target accuracy. Explicit additional conditions and results under weaker conditions are allowed, with their scope reflected in scoring. The setting must retain the decentralized consensus optimization problem.

Identify the source and version of imported methods or results, state their relevant assumptions and conclusions, and justify their applicability. Prove the submission's own claims. An existing method, companion upper bound or established cost analysis may be cited; a new algorithm or implementation is not mandatory.

Report the resources needed for the claims: local and total gradient queries, one-hop communication rounds, payload, auxiliary arithmetic and storage, including initialization, inner work, parameter acquisition and actual output formation. Evaluation-only quantities need not be computed by the method.

## 4. Evaluation rules

The comparison baseline is the best-known applicable result fixed before release.

A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

An eligible submission earns 10 base points. Each of A, B and C earns 0 for an uncompensated loss, 10 for parity, 20 for a proved strict net improvement, or 30 for an attained and proved optimum. The maximum total is 100.

A concerns admissible assumptions and information. On the upper-bound route B evaluates the local-error guarantee. On the refutation route full B credit requires the sharp boundary of the quantified claim. Full C credit requires proved optimal cost or cost tradeoff for a comparable achievable guarantee. Full A credit requires an attained and proved boundary on assumptions or information for the specified guarantee.

Global linear convergence is a research target. A complete weaker result on an allowed route is eligible.
