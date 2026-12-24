# Q32. Feasibility and stationarity for a fixed-penalty iteration

Consider minimizing a smooth, possibly nonconvex function $f:\mathbb R^n\to\mathbb R$ subject to smooth, possibly nonlinear equalities $c(x)=0$, where $c:\mathbb R^n\to\mathbb R^m$. Write $A(x)=[\nabla c_1(x),\ldots,\nabla c_m(x)]$. The available first-order information consists of exact objective gradients, constraint values and constraint Jacobians.

Study the following deterministic iteration. Fix $\beta,\rho>0$ independently of the target accuracy and the iteration horizon. With $A_k=A(x_k)$, compute

$$
\begin{aligned}
(\beta I+\rho A_kA_k^\top)p_k
  &=-\nabla f(x_k)-A_k\bigl(\lambda_k+\rho c(x_k)\bigr),\\
x_{k+1}&=x_k+p_k,\\
\lambda_{k+1}&=\lambda_k+\rho c(x_{k+1}).
\end{aligned}
$$

The primal equation is solved exactly. Algebraically equivalent implementations are allowed. For a generated pair define

$$
R_j^2=\|\nabla f(x_j)+A(x_j)\lambda_j\|^2+\|c(x_j)\|^2 .
$$

## Required submission

1. **Conditions for running the method.** State regularity and initialization conditions on a class that includes nonconvex objectives and nonlinear constraints. Give admissible fixed parameter choices or prove that the stated parameter conditions are feasible. Prove that the iteration is well defined and that the multipliers have a uniform bound independent of horizon and accuracy. If the proof uses estimates valid only on a local region, justify their use along the trajectory from conditions on problem data and initialization.
2. **Accuracy at a generated pair.** For every 0<ε<1, give a deterministic rule returning a generated pair with Rⱼ≤ε and prove a finite worst-case iteration bound with its dependence on the problem data. State the finite-horizon guarantee it uses. A further target is a bound on the mean squared residual for a uniform index j in {2,…,K}, K≥2. A best-pair bound alone or a slower valid rate remains eligible.
3. **Resources.** Bound the counts of gradient, constraint and Jacobian evaluations and exact linear solves through the returned pair. Describe per-step linear algebra and storage in a declared representation. Include initialization, internal work and residual evaluation for selecting the output, allowing reuse of previously computed data.

Identify the source of any imported result and justify its application to the stated assumptions and output.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (assumptions, starts and fixed parameters), B (residual and iteration bounds) and C (implementation cost) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
