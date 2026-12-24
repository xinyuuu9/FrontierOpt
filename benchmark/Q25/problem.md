# Q25. Adaptive Projected Gradients with Exact Oracle Access

## Problem

Let $X\subseteq\mathbb R^n$ be nonempty, compact, and convex, with diameter $D_X>0$. Let $f$ be continuously differentiable on $X$, let $f^*:=\min_{x\in X}f(x)$, and fix $x_0\in X$. Assume finite constants $L>0$ and $l\in[0,L]$ satisfy, for all $u,v\in X$,
$$
\|\nabla f(u)-\nabla f(v)\|\le L\|u-v\|,\qquad
f(u)-f(v)-\langle\nabla f(v),u-v\rangle\ge-\frac l2\|u-v\|^2.
$$
These constants are analysis parameters and are not supplied to the update rule. Define
$$
x^+(x,g,\gamma):=\arg\min_{u\in X}
\left\{\langle g,u\rangle+\frac\gamma2\|x-u\|^2\right\},\qquad
P_X(x,g,\gamma):=\gamma\bigl(x-x^+(x,g,\gamma)\bigr),
$$
where $\gamma>0$. Exact Euclidean projections onto $X$ are available.

## Algorithm to design

Use exact function values and gradients. The input includes a scale $0<L_0\le L$. For $t\ge1$ take
$$
x_t=x^+(x_{t-1},\nabla f(x_{t-1}),\gamma_t).
$$
Design a rule that uses curvature information observed through completed steps to choose $\gamma_t\ge L_0$. No step may use $L$ or $l$, line search, or backtracking. Specify the first scale and all later choices for every supplied $L_0$.

## Required result

Give a self-contained theorem and complete proof. For every $\epsilon>0$, $x_0\in X$, and supplied $0<L_0\le L$, give a finite horizon and an implementable way to identify a generated $x_t$ with
$$
\|g_{X,t}\|\le\epsilon,\qquad g_{X,t}=P_X(x_t,\nabla f(x_t),\gamma_{t+1}).
$$
Explain how this criterion expresses approximate constrained first-order stationarity. The result must cover small initial scales as well as the convex case $l=0$. Justify any use of monotone descent. If you refute a proposed strengthening, specify the claim and give a valid counterexample or obstruction. The finite-horizon stationarity result remains required.

State the horizon restrictions and its dependence on accuracy, diameter, initialization, and upper and lower curvature. State whether the initial gap $f(x_0)-f^*$ is required. Report the iteration, function-evaluation, gradient-evaluation and projection counts, including initialization, curvature estimation, output selection and any step needed to certify the output. The deterministic oracle uses no random samples.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and prior information), B (projected stationarity and the horizon) and C (implementation cost) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
