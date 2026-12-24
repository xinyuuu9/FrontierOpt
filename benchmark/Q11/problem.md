# Q11. Momentum Mechanisms for Decentralized Stochastic Bilevel Optimization

## Setting

Consider nonconvex–strongly-convex stochastic bilevel optimization over $n$ agents on a fixed, connected, undirected graph.

$$
\min_{x\in\mathbb R^{d_x}}\Phi(x),\qquad
\Phi(x)=f(x,y^\star(x)),\qquad
y^\star(x)=\arg\min_{y\in\mathbb R^{d_y}}g(x,y),
$$

$$
f=\frac1n\sum_{i=1}^n f_i,\qquad
g=\frac1n\sum_{i=1}^n g_i,\qquad
f_i=\mathbb E_{\xi\sim\mathcal D_{f_i}} F_i(x,y;\xi),\qquad
g_i=\mathbb E_{\zeta\sim\mathcal D_{g_i}} G_i(x,y;\zeta).
$$

**Local oracle and communication.** Each agent may evaluate local stochastic gradients, Jacobians, Hessians, and their products with vectors. Neighbors may exchange only vectors associated with primal variables, local stochastic directions, momentum, tracking, or dual variables. Communication of Jacobians, Hessians, mixing matrices, or global aggregates is outside the model. Applying a communication matrix to a stacked vector uses neighbor vector communication. Count each requested derivative or vector-product evaluation at each queried state. Report gradient and second-order calls separately, including evaluations that reuse a sample.

For each level $s\in\{x,y,z\}$, the graph admits a nonnegative, symmetric, doubly stochastic mixing matrix $W_s\in\mathbb R^{n\times n}$ with

$$
W_s\mathbf1=\mathbf1,\quad
\mathbf1^\top W_s=\mathbf1^\top,\quad
W_s=W_s^\top,\quad
(W_s)_{ij}\ge0,
$$

$$
1=\lambda_1(W_s)>\lambda_2(W_s)\ge\cdots\ge\lambda_n(W_s)\ge-1,\qquad
\rho(W_s)=\max\{|\lambda_2(W_s)|,|\lambda_n(W_s)|\}<1,\qquad
\gamma_s=1-\rho(W_s).
$$

When $W_x=W_y=W_z$, write $\rho=\rho(W_x)$ and $\gamma=1-\rho$. Let $J=\frac1n\mathbf1\mathbf1^\top$ and $\Pi=I-J$.

### Three-layer update template

The three coupled layers are $x$ (upper level), $y$ (lower level), and $z$ (auxiliary Hessian-inverse surrogate). Each uses a primal-dual update. The per-layer communication matrices are denoted by $(A_s, B_s, C_s)$ for $s\in\{x,y,z\}$.

Define the auxiliary exact solution

$$
z^\star(x)=\left[\nabla_{yy}^2 g(x,y^\star(x))\right]^{-1}\nabla_y f(x,y^\star(x)).
$$

Initialize $\mathbf{x}^0=\mathbf{y}^0=\mathbf{z}^0=\mathbf{r}^0=\mathbf 0$ and $\mathbf d_x^0=\mathbf d_y^0=\mathbf d_z^0=\mathbf 0$. The reference step sizes and momentum coefficient are $\alpha_k,\beta_k,\gamma_k,\theta_k$. For $k=0,\ldots,K-1$, the reference template has the following updates.

- **Lower-level update**
  $\mathbf{y}^{k+1} = C_y \mathbf{y}^k - \beta_k A_y \mathbf{v}^k - B_y \mathbf{d}_y^k$,
  $\mathbf{d}_y^{k+1} = \mathbf{d}_y^k + B_y \mathbf{y}^{k+1}$

- **Auxiliary-level update**
  $\mathbf{z}^{k+1} = C_z \mathbf{z}^k - \gamma_k A_z \mathbf{p}^k - B_z \mathbf{d}_z^k$,
  $\mathbf{d}_z^{k+1} = \mathbf{d}_z^k + B_z \mathbf{z}^{k+1}$

- **Reference momentum update**
  $\mathbf{r}^{k+1} = (1 - \theta_k)\mathbf{r}^k + \theta_k\mathbf{u}^k$

- **Upper-level update**
  $\mathbf{x}^{k+1} = C_x \mathbf{x}^k - \alpha_k A_x \mathbf{r}^{k+1} - B_x \mathbf{d}_x^k$,
  $\mathbf{d}_x^{k+1} = \mathbf{d}_x^k + B_x \mathbf{x}^{k+1}$

The local stochastic quantities are defined by

$$
\begin{aligned}
l_i^k&=\nabla_xF_i(x_i^k,y_i^k;\xi_i^k),&
b_i^k&=\nabla_yF_i(x_i^k,y_i^k;\xi_i^k),\\
v_i^k&=\nabla_yG_i(x_i^k,y_i^k;\zeta_i^k),&
J_i^k&=\nabla_{xy}^2G_i(x_i^k,y_i^k;\zeta_i^k),\\
H_i^k&=\nabla_{yy}^2G_i(x_i^k,y_i^k;\zeta_i^k). &&
\end{aligned}
$$

The local stochastic directions and their stacked counterparts are

$$
p_i^k=H_i^kz_i^k-b_i^k,\qquad
u_i^k=l_i^k-J_i^kz_i^{k},
$$

$$
\mathbf v^k=\operatorname{col}\{v_i^k\}_{i=1}^n,\qquad
\mathbf p^k=\operatorname{col}\{p_i^k\}_{i=1}^n,\qquad
\mathbf u^k=\operatorname{col}\{u_i^k\}_{i=1}^n.
$$

Each agent computes $H_i^kz_i^k$ and $J_i^kz_i^k$ locally. Equivalent Hessian–vector and Jacobian–vector oracles are allowed.

Each layer may use its own communication matrices and step size.

**Communication configurations.** The table gives the algebraic representation for one layer $s$.

| Configuration | $A_s$ | $B_s$ | $C_s$ |
| --- | --- | --- | --- |
| (i) | $W_s$ | $(I-W_s)^{1/2}$ | $W_s$ |
| (ii) | $I$ | $(I-W_s)^{1/2}$ | $W_s$ |
| (iii) | $W_s^2$ | $I-W_s$ | $W_s^2$ |
| (iv) | $W_s$ | $I-W_s$ | $W_s^2$ |
| (v) | $I$ | $I-W_s$ | $W_s^2$ |

Implement each chosen configuration by an equivalent fixed-round recursion with $W_s$–vector products and vector messages. For configurations (i) and (ii), assume $\lambda_n(W_s)>\tfrac12$. The square roots in these two rows specify algebraic operators.

**Convergence metric.** Measure stationarity at $\bar x^k=\frac1n\sum_{i=1}^n x_i^k$ using

$$
S_K:=\frac1K\sum_{k=0}^{K-1}\mathbb E\|\nabla\Phi(\bar x^k)\|^2.
$$

An $\epsilon$-accurate guarantee requires this quantity to be at most $\epsilon^2$.

For $\sigma>0$, the transient iteration complexity is the iteration threshold beyond which the transient terms in the proved bound are of the same order as the asymptotic term in Goal A or smaller. Justify the transient constants separately for layers with different communication configurations.

## Standard Assumptions

The constants $\mu_g,L_{f,0},L_{f,1},L_{g,1},L_{g,2},\sigma,\Delta_\Phi,\Delta_y,\Delta_z$ are independent of $n$, $\gamma_s^{-1}$, $K$, and the target accuracy $\epsilon$.

### Assumption 1. Smoothness and lower-level strong convexity

The following conditions hold for every $i\in[n]$.

1. $\nabla f_i$ is $L_{f,1}$-Lipschitz. $\nabla g_i$ is $L_{g,1}$-Lipschitz. $\nabla^2 g_i$ is $L_{g,2}$-Lipschitz.
2. $\|\nabla_ 2 f_i(x,y^\star(x))\|\le L_{f,0}$ for all $x$.
3. The $\mu_g$-strong convexity of $g_i$ in $y$ means that $g_i(x,y)\ge g_i(x,y')+\langle\nabla_y g_i(x,y'),y-y'\rangle+\frac{\mu_g}{2}\|y-y'\|^2$.


Define $L=\max\{L_{f,0},L_{f,1},L_{g,1},L_{g,2}\}$, $\kappa=L/\mu_g$.

### Assumption 2. Mixing matrices

For each $s\in\{x,y,z\}$, $W_s$ satisfies the stated nonnegativity, symmetry, double stochasticity, connectivity, and spectral conditions, including the additional condition for configurations (i) and (ii).

### Assumption 3. Communication matrices, stability, and implementation

The following conditions hold at each layer $s\in\{x,y,z\}$.

1. **Fixed-round vector implementation.** The layer admits an equivalent per-agent implementation using at most a fixed constant $D$ of $W_s$–vector products per iteration, independent of $n$, and only vector messages. The implementation does not require matrix square roots, matrix inverses, eigendecompositions, or matrix communication.
2. $A_s=A_s^\top$, $C_s=C_s^\top$, $B_s=B_s^\top$, $A_s\mathbf1=\mathbf1$, $C_s\mathbf1=\mathbf1$, and all entries of $A_s$ and $C_s$ are nonnegative.
3. $\operatorname{Null}(B_s)=\operatorname{Span}\{\mathbf1_n\}$.
4. Define $\bar C_s=C_s-J$ and $\bar I_n=I-J$. The augmented matrix
   $$
   \mathcal L_s=
   \begin{bmatrix}
   \bar C_s-B_s^2 & B_s \\
   -B_s & \bar I_n
   \end{bmatrix}
   $$
   satisfies $\rho(\mathcal L_s)<1$.

Under their stated spectral conditions, the five rows above satisfy these requirements.

### Assumption 4. Stochastic oracle

Let $\mathcal F_k$ denote all history before the draws for iteration $k$. At each agent $i$, conditional on $\mathcal F_k$, draw $\xi_i^k\sim\mathcal D_{f_i}$ and $\zeta_i^k\sim\mathcal D_{g_i}$ independently. Use $\xi_i^k$ for both upper-level derivatives and $\zeta_i^k$ for the three lower-level derivatives.

1. **Unbiasedness**
   $$
   \mathbb E[(l_i^k,b_i^k)\mid\mathcal F_k]=(\nabla_x f_i,\nabla_y f_i)(x_i^k,y_i^k),\qquad
   \mathbb E[v_i^k\mid\mathcal F_k]=\nabla_y g_i(x_i^k,y_i^k),
   $$
   $$
   \mathbb E[J_i^k\mid\mathcal F_k]=\nabla_{xy}^2g_i(x_i^k,y_i^k),\qquad
   \mathbb E[H_i^k\mid\mathcal F_k]=\nabla_{yy}^2g_i(x_i^k,y_i^k).
   $$
2. **Bounded variance**
   $$
   \mathbb E\!\left[\|l_i^k-\nabla_x f_i\|^2+\|b_i^k-\nabla_y f_i\|^2\mid\mathcal F_k\right]\le\sigma_x^2,
   $$
   $$
   \mathbb E\!\left[\|v_i^k-\nabla_y g_i\|^2\mid\mathcal F_k\right]\le\sigma_y^2,
   $$
   $$
   \mathbb E\!\left[\|J_i^k-\nabla_{xy}^2g_i\|_F^2+\|H_i^k-\nabla_{yy}^2g_i\|_F^2\mid\mathcal F_k\right]\le\sigma_z^2,
   $$
   where all deterministic terms are evaluated at $(x_i^k,y_i^k)$.
3. **Cross-agent independence.** Samples from distinct agents are independent conditional on $\mathcal F_k$.
4. **Cross-iteration independence.** Samples from distinct iterations are independent under the usual conditional filtration.

Set $\sigma=\max\{\sigma_x,\sigma_y,\sigma_z\}$. The case $\sigma=0$ gives a deterministic oracle. Report any additional draws or evaluations and include them in the resource counts.

### Assumption 5. Lower bounds and initialization

Each $f_i,g_i$ and $\Phi$ is bounded below. Define $\Delta_\Phi=\Phi(\bar x^0)-\inf_x\Phi(x)$ and

$$
\Delta_y:=\frac1n\left\|\mathbf y^0-\mathbf1\otimes y^\star(\bar x^0)\right\|^2,\qquad
\Delta_z:=\frac1n\left\|\mathbf z^0-\mathbf1\otimes z^\star(\bar x^0)\right\|^2.
$$

Any additional initial heterogeneity or augmented-system constants appearing in a reported bound must also be defined explicitly.

## Research Objective

Design a momentum mechanism or analyze an existing one within the three-layer single-loop template. The momentum layers, recursion, coefficient schedule, and coupling to $\alpha_k,\beta_k,\gamma_k$ are open. Give a fixed-round vector-only implementation, identify the layer configurations covered, and prove its actual finite-time bound on $S_K$. Report the rate and range the proof establishes. The following targets determine the strength of the bound.

**Goal A. Asymptotic rate.** Under Assumptions 1–5, the target stochastic term is $O(\mathrm{poly}(\kappa)\,\sigma/\sqrt{nK})$. The power of $\kappa$ is unrestricted. The deterministic target at $\sigma=0$ is $O(1/K)$.

**Goal B. Transient improvement.** At $\sigma>0$, compare the onset of the Goal A rate at the same per-layer configuration $(A_s,B_s,C_s,n)$. For a unified result on heterogeneous configurations, give the transient constants for each layer, including their dependence on $n,A_s,B_s,C_s,f_i,g_i$. A strict transient-order improvement reduces the power of $n$ (T1), reduces the power of an inverse spectral gap (T2), or eliminates a cross-term (T3). Support a claimed gain by a separation argument or ablation establishing its attribution to momentum. A class-wide lower bound is optional on this improvement route.

State the mechanism in full. Give the transient terms and the threshold for entering the Goal A regime when established. Report dependence on $\epsilon,n,\gamma_s,\sigma$, dimension, and initialization. Account for initialization and internal work. Give the per-agent and network-wide counts of stochastic-gradient evaluations, Jacobian/Hessian or corresponding vector-product evaluations, communication rounds, vector-message volume, and memory. Report total costs at the claimed accuracy and the per-iteration and peak quantities used for cost comparison. When relying on an external result, identify its source and version, state its relevant assumptions and conclusion, and justify its applicability and any conversion.

## Evaluation rules

The comparison baseline is the best-known applicable result fixed before release. Compare implementation costs with its registered executable implementation. A mandatory guarantee that requires stronger assumptions than Assumptions 1–5 or operations outside the permitted model is ineligible. A restriction to identical layer configurations is assessed under B. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

An eligible submission earns **10 base points** plus B and C, up to **100 points**.

| Dimension | Uncompensated loss | Parity or proved tradeoff | Strict net improvement | Proved optimum |
| --- | ---: | ---: | ---: | ---: |
| B. Stationarity bound and transient order | 0 | 20 | 35 | 50 |
| C. Implementation cost | 0 | 10 | 25 | 40 |

For B, a correct rate slower than Goal A earns 0. Compare the complete bound on the same configurations at matched budgets. Both upper tiers require Goal A and a unified guarantee with justified per-layer constants for heterogeneous configurations. A strict T1, T2 or T3 net gain attributable to momentum earns 35. Attaining and proving the optimal transient order over the entire allowed class of momentum mechanisms earns 50, including when the reference attains that order. Under ordinary comparison, homogeneous-only proofs, mere reparameterizations, and constant- or logarithmic-factor transient gains earn at most 20. A qualifying full-class optimality proof takes priority.

For C, compare the growth orders of per-agent communication rounds and vector-message volume per iteration, calls per iteration to each local oracle type, and peak memory at the same guarantee and layer configuration. A loss within the permitted model is scored in C. A strict saving in at least one order with no loss elsewhere earns 25. The full 40 points require **proved optimal cost or cost tradeoff**.
