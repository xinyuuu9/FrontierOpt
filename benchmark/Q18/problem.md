# Q18. First-Order Stationarity in Nonconvex Matrix Optimization

## Problem

Minimize a lower-bounded nonconvex objective $f:\mathbb R^{m\times n}\to\mathbb R$ from a given initial matrix $W_0$. Write $r=\min\{m,n\}$. Use the Frobenius inner product $\langle X,Y\rangle=\operatorname{tr}(X^\top Y)$. The spectral, Frobenius, and nuclear norms of a matrix are denoted by $\|\cdot\|_{\mathrm{op}}$, $\|\cdot\|_{\mathrm F}$, and $\|\cdot\|_*$, respectively.

In the reference setting, the Hessian is $s$-Lipschitz:

$$
\|\nabla^2 f(X)-\nabla^2 f(Y)\|_{\mathrm F\to\mathrm F}
\le s\|X-Y\|_{\mathrm F},
\qquad f(W_0)-\inf_W f(W)\le\Delta_0 .
$$

Here the Hessian acts on matrices, and $\mathrm F\to\mathrm F$ denotes its induced operator norm. The function is twice continuously differentiable. The initial-gap bound $\Delta_0$ and a valid $s$ may be supplied for tuning.

The algorithm may query the exact gradient $\nabla f(W)$ at a matrix of its choice. Each call returns one full gradient and counts as one query. Any objective values, Hessians, or curvature quantities used to justify a proof are available to the algorithm only if it can obtain them from the allowed information. State and justify any additional inputs.

## Task

Design and analyze a deterministic first-order method. Give its updates, tuning rule, and a finite-time upper bound for

$$
\frac{1}{T}\sum_{t=0}^{T-1}\|\nabla f(W_t)\|_*.
$$

For every $0<\epsilon\le1$ in the claimed regime, specify how the method selects an iterate $\widehat W$ and prove when the finite-time bound guarantees $\|\nabla f(\widehat W)\|_*\le\epsilon$. If claiming a target-accuracy query bound, justify that the tuning inputs are available when used.

Report full parameter dependence and count gradient queries, auxiliary computation, and peak additional memory, including initialization and output selection. For claimed parallel gains, report query rounds, peak parallel width, and peak memory jointly and count every simultaneously live workspace.

For each external result used, give its source and version, relevant assumptions and conclusion, and explain how it applies. Clearly identify which parts of the proof use cited results. Reproof is optional when applicability is established.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release.

A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0.

Complete finite-horizon results on a nontrivial declared class are eligible. Compare target-accuracy claims only on a regime where both guarantees can be certified.

An eligible submission earns 10 base points. Each of A, B and C earns 0 for an uncompensated loss, 10 for parity, 20 for a proved strict net improvement, or 30 for an attained and proved optimum. The maximum total is 100.

A evaluates objective assumptions and tuning inputs. B evaluates the finite-horizon mean unsquared nuclear norm, or an implementable target-accuracy query guarantee. Full C credit requires proved optimal cost or cost tradeoff, including peak live memory and any claimed parallel resources. Full A credit requires an attained and proved boundary on assumptions or information for the specified guarantee.
