# Q08. Scalar-Query Stationarity in a Fixed Matrix Subspace

## Setting

Develop a forward-only algorithm for nonconvex stochastic optimization in a fixed activation-informed low-rank parameterization:

$$
\min_{\beta\in\mathbb R^k}\phi(\beta),\qquad
\phi(\beta)=F(\theta_0+U\beta)=\mathbb E_\xi h(\beta;\xi),\qquad
h(\beta;\xi)=\mathcal L(\theta_0+U\beta;\xi).
$$

Here $F(\theta)=\mathbb E_\xi\mathcal L(\theta;\xi)$ is differentiable, $\theta_0\in\mathbb R^d$ is frozen, and $U\in\mathbb R^{d\times k}$ is a fixed orthonormal embedding, $U^\top U=I_k$. For $N_{\mathrm{lay}}$ adapted linear layers, a layer $\ell$ with weight $W_\ell\in\mathbb R^{m_\ell\times n_\ell}$ uses

$$
W_{\ell,\mathrm{eff}}=W_\ell+P_\ell B_\ell,\qquad
P_\ell^\top P_\ell=I_{r_\ell},\qquad
B_\ell\in\mathbb R^{r_\ell\times n_\ell},\qquad
k=\sum_{\ell=1}^{N_{\mathrm{lay}}}r_\ell n_\ell.
$$

The supplied basis $P_\ell\in\mathbb R^{m_\ell\times r_\ell}$ consists of leading right singular vectors of a calibration activation matrix. The vector $\beta$ collects the entries of all $B_\ell$, with initial value $\beta_0$, and $U$ denotes the resulting block embedding; it need not be materialized. The bases remain fixed. Condition all guarantees on the supplied calibration output, with training samples drawn independently of calibration. No additional activation or derivative oracle is supplied during optimization.

Use only scalar evaluations of $h(\beta;\xi)$ at arbitrary coefficient states. Fresh samples are independent draws from the training distribution; retained samples may be reevaluated at multiple, adaptively chosen states. Every scalar evaluation counts separately. Gradients, directional derivatives, Hessian products, and backpropagation are unavailable.

## Standard Assumptions

Assume

$$
\|\nabla\phi(\beta)-\nabla\phi(\beta')\|\le L\|\beta-\beta'\|,\qquad
\phi_{\inf}:=\inf_\beta\phi(\beta)>-\infty,\qquad
\phi(\beta_0)-\phi_{\inf}\le\Delta_0.
$$

Sample functions $h(\cdot;\xi)$ are almost surely continuously differentiable, and for every fixed $\beta$,

$$
\mathbb E_\xi\nabla h(\beta;\xi)=\nabla\phi(\beta),\qquad
\mathbb E_\xi\|\nabla h(\beta;\xi)-\nabla\phi(\beta)\|^2\le\sigma^2.
$$

These gradients specify the function class and are not oracle outputs. Fresh-sample identities hold conditionally on the history before sampling; claims involving reused samples must account for their dependence on that history. No sample-wise gradient Lipschitz bound, mean-squared gradient smoothness, bounded full gradients, or independent additive value-noise model is assumed. Regularity constants, noise bounds, and initial errors are independent of target accuracy. The case $\sigma=0$ is included.

## Task

1. Design an algorithm with a rigorous quantitative complexity guarantee, aiming to improve on the baseline in a clearly stated comparison regime. Give its updates, complete estimator definitions, parameter choices, and a finite-time proof that, for $0<\epsilon\le1$,

   $$
   \mathbb E\|\nabla\phi(\beta_{\hat t})\|^2\le\epsilon^2.
   $$

   Specify how $\hat t$ is selected. The guarantee concerns the true subspace gradient at that output.
2. A lower bound is optional. If you claim complexity optimality, prove or justify a matching lower bound for your executable method in the same scalar-oracle and sample-reuse model. For any lower bound you give, state its scope and quantify the gap.
3. State all assumptions and report dependence on $\epsilon,k,d,L,\sigma,\Delta_0$, layer ranks and sizes, and any additional parameters. Report total scalar queries, fresh samples, sequential query rounds and parallel width, auxiliary computation, and peak additional memory, including initialization, retained samples, and basis application. Distinguish a supplied basis from an end-to-end calibration procedure and charge the latter's forward passes, decomposition work, and memory.

**Parallel-memory convention.** For simultaneous calls, peak memory must include every independently live worker workspace and every simultaneously live weight/activation state. A shared or batched workspace may be counted once only when the submission specifies a realizable shared-buffer schedule with no duplicated live state. Sequential streaming cannot be reported as full parallel width.

The target is stationarity of $\phi$ in the fixed subspace; a full-model stationarity claim requires a separate bound on the orthogonal gradient component.

Cite the source and version of each external result you use. State what it establishes, justify its application here, and identify your own contribution.

## Evaluation Rules

A correct, complete submission earns 10 base points. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. A valid restricted result remains eligible.

**A. Assumptions and information**, **B. Scalar-query complexity**, and **C. Additional overhead** each earn 0 for an uncompensated loss, 10 for parity with the best-known applicable result fixed before release, 20 for a strict net improvement, or 30 for a proved optimum (in C, a proved optimal cost or cost tradeoff).

For B, choose any of three settings: zero centered gradient variance, a positive variance budget under the standard assumptions, or that same budget with uniformly Lipschitz sample gradients almost surely. For 20 or 30 points, cover every permitted dimension and the nontrivial accuracy range $0<\varepsilon\le1$, $\varepsilon^2<2L\Delta_0$ in at least one setting. Account separately for accuracies reached at initialization. An improved upper bound alone can earn 20. An attained upper bound with a matching lower bound can earn 30.
