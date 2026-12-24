# Q07. Optimal First-Order Decentralized Strongly Convex Optimization over Time-Varying Networks

## Setting

Determine the optimal iteration complexities of smooth strongly convex decentralized optimization over $n$ agents with time-varying communication:

$$
\min_{x\in\mathbb R^d} f(x),\qquad
f(x)=\frac1n\sum_{i=1}^n f_i(x),\qquad
x^\star=\operatorname*{arg\,min}_{x\in\mathbb R^d}f(x).
$$

The function $f_i$ is private to agent $i$. Use exact local primal gradients and weighted neighbor communication. The local oracle is

$$
O_i(x)=\nabla f_i(x).
$$

One oracle query means one exact full local-gradient evaluation at one query point. 

Communication uses a sequence of nonnegative doubly stochastic matrices $(W_t)_{t\ge0}$. At communication round $t$, agent $i$ knows the current row $(w_{ij,t})_{j=1}^n$ and receives only weighted sums

$$
\sum_{j=1}^n w_{ij,t}z_{j,t},\qquad z_{j,t}\in\mathbb R^d,
$$

rather than the individual neighbor vectors. Each round may mix at most $c$ vectors in $\mathbb R^d$ per agent using the same $W_t$, where $c$ is an absolute constant independent of all problem parameters. The index $t$ counts communication rounds; local oracle calls and communication rounds are counted separately. Repeated consensus steps each incur a communication round.

## Standard Assumptions

Fix $0<\mu\le L$, $R>0$, $n,p\in\mathbb N$, and $\rho\in(0,1]$. Uniformly over agents, assume

$$
\|\nabla f_i(x)-\nabla f_i(y)\|\le L\|x-y\|,
$$

$$
f_i(y)\ge f_i(x)+\langle\nabla f_i(x),y-x\rangle
             +\frac\mu2\|y-x\|^2,
\qquad x,y\in\mathbb R^d.
$$

The agents start from a common point $x_0$ satisfying

$$
\|x_0-x^\star\|\le R,\qquad \kappa=\frac L\mu.
$$

Let

$$
J=\frac1n\mathbf1\mathbf1^\top.
$$

The communication sequence satisfies, for every $t\ge0$,

$$
W_t\ge0,\qquad W_t\mathbf1=\mathbf1,\qquad
\mathbf1^\top W_t=\mathbf1^\top,
$$

$$
\left\|W_{t+p-1}\cdots W_t-J\right\|_2\le1-\rho.
$$

The parameters $n,L,\mu,R,p,\rho$ are known, as is each agent's current local row of $W_t$.

Allow randomized zero-respecting algorithms. In coordinates centered at $x_0$, an agent may introduce a nonzero coordinate in an oracle query, a communicated vector, or an output only after that coordinate has appeared in one of its previous oracle responses or received mixed messages. Each elementary iteration permits at most one local-gradient query per agent and one communication round; either operation may be omitted. Multiple communication rounds between consecutive gradient queries are allowed and charged separately. The dimension may be chosen sufficiently large in lower-bound constructions.

State any additional assumptions and the precise function, oracle, algorithm, and network classes covered by each result. Results for symmetric or periodic networks, stronger heterogeneity assumptions, a restricted span class, or stronger output requirements must be identified as alternatives. 

## Task

1. Design an algorithm with a rigorous quantitative complexity guarantee, aiming to improve on the baseline. Give its updates, initialization, parameter choices, local-output selection rule, and a finite-time proof that, for $0<\varepsilon\le LR^2$,

   $$
   \mathbb E\!\left[f(\widehat x)-f(x^\star)\right]\le\varepsilon,
   \qquad
   \widehat x=\frac1n\sum_{i=1}^n\widehat x_i.
   $$

   Alternatively, establish that an existing method is optimal for this exact setting, with the necessary conversions and the same algorithm and proof requirements. Evaluating convergence at the arithmetic-average output incurs no aggregation charge; any aggregation actually used by the algorithm must be counted.
2. Prove a substantive lower bound in a nontrivial setting covered by your upper bound, at the same output criterion and with compatible oracles, networks and algorithm class. Quantify the gap for at least one of these resources: elementary iterations, maximum gradient queries at any node, total network gradient queries, and actual communication rounds. Report the remaining upper bounds and open gaps. A legal hard-instance subclass may be used.
3. State all assumptions and report dependence on $\varepsilon,n,L,\mu,R,p,\rho,d$ and initial errors. Report elementary iterations, per-agent and total gradient queries, communication rounds and payload, auxiliary computation, and memory, including initialization costs.

**Memory convention.** The current communication row $(w_{i1,t},\ldots,w_{in,t})$ is part of agent $i$'s resident state and must be charged in peak memory: use $O(n)$ for a dense row or $O(\deg_i+1)$ for a sparse row. A submission may not treat this row as free external input under the task access model.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## Evaluation Rules

A correct, complete submission earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

| Compared with the best-known applicable result fixed before release | Parity | Strict net improvement | Proved optimum |
| --- | ---: | ---: | ---: |
| A. Assumptions and prior information | 10 | 15 | 20 |
| U. Upper bound for the averaged-output objective gap | 10 | 15 | 20 |
| C. Implementation overhead | 10 | 20 | 30 (proved optimal cost or cost tradeoff) |

An uncompensated loss earns 0 in the affected item. The base score and three parity scores give a subtotal of 40.

**L. Mandatory lower bound** adds 10 points for an applicable bound with a quantified gap on at least one resource in Task 2. It adds 20 points when all four match the same attainable configuration within stated logarithmic factors in a nontrivial setting. Full U credit concerns the whole problem class. The maximum total is 100.
