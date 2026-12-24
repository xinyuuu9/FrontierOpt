# Q43. Local Quadratic Optimization with Adaptive Stepsizes

## Problem

There are $N\ge2$ nodes. Node $i$ has the scalar objective $f_i(x)=\tfrac12 h_i(x-b_i)^2+c_i$, where $h_i>0$ and $b_i,c_i\in\mathbb R$. Let $x^\star$ denote the unique minimizer of $f(x)=N^{-1}\sum_{i=1}^N f_i(x)$. Write $H=\operatorname{diag}(h_1,\ldots,h_N)$ and $b=(b_1,\ldots,b_N)^\top$.

The mixing matrix $W$ is nonnegative, symmetric, doubly stochastic and irreducible, with positive diagonal entries. Write its eigenvalues as $1=\lambda_1>\lambda_2\ge\cdots\ge\lambda_N>-1$. With $\rho$ denoting spectral radius, define

$$
\bar h=\frac1N\sum_{i=1}^N h_i,\qquad
\sigma=\rho\!\left(W-\frac1N\mathbf1\mathbf1^\top\right),\qquad
\eta=\max_i\frac{|h_i-\bar h|}{\bar h}.
$$

Start from any $x_0\in\mathbb R^N$ and initialize $y_0=H(x_0-b)$. For local stepsizes $\alpha_{i,k}$, set $S_k=\operatorname{diag}(\alpha_{1,k},\ldots,\alpha_{N,k})$. The given iteration is

$$
x_{k+1}=W(x_k-S_k y_k),\qquad
y_{k+1}=Wy_k+H(x_{k+1}-x_k).
$$

## Constant stepsize

For fixed $W,H$, call a common constant stepsize $\alpha>0$ stable if for every $b,x_0$ the sequences $x_k,y_k$ converge and $x_k\to\mathbf1 x^\star$. For such a step let $z_k=(x_k^\top,y_k^\top)^\top$ and $z_\infty=\lim_{k\to\infty}z_k$ for each run. Its worst-case asymptotic factor is

$$
\rho(\alpha;W,H)=\sup_{b,x_0\in\mathbb R^N}
\limsup_{k\to\infty}\|z_k-z_\infty\|_2^{1/k}.
$$

Determine the stable stepsize minimizing this factor and the factor it attains in each of two cases. The first has $\sigma=0$. The second has $\eta=0$ and $\lambda_2\ge|\lambda_N|$. Prove optimality in both cases.

For $0<\sigma<1$ and $\eta>0$, design a computable certificate using only $\bar h,\sigma,\eta$ and the proposed stepsize. For every admissible parameter triple, prove stability and an upper bound below one on the worst-case factor throughout a nonempty range of positive stepsizes. Specify a stepsize minimizing your certified bound and explain how its achieved factor compares with the instance-optimal factor for $W,H$.

## Local stepsizes

Node $i$ knows its own objective and incident weights and may use exact arithmetic, local randomness and scalar messages to neighbors. A common upper bound $m$ on the graph diameter is available. The global values $\bar h,\sigma,\eta$ are not supplied. The protocol must operate without requiring any node to assemble the full weight matrix or the list of local objectives. The centralized scalar rule from the constant-stepsize task may be treated as known. Specify a positive certified choice also when $\sigma=0$ or $\eta=0$.

Design an online distributed rule for $\alpha_{i,k}$. Specify its initialization, local updates and scalar messages per round. Prove that on every admissible instance with the stated initialization, almost surely every local stepsize converges to the common positive step selected by your centralized rule at the true parameters, and every $x_{i,k}$ converges to $x^\star$.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

Both tasks, including both exact constant-stepsize regimes and both almost-sure adaptive limits, are mandatory. A measures the certified factor and stepsize range in the general case. B measures the information and communication of the local protocol. C measures the proved adaptive convergence guarantee. Full credit in A requires a sharp general certificate at the permitted information, and in C an attained convergence limit for the admissible local protocols.

A, B and C are worth 30 points each. An uncompensated loss earns 0, parity earns 10, a strict net improvement earns 20, and a proved optimum earns 30.

Full credit in B includes a proved optimal cost or cost tradeoff.

For each external result used, identify its source and version, state its relevant assumptions and conclusion, and justify its application.
