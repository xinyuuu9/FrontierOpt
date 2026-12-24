# Q33. Finite-horizon localization of a stochastic linearized augmented Lagrangian method

Consider the possibly nonconvex problem

$$
\min_{x\in\mathbb R^n} f(x)=\mathbb E[F(x;\xi)]
\qquad\text{subject to}\qquad c(x)=0,
$$

with deterministic nonlinear constraints $c:\mathbb R^n\to\mathbb R^m$. Write $A(x)=[\nabla c_1(x),\ldots,\nabla c_m(x)]$ and define the squared KKT residual using the **population** objective,

$$
\mathcal R(x,\lambda)^2=\|\nabla f(x)+A(x)\lambda\|^2+\|c(x)\|^2.
$$

All norms are Euclidean or the induced operator norm. The analysis must accommodate instances whose smoothness and oracle conditions hold only on an open set $U$. Available evaluations are exact $c,A$ and sample gradients $\nabla F(\cdot;\xi)$. A sampled realization may be queried at two points and each gradient evaluation counts. State which problem constants and localization data the algorithm uses.

Use an estimator $v_k$ built from the sampling history. The required primal step and multiplier update are

$$
\begin{aligned}
(\beta I+\rho A_k A_k^\top)p_k &=-v_k-A_k(\lambda_k+\rho c(x_k)),\qquad A_k=A(x_k),\\
x_{k+1}&=x_k+p_k,\qquad
\lambda_{k+1}=\lambda_k+\rho c(x_{k+1}).
\end{aligned}
$$

Fix $\beta,\rho>0$ independently of the horizon and target accuracy. Choose the estimator, sampling schedule and localization conditions.

## Required result

1. **Specify one stopped attempt.** For an integer horizon $K\ge2$ and a risk budget $0<\delta<1$, start at $x_0\in X_\delta\subseteq U$. Describe the initialization, sampling, parameter choices, and a measurable safeguard $X_\delta$ for which exit can be detected. An exact membership test may be supplied as a resource. Put $\tau=\inf\{k\ge1:x_k\notin X_\delta\}$, with $\inf\varnothing=\infty$, and stop at the first exit or completion of $K$ steps. Give sufficient conditions on the instance, oracle and safeguard that can be verified from their mathematical properties. For each admissible $\delta$, these conditions must support arbitrarily large horizons with the same instance, fixed method parameters and safeguard. Justify all uses of local regularity up to and including the step that can trigger exit. Assuming that the trajectory stays in the regularity region throughout the horizon does not establish this result.
2. **Prove both guarantees for that attempt.** Show that $\mathbb P(\tau\le K)\le\delta$ whenever the stated conditions hold. Independently of the attempted trajectory and oracle samples, draw $J$ uniformly from $\{2,\ldots,K\}$. Prove an explicit bound on $\mathbb E[\mathcal R(x_J,\lambda_J)^2\mid \tau>K]$ that vanishes as $K\to\infty$ for fixed admissible data and $\delta$. Identify its dependence on $K,\delta$, initialization, regularity and noise. A failed attempt may report exit. Restarting is optional.
3. **Account for the work.** For the same tuning, bound the work of one attempt, including initialization, attempted steps through exit, sample-gradient evaluations, constraint and Jacobian calls, linear solves and safeguard tests. Identify any additional operations required by the estimator or safeguard. Give a sufficient horizon and the resulting cost at conditional mean-square residual at most $\varepsilon^2$, for $0<\varepsilon<1$. State the probabilistic meaning of each cost bound.

Identify the source of any imported result and justify its application to the oracle, stopping rule and stated output.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions receive 10 base points, up to 100 points in total.

Score A (local assumptions and information), B (exit probability and conditional stationarity) and C (the work of one stopped attempt) separately. Each earns 0 for an uncompensated loss, 10 for parity or no overall winner after comparison, 20 for a strict net improvement, or 30 for an attained and proved optimum. For C, full credit requires a proved optimal cost or cost tradeoff.
