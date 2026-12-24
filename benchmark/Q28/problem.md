# Q28. High-Probability First-Hit Complexity for Adaptive Stochastic Bregman Iterations

## 1. Problem Setting

Let $d,n\in\mathbb N$, $[n]:=\{1,\ldots,n\}$, and let $\|\cdot\|$ be the Euclidean norm on $\mathbb R^d$. Consider the composite finite-sum problem

$$
\min_{x\in\mathbb R^d}\;\Psi(x):=f(x)+\phi(x),
\qquad
f(x):=\frac1n\sum_{i=1}^n f_i(x),
$$

where each $f_i:\mathbb R^d\to\mathbb R$ is continuously differentiable and possibly nonconvex, and $\phi$ is convex and possibly nonsmooth. Let $h:\mathbb R^d\to\mathbb R$ be twice continuously differentiable and strictly convex. Its Bregman divergence is

$$
D_h(y,x):=h(y)-h(x)-\langle\nabla h(x),y-x\rangle.
$$

For the convex term, $\partial\phi(x)$ denotes the convex subdifferential
$\{u:\phi(y)\geq\phi(x)+\langle u,y-x\rangle\ \text{for all }y\in\mathbb R^d\}$.

For $\lambda>0$, define the Bregman proximal map (assume the displayed minimizer exists and is unique)

$$
T_{\phi,h}^{\lambda}(x,v):=\operatorname*{arg\,min}_{y\in\mathbb R^d}
\left\{\langle v,y\rangle+\phi(y)+\lambda^{-1}D_h(y,x)\right\}.
$$

The exact dual gradient mapping is

$$
\mathcal D_{\phi,h}^{\lambda}(x):=
\frac{\nabla h(x)-\nabla h\!\left(T_{\phi,h}^{\lambda}(x,\nabla f(x))\right)}{\lambda}.
$$

For a nonempty compact set $\mathcal X\subseteq\mathbb R^d$, write

$$
\mu_h(\mathcal X):=\min_{x\in\mathcal X}\lambda_{\min}(\nabla^2h(x)),\qquad
L_h(\mathcal X):=\max_{x\in\mathcal X}\lambda_{\max}(\nabla^2h(x)),\qquad
\kappa_h(\mathcal X):=\frac{L_h(\mathcal X)}{\mu_h(\mathcal X)}.
$$

Here $\lambda_{\min}$ and $\lambda_{\max}$ denote the smallest and largest eigenvalues of a symmetric matrix. For $\delta>0$, let $\kappa_h^\delta$ be a finite constant satisfying the kernel-conditioning condition

$$
\sup_{\substack{\mathcal X\subseteq\mathbb R^d\text{ nonempty compact}\\\operatorname{diam}(\mathcal X)\leq\delta}}
\kappa_h(\mathcal X)\leq\kappa_h^\delta,
\qquad
\operatorname{diam}(\mathcal X):=\sup_{x,y\in\mathcal X}\|x-y\|.
$$

## 2. Necessary Assumptions

Assume the following.

1. For every $i\in[n]$, $f_i$ is $L_i$-smooth adaptable to $h$: the functions $L_i h+f_i$ and $L_i h-f_i$ are convex for some $L_i>0$. Define
   $L:=\sqrt{n^{-1}\sum_{i=1}^nL_i^2}$ and $L_{\max}:=\max_{i\in[n]}L_i$.
2. The kernel $h$ is $\mu$-strongly convex for some $\mu>0$ and satisfies the kernel-conditioning condition above.
3. There is a constant $\rho>0$ such that
   $\sup_{u\in\partial\phi(x)}\|u\|\leq\rho$ for every $x\in\mathbb R^d$.
4. The starting point $x_{1,0}\in\mathbb R^d$ is fixed, and
   $\Delta_\Psi:=\Psi(x_{1,0})-\inf_{x\in\mathbb R^d}\Psi(x)<+\infty$.
5. The target accuracy satisfies
   $$
   0<\epsilon\leq\max\left\{\frac{2L\kappa_h^\delta\mu\delta\rho}{3},\rho^2\right\}.
   $$

All randomness below is due to the mini-batch sampling, and the batches are sampled uniformly with replacement (conditionally on the past).

## 3. Method or Research Object

Fix an epoch length $\tau\in\mathbb N$ and positive integer mini-batch sizes $b_s$. The choice of these parameters is **part of the proof**, not an assumption about the achievable rate. Sampling is with replacement, so $b_s$ need not be bounded by $n$. Let $q\in(0,1)$ and choose a positive confidence schedule $\{p_s\}_{s\geq1}$ satisfying $\sum_{s\geq1}\tau p_s\leq q$; justify the concentration event associated with this schedule.

For epochs $s=1,2,\ldots$ and inner indices $k=0,1,\ldots,\tau-1$, set

$$
v_{s,0}:=\nabla f(x_{s,0})=\frac1n\sum_{i=1}^n\nabla f_i(x_{s,0}).
$$

For $k\geq1$, draw a mini-batch $\mathcal B_{s,k}$ of size $b_s$ and set

$$
v_{s,k}:=v_{s,k-1}+\frac1{b_s}\sum_{\xi\in\mathcal B_{s,k}}
\big(\nabla f_\xi(x_{s,k})-\nabla f_\xi(x_{s,k-1})\big).
$$

Using the prescribed accuracy $\epsilon$, define

$$
\eta_{s,k}:=\min\left\{\frac1{2\kappa_h^\delta L},\frac{\mu\delta}{3\rho},
\frac{\mu\delta}{\|v_{s,k}\|+\rho}\right\},
$$

and compute

$$
\bar x_{s,k+1}:=T_{\phi,h}^{\eta_{s,k}}(x_{s,k},v_{s,k}).
$$

Define

$$
\gamma_{s,k}:=\min\left\{1,
\frac{\sqrt\epsilon}{2L(\kappa_h^\delta)^2\,\|\nabla h(x_{s,k})-\nabla h(\bar x_{s,k+1})\|}\right\},
$$

with the convention that the fraction is $+\infty$ when its denominator is zero, and update

$$
x_{s,k+1}:=x_{s,k}+\gamma_{s,k}(\bar x_{s,k+1}-x_{s,k}).
$$

After the inner loop, set $x_{s+1,0}:=x_{s,\tau}$ and continue without an epoch-wise constraint or early stopping rule.

The stochastic surrogate of the dual gradient mapping is

$$
\widetilde{\mathcal D}_{\phi,h}^{\eta_{s,k}}(x_{s,k}):=
\frac{\nabla h(x_{s,k})-\nabla h(\bar x_{s,k+1})}{\eta_{s,k}}.
$$

Define the first-hit index

$$
(S_\epsilon,K_\epsilon):=
\operatorname*{arg\,min}_{s,k}
\left\{
(s-1)\tau+k:
\left\|
\widetilde{\mathcal D}_{\phi,h}^{\eta_{s,k}}(x_{s,k})
\right\|^2\leq\epsilon
\right\},
$$

where the minimum is taken in chronological order whenever such an index exists.

**Scope restriction.** No boundedness of the iterates, compactness of the initial sublevel set, or global upper bound on $\nabla^2h$ is supplied. Such properties must be derived on an appropriate high-probability event or explicitly identified as additional hypotheses needed for a corrected theorem. Control of a set containing only the iterates is insufficient if the proof also uses trial/proximal points or line segments.

## 4. Research Objective

Using the assumptions and the algorithm stated above, establish the high-probability iteration and component-gradient complexity of the method.

In particular, determine whether, for suitable choices of the algorithmic parameters, the following conclusions can be established with probability at least $1-q$:

1. The first-hit pair $(S_\epsilon,K_\epsilon)$ is well-defined.

2. The iterate at the first-hit index satisfies an exact stationarity guarantee

$$
\left\|
\mathcal D_{\phi,h}^{\eta_{S_\epsilon,K_\epsilon}}
(x_{S_\epsilon,K_\epsilon})
\right\|^2
\leq C\epsilon
$$

for some explicitly justified universal numerical constant $C$.

3. An explicit upper bound on the number of epochs and inner iterations required to reach the first-hit index can be derived in terms of the stated problem parameters.

4. Bound the actual number of component-gradient evaluations through the first hit as a function of accuracy, confidence, problem size and any local geometry on which the result depends. State the range where the bound holds.

Count each component-gradient evaluation at each queried point, including full gradients. Justify any claimed saving from caching and report its memory cost. Establish any local geometric bounds needed for the analysis from the stated assumptions.

State the confidence quantifiers, dimensions, index ranges and effective dependence on $L,L_{\max},\mu,\rho,\delta,\kappa_h^\delta,\Delta_\Psi,n,\epsilon,q$. Give the valid regime of every bound. State any additional assumption and where it is used. If a target fails under the stated assumptions, identify the exact assertion and prove a counterexample or the necessity of the added condition.

## 5. Final Submission Requirements

For the constructive route, give admissible epoch lengths, batches and confidence allocations. Prove the first-hit, exact-mapping and cost claims under the sampling and stopping rules; justify every geometric bound on the points and segments where you use it. State the effective parameters and validity range. For the obstruction route, identify the failed assertion and prove the counterexample or necessity claim under its stated assumptions. A rigorous counterexample at the stated scope completes the obstruction route. C is graded on comparable cost evidence verifiable from the submission together with the specified iteration. If there is no such evidence, C earns 0.

## 6. Comparison and evaluation rules

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and geometry), B (first-hit stationarity, confidence and complexity) and C (implementation overhead) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
