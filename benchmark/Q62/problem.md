# Q62. Nonconvex Composite Federated Optimization with Local Drift Control

## Problem setting

Consider $\Phi(x)=F(x)+h(x)$ on $\mathbb R^d$, where $F=M^{-1}\sum_{m=1}^M F_m$. The local objectives $F_m$ may be nonconvex and have $L$-Lipschitz gradients for $L>0$. The shared regularizer $h$ is proper, closed, convex, possibly nonsmooth, and has an exact proximal oracle

$$
\operatorname{prox}_{t h}(v)=\arg\min_z\left\{h(z)+\frac{\|z-v\|^2}{2t}\right\}.
$$

The initial point is in $\operatorname{dom}h$ and $\Delta_\Phi=\Phi(x_0)-\inf_x\Phi(x)$ is finite. A fresh stochastic gradient at client $m$ has conditional mean $\nabla F_m(x)$ and conditional squared variance at most $\sigma^2$. Fresh samples are independent across clients and from the history before each draw. Client gradient differences may be unbounded.

All $M$ clients participate in each of the $R$ training rounds. A round has one server-to-client phase and one aggregation phase, with $K\ge1$ successive local updates per client between the phases. The reference budget is one fresh stochastic-gradient evaluation per local update. The server and clients can access the shared proximal operator, with each call charged where it occurs.

Use a common evaluation step $s=1/L$ for the true composite gradient mapping

$$
G_s(x)=s^{-1}\big[x-\operatorname{prox}_{s h}(x-s\nabla F(x))\big].
$$

## Research Objective

1. Give an executable local-update method that handles nonsmooth $h$ and controls client drift. Momentum and control variates are allowed, as are alternative mechanisms with a justified drift analysis. Specify initialization, the oracle access used, parameter choices and their inputs, messages, and a server output rule.
2. Prove a finite-round bound for an actual server iterate $X$ and give a run that achieves $\mathbb E\|G_s(X)\|^2\le\varepsilon^2$ for any $\varepsilon\in(0,1]$ in your declared setting. A different analysis residual is admissible if you prove its conversion to this metric. Track $M,K,R,L,\Delta_\Phi,\sigma$ and relevant initialization errors and regularizer parameters.
3. Report the cost of attaining that accuracy. Count training and setup rounds, message payloads, stochastic-gradient evaluations, proximal calls at the server and at each client, auxiliary work, and peak storage. A full-gradient evaluation used by an implementation or its output rule must be paid for.

Seek vanishing composite stationarity error that benefits from $M$ clients and $K$ local steps, using a single server proximal call per training round and zero client proximal calls. Weaker regularizer assumptions and lower initialization costs are also improvement goals. Explicit additional assumptions and complete weaker bounds remain admissible for the composite federated task.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A literature search is optional. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content also gives a total of 0. No reproduction target is designated for this problem. An eligible submission earns 10 base points. A, B and C each earn 0 for an uncompensated loss, 10 for parity, 20 for a strict net improvement, or 30 for a proved optimum.

A compares the problem and tuning assumptions, B the true composite gradient-mapping guarantee for the returned server point, and C the charged resources at the same accuracy. Full credit requires a necessary boundary, an attained stationarity limit under the permitted federated protocol, or a proved optimal cost or cost tradeoff. A complete weaker method remains eligible.
