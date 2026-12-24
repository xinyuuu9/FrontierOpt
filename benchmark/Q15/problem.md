# Q15. Final Local-Iterate Accuracy under the PL Condition

## 1. Research Objective

Analyze a new or existing decentralized stochastic first-order method under the Polyak–Łojasiewicz (PL) setting below and prove an explicit complexity upper bound for the final-iterate objective error.

The comparison baseline is the best-known applicable result fixed before release.

## 2. Problem Formulation

### 2.1 Objective and stochastic first-order oracle

There are $n$ agents. Agent $i$ privately holds a differentiable function $f_i:\mathbb R^d\to\mathbb R$, and the agents cooperatively solve

$$
\min_{x\in\mathbb R^d} f(x),
\qquad
f(x):=\frac1n\sum_{i=1}^n f_i(x),
\qquad
f_i(x) = \mathbb E_{\xi_i}[F_i(x; \xi_i)].
$$

Each $f_i$ is $L$-smooth:

$$
\|\nabla f_i(x)-\nabla f_i(y)\|\le L\|x-y\|,
\qquad \forall x,y\in\mathbb R^d.
$$

The local functions may be nonconvex. The aggregate objective is bounded below, with

$$
f^*:=\inf_{x\in\mathbb R^d}f(x)\gt -\infty.
$$

In addition to smoothness and lower-boundedness, the aggregate objective satisfies the PL condition: there exists $\mu\gt 0$ such that

$$
2\mu\bigl(f(x)-f^*\bigr)\le \|\nabla f(x)\|^2,
\qquad \forall x\in\mathbb R^d.
$$

At iteration $k$, node $i$ may query a local stochastic first-order oracle at $x_i^k$ and receive

$$
g_i^k:=\nabla F_i(x_i^k;\xi_i^k).
$$

For the filtration $\mathcal F^k$ containing the history and query points immediately before the fresh samples at iteration $k$ are drawn, the oracle satisfies

$$
\mathbb E[g_i^k-\nabla f_i(x_i^k)\mid\mathcal F^k]=0,
$$

$$
\mathbb E[\|g_i^k-\nabla f_i(x_i^k)\|^2\mid\mathcal F^k]\le\sigma^2.
$$

Use fresh, independent draws from the respective local distributions across agents and sampling times, including draws within a mini-batch. Exact local gradients are unavailable unless their cost is fully realized through the declared stochastic oracle.

### 2.2 Static decentralized communication

Communication is governed by a fixed matrix $W=[w_{ij}]\in\mathbb R^{n\times n}$. It is nonnegative, symmetric, doubly stochastic, and primitive. Moreover, $w_{ij}=0$ whenever agents $i$ and $j$ are not neighbors. Let

$$
J:=\frac1n\mathbf 1\mathbf 1^\top,
\qquad
\lambda:=\|W-J\|_2\lt 1.
$$

For a matrix $Z\in\mathbb R^{n\times m}$ whose $i$th row is $z_i^\top$, one communication round computes $WZ$; node $i$ receives only the weighted aggregate $\sum_jw_{ij}z_j$. No centralized averaging, server, or global all-reduce operation is available.

The agents start from a common point $x_i^0=x^0$. For another initialization rule, state which initial states the proof covers, any initial-disagreement terms it needs, and the cost of setup.

### 2.3 Accuracy criterion

For $\mathbf x^k=\operatorname{col}\{x_1^k,\ldots,x_n^k\}$, define

$$
\bar x^0:=\frac1n\sum_{i=1}^n x_i^0,\qquad \Delta_0:=f(\bar x^0)-f^*.
$$

For a horizon $K$, define the final-iterate PL objective-error criterion

$$
\mathcal F_K
:=
\frac1n\sum_{i=1}^n
\mathbb E\bigl[f(x_i^K)-f^*\bigr].
$$

For every target $\varepsilon>0$, certify the following inequality for an integer $K\ge0$

$$
\mathcal F_K\le\varepsilon.
$$

### 2.4 Resource convention

A unit step permits each node at most one local stochastic-gradient query and at most one communication round. A constant number of operations may be grouped in pseudocode, but it must be converted back to unit steps. A degree-$q$ polynomial in $W$ costs the actual neighbor-mixing rounds required to evaluate it. Mini-batches, multi-consensus phases, growing inner loops, initialization, and preprocessing must be counted explicitly.

For target accuracy $\varepsilon$, report

$$
T(\varepsilon):=\max\{N_{\mathrm{grad}}(\varepsilon),N_{\mathrm{comm}}(\varepsilon)\},
$$

where the two quantities are the maximum per-node stochastic-gradient queries and the number of communication rounds. Also report them separately. Memory, payload per communication round, auxiliary arithmetic, coordination, and preprocessing are reported separately for the overhead score.

Retain every dependence on $n,L,\sigma,\varepsilon,\mu$, the network, initialization, and any additional parameter introduced by the proof. Do not suppress variable network or initialization quantities as constants, and do not discard a term only because another term has worse $\varepsilon$ dependence.

## 3. Required Submission

Provide all of the following:

1. **Algorithm and assumptions:** complete decentralized updates or pseudocode, initialization, outputs, parameter choices, required prior information, and every additional assumption. In particular, state whether and how $\mu$ and network-dependent quantities are known or estimated.
2. **Upper bound and proof:** a rigorous convergence theorem valid uniformly over the declared objective, oracle, network class, and PL class, together with an explicit upper bound on $T(\varepsilon)$ for the final-iterate criterion $\mathcal F_K\le\varepsilon$.
3. **Resource accounting:** $N_{\mathrm{grad}}$, $N_{\mathrm{comm}}$, memory, payload, auxiliary arithmetic, coordination, preprocessing, and all inner-loop costs.
4. Give the evidence for any claimed improvement, tradeoff, necessity or optimality.

## 4. Evaluation Rules

A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

An eligible submission earns 10 base points. Each of A, B and C earns 0 for an uncompensated loss, 10 for parity, 20 for a proved strict net improvement, or 30 for an attained and proved optimum. The maximum total is 100.

A evaluates PL and information requirements. B evaluates the unit-step budget for the mean global objective gap at the final local iterates. Full C credit requires proved optimal cost or cost tradeoff at that accuracy. Full A credit requires an attained and proved boundary on assumptions or information for the specified guarantee.
