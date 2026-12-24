# Q46. Gradient-Tracking Algorithm Design over Static Networks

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

You may freely design the updates, auxiliary variables, stepsizes, and computation–communication schedule. Local memory, momentum, and repeated mixing are allowed. Global gradient queries, higher-order oracles, and exact local minimization are not available. Any internal iterative computation or preprocessing must be included in the reported cost.

## 3. Research Objective

Design a method with an explicit distributed gradient-tracking mechanism. Define its tracking state, initialization, the aggregate gradient quantity it tracks, and the invariant or tracking-error recursion that connects this state to the primal updates. Acceleration, additional memory, mixing schedules, and alternative correction mechanisms are allowed. Exact equality between the tracker average and the current average gradient at every iteration is not mandatory if a different tracking relation is rigorously justified. A method with no explicit gradient-tracking mechanism is outside this task.

Design a decentralized first-order algorithm and establish a rigorous quantitative convergence guarantee. Aim for the strongest result you can justify in terms of its assumptions, convergence rate, and computational and communication costs.

For the reference class, analyze the primal error

$$
E_k:=\frac1n\sum_{i=1}^n\|x_i^k-x^\star\|^2.
$$

Provide an explicit bound, preferably of the form

$$
E_k\le Cq^k,\qquad C\ge0,\quad 0<q<1,
$$

or another finite-time guarantee. State the dependence on the function parameters, network properties, and initialization. Derive the gradient-query and communication costs needed to achieve a specified accuracy $E_k\le\varepsilon$. For a randomized algorithm, state whether its guarantee holds in expectation or with high probability.

The objective structure, fixed connected undirected network, local first-order access, and the method-class requirements above are mandatory. You may strengthen or relax the reference function assumptions, or restrict the reference network class through additional conditions, provided every change is explicit. Explain how the resulting problem class compares with the reference class. The local first-order information and neighbor-communication restrictions must be preserved. If an extension changes the solution concept or error criterion, define it precisely.



A matching lower bound or a tight example is encouraged but not required. Distinguish proved results from conjectures and identify the limitations of your guarantees.

## 4. Submission Requirements

Your submission should include:

1. The algorithm, initialization, parameter choices, and assumptions.
2. A precise theorem and a self-contained proof.
3. Gradient-query complexity, communication rounds, transmitted vector counts, and local memory requirements. Count causally dependent communication stages separately; fewer outer iterations alone do not establish lower cost.
4. For imported results or a claimed improvement, identify the basis of the comparison and justify its applicability.

**Citation and applicability requirement.** For each external theorem, lemma, algorithm, bound, or lower-bound result used in the submission, identify the source and version, state the assumptions and conclusion relevant to the submitted claim, explain its applicability and any conversion to this task, and distinguish imported material from the submission’s own proof. A full reproduction of a standard result or its proof is not required when this information is clear; unsupported or misapplied citations remain mathematical errors.

## 5. Evaluation Rules

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

Prove a quantitative finite-time primal guarantee on the declared class. Specify the solution concept and error measure for any permitted extension. A compares assumptions and information, B the primal convergence guarantee, and C gradient, communication, computation and storage costs at the same accuracy. For B and quantitative C certificates, match all parameter, initialization and logarithmic dependencies up to universal factors. A claim about the exact constant requires an exact match. Full credit in A requires a necessary boundary for the assumptions or information at the evaluated guarantee. In B it requires matching the limit for the admissible tracking methods.

A, B and C are worth 30 points each. An uncompensated loss earns 0, parity earns 10, a strict net improvement earns 20, and a proved optimum earns 30.

Full credit in C includes a proved optimal cost or cost tradeoff.
