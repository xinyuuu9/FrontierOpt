# Q23. Adaptive Stochastic Projected Gradients with Sampled Curvature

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

## Stochastic oracle

A fresh sample $\xi$ permits evaluations of a differentiable sample function $F(\cdot,\xi)$ and its gradient $G(\cdot,\xi)=\nabla F(\cdot,\xi)$ at multiple query points. Assume
$$
\mathbb E F(x,\xi)=f(x),\qquad
\mathbb E G(x,\xi)=\nabla f(x),\qquad
\mathbb E\|G(x,\xi)-\nabla f(x)\|^2\le\sigma^2
$$
for every $x\in X$. For almost every $\xi$, assume
$$
\|G(u,\xi)-G(v,\xi)\|\le\mathcal L(\xi)\|u-v\|,\qquad
0\le\mathcal L(\xi)\le H<\infty,\qquad
\mathbb E\mathcal L(\xi)^2\le\overline{\mathcal L}^{\,2}.
$$
Choose the upper bound $H$ so that $L\le H$. These constants are not inputs to the curvature update. Identify explicitly any constants or additional oracle information used to select a horizon or batch sizes.

## Algorithm to design

Given a scale $0<a_0\le H$, choose $\gamma_t\ge a_0$ and positive integer batch sizes $b_t,b'_t$ using only the history available before step $t$. Use a fresh batch of $b_t$ samples for the projected update
$$
\widehat G_t=\frac{1}{b_t}\sum_{j=1}^{b_t}G(x_{t-1},\xi_j^t),\qquad
x_t=x^+(x_{t-1},\widehat G_t,\gamma_t).
$$
After the step, draw a fresh batch of $b'_t$ samples for curvature estimation. Conditional on the history and the selected sizes, both batches consist of independent copies of $\xi$, and the curvature batch is independent of the gradient batch. For a sample in the second batch define
$$
c_t(\xi)=
\frac{2\bigl[F(x_t,\xi)-F(x_{t-1},\xi)-\langle G(x_{t-1},\xi),x_t-x_{t-1}\rangle\bigr]}
{\|x_t-x_{t-1}\|^2},
$$
with $c_t(\xi)=0$ when $x_t=x_{t-1}$. The two available forms of feedback are
$$
\bar a_t^{\mathrm I}=\frac1{b'_t}\sum_{j=1}^{b'_t}c_t(\bar\xi_j^t),\qquad
\bar a_t^{\mathrm{II}}=\max\{a_0,c_t(\bar\xi_1^t),\ldots,c_t(\bar\xi_{b'_t}^t)\}.
$$

Design a rule that uses the selected curvature feedback to choose later scales. Specify initialization and describe how the rule responds to the observations. Run the rule separately with the batch mean (I) and the batch maximum with floor $a_0$ (II), without line search or backtracking.

## Required result

For each of I and II, give a self-contained theorem and complete proof covering every $\epsilon>0$, $x_0\in X$, and supplied $0<a_0\le H$. Specify a finite horizon, batch policy and output index $R$ selected using information available to the algorithm. Prove
$$
\mathbb E\bigl\|P_X(x_R,\nabla f(x_R),\gamma_{R+1})\bigr\|^2\le\epsilon^2 .
$$
The expectation includes the samples and any output randomization. The true gradient defines the accuracy criterion. Explain its relation to constrained stationarity and how the output is selected with the sample oracle. A common proof may cover both runs. A counterexample to a proposed strengthening must identify the claim it refutes. The finite-horizon guarantee is required for each run.

Give the horizon restrictions and dependence on accuracy, geometry, noise, initialization and curvature, including the convex case $l=0$. State whether the initial gap $f(x_0)-f^*$ is used. Distinguish guarantees valid for arbitrary positive curvature-batch sizes from any strengthening that needs a particular schedule or extra tuning information.

For each run report iterations, fresh samples, sample function evaluations, sample gradient evaluations and projections at the certified accuracy. Include both batches, initialization, output selection and any extra checks. Evaluations at different points count separately even when they use the same sample.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and tuning information), B (the joint guarantee for both feedback variants) and C (implementation cost) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
