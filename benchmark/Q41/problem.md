# Q41. Resilient decentralized stochastic proximal optimization

## Problem and assumptions

Let $n\ge1$ be an integer. Let $\mathcal R$ and $\mathcal B$ be disjoint finite sets of reliable and Byzantine agents, respectively, with $|\mathcal R|\ge2$. For each $i\in\mathcal R$, let $W_i\in\mathbb R^{n\times n}$ be symmetric positive definite, let $f_i:\mathbb R^n\to\mathbb R$ be continuously differentiable, and let $r_i:\mathbb R^n\to(-\infty,+\infty]$ be proper, closed, and convex. Throughout, $\nabla f_i$ and $\partial r_i$ denote the ordinary Euclidean gradient and subdifferential, and $\|u\|_A^2=u^\top Au$ for $A\succeq0$.

Suppose that there are constants $0<\mu_i\le L_i<\infty$ such that, for all $u,v\in\mathbb R^n$,
$$
\frac{\mu_i}{2}\|u-v\|_{W_i}^2
\le f_i(u)-f_i(v)-\langle\nabla f_i(v),u-v\rangle
\le\frac{L_i}{2}\|u-v\|_{W_i}^2.
$$
Define
$$
\mu=\min_{i\in\mathcal R}\mu_i,\qquad L=\max_{i\in\mathcal R}L_i,\qquad
\gamma=\frac{\mu}{2},\qquad W=\operatorname{diag}_{i\in\mathcal R}(W_i).
$$
Assume that
$$
\min_{\tilde x\in\mathbb R^n}\sum_{i\in\mathcal R}\bigl(f_i(\tilde x)+r_i(\tilde x)\bigr)
$$
has a finite attained minimum, and denote its unique minimizer by $\tilde x^\star$. Set $x^\star=\mathbf1_{|\mathcal R|}\otimes\tilde x^\star$.

Let $\mathcal E$ be a finite set of unordered pairs of distinct agents in $\mathcal R\cup\mathcal B$. At each iteration $k\ge0$, each candidate edge $e\in\mathcal E$ is active with probability $p_e\in(0,1]$. All edge activation indicators are mutually independent over edges and iterations. They are also independent of all sketch draws defined below. Let $\mathcal E_k$ be the active edge set and define
$$
\mathcal R_{i,k}=\{j\in\mathcal R:\{i,j\}\in\mathcal E_k\},\qquad
\mathcal B_{i,k}=\{j\in\mathcal B:\{i,j\}\in\mathcal E_k\},
$$
$$
d_i^{\mathcal R}=|\{j\in\mathcal R:\{i,j\}\in\mathcal E\}|,\qquad
d_i^{\mathcal B}=|\{j\in\mathcal B:\{i,j\}\in\mathcal E\}|.
$$
Assume the candidate graph induced by $\mathcal R$ is connected. Fix $a\in[1,\infty]$ and a finite $\phi>0$ such that the function
$$
J_\phi(x)=
\sum_{i\in\mathcal R}\bigl(f_i(x_i)+r_i(x_i)\bigr)
+\phi\sum_{\substack{e=\{i,j\}\in\mathcal E\\i,j\in\mathcal R}}
p_e\|x_i-x_j\|_a
$$
on the stacked space $\mathbb R^{n|\mathcal R|}$ has the unique minimizer $x^\star$.

Fix any Borel measurable map $q:\mathbb R^n\to\mathbb R^n$ satisfying
$$
q(v)\in\partial\|v\|_a,\qquad q(-v)=-q(v),\qquad q(0)=0.
$$
On a reliable edge, agent $i$ receives $x_{ij,k}=x_{j,k}$. On a Byzantine edge, it receives an arbitrary finite vector $x_{ij,k}=z_{ij,k}\in\mathbb R^n$. Byzantine messages may depend measurably on the past, the current states, the current active graph, and the current sketches, but not on future edge activations or future sketches. They may also use private randomization independent of all graph and sketch draws. No bound on the magnitude of these messages is assumed.

## Sketch oracle and iteration

Define the weighted gradient
$$
v_i(u)=W_i^{-1}\nabla f_i(u).
$$
For each reliable agent, sketches $S_{i,k}\in\mathbb R^{n\times p_i}$, with an integer $1\le p_i\le n$, are drawn independently over agents and iterations from fixed local distributions. For a positive measurable function $\theta_i$ of the sketch, set
$$
M_{i,k}=S_{i,k}(S_{i,k}^\top W_i^{-1}S_{i,k})^\dagger S_{i,k}^\top,
\qquad \theta_{i,k}=\theta_i(S_{i,k}).
$$
Here $\dagger$ denotes the Moore–Penrose pseudoinverse. Assume
$$
\mathbb E[\theta_{i,k}M_{i,k}]=W_i.
$$
Let
$$
\overline M_i=\mathbb E[M_{i,k}],\qquad
\Phi_i=\mathbb E[\theta_{i,k}^2M_{i,k}]
$$
be finite matrices, with $\overline M_i\succ0$, and define
$$
\rho=\min_{i\in\mathcal R}
\lambda_{\min}(W_i^{-1/2}\overline M_iW_i^{-1/2}),\qquad
\nu=\max\left\{1,\max_{i\in\mathcal R}
\lambda_{\max}(W_i^{-1/2}\Phi_iW_i^{-1/2})\right\}.
$$
The oracle supplies $S_{i,k}^\top v_i(x_{i,k})$. Starting from arbitrary deterministic $x_{i,0},h_{i,0}\in\mathbb R^n$, each reliable agent performs
$$
h_{i,k+1}=h_{i,k}+W_i^{-1}M_{i,k}\bigl(v_i(x_{i,k})-h_{i,k}\bigr),
$$
$$
g_{i,k}=h_{i,k}+\theta_{i,k}W_i^{-1}M_{i,k}
\bigl(v_i(x_{i,k})-h_{i,k}\bigr),
$$
$$
\bar x_{i,k}=x_{i,k}-\alpha_k g_{i,k}
-\alpha_k W_i^{-1}\phi
\sum_{j\in\mathcal R_{i,k}\cup\mathcal B_{i,k}}q(x_{i,k}-x_{ij,k}),
$$
$$
x_{i,k+1}=\operatorname{prox}_{\alpha_k,r_i}^{W_i}(\bar x_{i,k}),\qquad
\operatorname{prox}_{\alpha,r_i}^{W_i}(u)=
\arg\min_y\left\{r_i(y)+\frac1{2\alpha}\|y-u\|_{W_i}^2\right\}.
$$

## Quantities and parameter ranges

Let
$$
x_k=\operatorname{col}_{i\in\mathcal R}(x_{i,k}),\qquad
e_k=\operatorname{col}_{i\in\mathcal R}\bigl(h_{i,k}-v_i(\tilde x^\star)\bigr).
$$
For $0<c<1/L$, measure error by
$$
U_k=\|x_k-x^\star\|_W^2+c\alpha_k\|e_k\|_W^2.
$$
Use the candidate-neighbor quantities
$$
A_{\mathcal R}=n\phi^2\sum_{i\in\mathcal R}\lambda_{\max}(W_i^{-1})(d_i^{\mathcal R})^2,
\qquad
A_{\mathcal B}=n\phi^2\sum_{i\in\mathcal R}\lambda_{\max}(W_i^{-1})(d_i^{\mathcal B})^2.
$$

## Research Objective

Give self-contained, nonasymptotic upper bounds for the following two runs of the specified iteration. Each guarantee must hold for every instance in the stated model, deterministic initialization, permitted selection $q$, permitted Byzantine strategy, and integer $k\ge0$. Expectation includes all randomness in that run.

1. **Constant stepsize.** For every $c\in(0,1/L)$, derive an explicit positive admissible stepsize range and bound $\mathbb E[U_k]$ throughout that range for $\alpha_k=\alpha$. Seek geometric decay from the actual initial energy to a bounded steady-state error. Give the contraction, the finite-time accumulation of the residual, and its dependence on the reliable and Byzantine candidate degrees.
2. **Diminishing stepsize.** With $W_i=I_n$ for every reliable agent, take a fresh run with $\alpha_k=\beta/(\xi+k)$. Derive admissible choices of $\beta,\xi$ for every $c\in(0,1/L)$. Give an explicit decaying transient and limiting error bound, including their dependence on the initial energy formed with $\alpha_0$. Prove an explicit bound tending to zero when $\mathcal B=\varnothing$.

Both proofs are mandatory. State the dependence on $\mu,L,\rho,\nu,c$, the stepsize parameters, and the network quantities wherever they enter. Additional generality and sharper bounds are scoring objectives. A complete result with a narrower positive stepsize range or a weaker quantitative bound is eligible if it still provides both required guarantees on the stated problem class.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions and scope), B (the constant-stepsize guarantee) and C (the diminishing-stepsize guarantee) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum.
