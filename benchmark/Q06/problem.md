# Q06. Stationarity and Resource Bounds for Nested Objectives on a Network

## Setting

On a fixed, connected, undirected graph, $n$ agents seek a stationary point of the following stochastic two-level problem. The outer objective may be nonconvex, and the lower problem is strongly convex.

$$
\min_{x\in\mathbb R^{d_x}}\Phi(x),\qquad
\Phi(x)=f(x,y^\star(x)),\qquad
y^\star(x)=\operatorname*{arg\,min}_{y\in\mathbb R^{d_y}}g(x,y),
$$

$$
f=\frac1n\sum_{i=1}^n f_i,\qquad
g=\frac1n\sum_{i=1}^n g_i,\qquad
f_i=\mathbb E_\xi F_i,\qquad g_i=\mathbb E_\psi G_i.
$$

Use local stochastic gradients and neighbor communication. Same-sample evaluations at different states are allowed and counted separately. The graph admits a nonnegative, symmetric, doubly stochastic mixing matrix $W$, with

$$
J=\frac1n\mathbf1\mathbf1^\top,\qquad
\rho=\|W-J\|_2<1,\qquad \gamma=1-\rho.
$$

## Standard Assumptions

For $s=(x,y)$ and $h_i\in\{f_i,g_i\}$, assume uniformly over agents:

$$
\|\nabla h_i(s)-\nabla h_i(s')\|\le L_h\|s-s'\|,\qquad
\|\nabla^2h_i(s)-\nabla^2h_i(s')\|\le M_h\|s-s'\|,
$$

$$
\nabla^2_{yy}g_i(x,y)\succeq\mu_g I,\qquad
|f_i(x,y)-f_i(x,y')|\le B_f\|y-y'\|,
$$

$$
\Phi_{\inf}:=\inf_{x}\Phi(x)>-\infty,\qquad
\Phi(x_0)-\Phi_{\inf}\le\Delta_0.
$$

For a state measurable before sampling, stochastic gradients satisfy

$$
\mathbb E_k H_i(s;\omega)=\nabla h_i(s),\qquad
\mathbb E_k\|H_i(s;\omega)-\nabla h_i(s)\|^2\le\sigma_h^2.
$$

Here $\mathbb E_k$ conditions on the history before sampling. Fresh samples are conditionally independent across agents. Regularity constants, noise bounds, and initial errors are independent of target accuracy.

Modest additional smoothness, moment, or boundedness conditions are allowed when justified; arbitrary stronger assumptions are not covered by this allowance. Regularity requirements may be weakened where the proofs permit. State the algorithm and network classes covered by the results, retaining the nonconvex stochastic bilevel setting, fully first-order access, and neighbor communication.

## Task

1. Design an algorithm with a rigorous quantitative complexity guarantee, aiming to improve on the baseline. Give its updates, parameter choices, and a finite-time proof that, for $0<\epsilon\le1$,

   $$
   \mathbb E\|\nabla\Phi(\bar x_{\hat k})\|^2\le\epsilon^2,\qquad
   \bar x_k=\frac1n\sum_{i=1}^n x_{i,k}.
   $$

   Specify the selection rule for $\hat k$. Evaluating convergence at averaged iterates incurs no final aggregation cost.
2. Prove a substantive lower bound in a nontrivial setting covered by your upper bound, at the same output criterion and with compatible oracles, networks and algorithm class. Quantify the gap for at least one of these resources: maximum gradient queries at any node, total network gradient queries, and actual communication rounds. Report the remaining upper bounds and open gaps. A legal hard-instance subclass may be used.
3. State all assumptions and report dependence on $\epsilon,n,\gamma$, condition numbers, noise, dimension, and initial errors. Report per-agent and total gradient queries, communication rounds and payload, auxiliary computation, and memory, including initialization costs.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## Evaluation Rules

A correct, complete submission earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

| Compared with the best-known applicable result fixed before release | Parity | Strict net improvement | Proved optimum |
| --- | ---: | ---: | ---: |
| A. Assumptions and prior information | 10 | 15 | 20 |
| U. Upper bound for the required stationarity guarantee | 10 | 15 | 20 |
| C. Implementation overhead | 10 | 20 | 30 (proved optimal cost or cost tradeoff) |

An uncompensated loss earns 0 in the affected item. The base score and three parity scores give a subtotal of 40.

**L. Mandatory lower bound** adds 10 points for an applicable bound with a quantified gap on at least one resource in Task 2. It adds 20 points when all three match the same attainable configuration within stated logarithmic factors in a nontrivial setting. The maximum total is 100.
