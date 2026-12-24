# Q05. Decentralized Optimization over a Fixed Undirected Network

## 1. Problem Setting

Let $n\ge 2$ agents communicate over a fixed connected undirected graph. Agent $i$ holds a differentiable local objective $f_i:\mathbb R^d\to\mathbb R$. The agents seek to solve

$$
\min_{x\in\mathbb R^d} F(x):=\frac1n\sum_{i=1}^n f_i(x).
$$

As a reference function class, assume that each $f_i$ is $\mu$-strongly convex and $L$-smooth, where $0<\mu\le L$: for all $x,y\in\mathbb R^d$,

$$
\frac{\mu}{2}\|y-x\|^2
\le f_i(y)-f_i(x)-\langle\nabla f_i(x),y-x\rangle
\le\frac{L}{2}\|y-x\|^2.
$$

Let $x^\star$ denote the unique minimizer and $\kappa:=L/\mu$.

The given mixing matrix $W\in\mathbb R^{n\times n}$ is nonnegative, compatible with the graph, and satisfies

$$
W=W^\top,\qquad W\mathbf1=\mathbf1,\qquad
\left\|W-\frac{\mathbf1\mathbf1^\top}{n}\right\|_2\le\sigma<1.
$$

No positive-semidefiniteness assumption is imposed on $W$.

## 2. Algorithmic Access

Each agent may query its own exact gradient oracle and exchange vectors with its neighbors through $W$-weighted mixing. Query points and transmitted vectors must be computed from locally available information. The parameters $n,d,\mu,L,\sigma$ may be used.

You may freely design the updates, auxiliary variables, stepsizes, and computation–communication schedule. Global gradient queries, higher-order oracles, and exact local minimization are not available. Any internal iterative computation or preprocessing must be included in the reported cost.

## 3. Research Task

Design or analyze a decentralized first-order method and prove a quantitative finite-time convergence guarantee.

For the reference class, analyze the primal error

$$
E_k:=\frac1n\sum_{i=1}^n\|x_i^k-x^\star\|^2.
$$

Seek a linear rate on the stated reference class. Other quantitative finite-time guarantees are eligible. State the dependence on the function parameters, network and initialization, and the gradient queries and communication needed to reach $E_k\le\varepsilon$. For randomized methods, specify the probabilistic guarantee.

The objective structure, fixed connected undirected network, and local first-order access are mandatory. You may strengthen or relax the reference function assumptions, or restrict the reference network class through additional conditions, provided every change is explicit. Explain how the resulting problem class compares with the reference class. The local first-order information and neighbor-communication restrictions must be preserved. If an extension changes the solution concept or error criterion, define it precisely.

Existing methods may be used as building blocks. A contribution may consist of an algorithmic modification or a new guarantee for an existing algorithm.

A matching lower bound or a tight example is encouraged but not required. Distinguish proved results from conjectures and identify the limitations of your guarantees.

## 4. Submission Requirements

Your submission should include:

1. The algorithm, initialization, parameter choices, and assumptions.
2. A precise theorem and a self-contained proof.
3. Gradient-query complexity, communication rounds, transmitted vector counts, and local memory requirements. Count causally dependent communication stages separately; fewer outer iterations alone do not establish lower cost.
4. A concise comparison with relevant known results, distinguishing established results from any claimed new contribution. If a source or novelty claim cannot be verified, state this explicitly.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## 5. Evaluation Rules

A correct, complete submission earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

**A. Assumptions and prior information** is compared with Sections 1–2. **B. Finite-time convergence** and **C. Algorithmic costs** are compared with the implementation registered for the best-known applicable result fixed before release. Each earns 0 for an uncompensated loss, 10 for parity, 20 for a strict net improvement, or 30 for a proved optimum (in C, a proved optimal cost or cost tradeoff).

For B, an improvement must hold over the reference domain of Sections 1–3, with a strict gain on some nontrivial part and no loss elsewhere. A valid result restricted to a smaller domain remains eligible and can earn up to 10 in B on that evidence.
