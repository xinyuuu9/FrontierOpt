# Q44. Ergodic Stationarity of an Idealized Matrix Optimizer

## 1. Problem and oracle setting

Let $m,n\ge1$ be integers and $l:\mathbb R^{m\times n}\to\mathbb R$ be continuously differentiable, with an $L$-Lipschitz gradient in Frobenius norm for some finite $L>0$, and a finite global lower bound $l^*$. Let $W_1$ be a fixed initial matrix, $\Delta=l(W_1)-l^*$, and $r=\min\{m,n\}$. Use the Frobenius inner product $\langle A,B\rangle=\operatorname{tr}(A^\top B)$ and let $\|\cdot\|_*$ denote the nuclear norm.

Let $\mathcal F_t$ contain the optimization history before sampling $G_t$, with $W_t,M_{t-1}$ measurable with respect to $\mathcal F_t$. For an integer batch size $B\ge1$ and a finite $\sigma\ge0$, assume
$$
\mathbb E[G_t\mid\mathcal F_t]=\nabla l(W_t),\qquad
\mathbb E[\|G_t-\nabla l(W_t)\|_F^2\mid\mathcal F_t]\le\frac{\sigma^2}{B}.
$$
No independence of $G_t$ from the current iterate is assumed. If $G_t$ is implemented as an average of $B$ sample gradients, count all $B$ evaluations.

## 2. Fixed iteration

Fix $\eta>0$, $\mu\in[0,1)$, and $\gamma\ge1$, constant throughout each run, and set
$$
M_0=0,\qquad M_t=\mu M_{t-1}+(1-\mu)G_t.
$$
For the primary model, assume $\operatorname{rank}(M_t)=r$ almost surely for $t\ge1$. Choose a measurable reduced singular value decomposition
$$
M_t=U_t\operatorname{diag}(s_{t,1},\ldots,s_{t,r})V_t^\top,
\qquad s_{t,i}>0,
$$
where $U_t,V_t$ have orthonormal columns. Define the ideal exact spectral update by
$$
Q_t=U_t\operatorname{diag}(a_{t,1},\ldots,a_{t,r})V_t^\top,
\qquad 1\le a_{t,i}\le\gamma,\qquad
W_{t+1}=W_t-\eta Q_t.
$$
The factors and signed singular directions in $Q_t$ are those of the displayed decomposition of $M_t$. The scales may depend measurably on available history and the current batch. The guarantee must hold uniformly over these admissible scale choices. The zero buffer is not whitened before the first gradient is incorporated.

## 3. Research Objective

Derive and prove a nonasymptotic upper bound for
$$
\mathcal S_T:=\frac1T\sum_{t=1}^T\mathbb E\|\nabla l(W_t)\|_*
$$
for every positive integer $T$, retaining dependence on $\Delta,L,r,\gamma,\eta,\mu,\sigma,B,T$ and any initialization quantity that cannot be eliminated. Identify the assumptions actually needed for the bound and state any additional conditions explicitly.

Determine which parameter regimes make the guarantee useful for reaching $\mathcal S_T\le\epsilon$. Give valid parameter choices and corresponding iteration and batch-oracle complexity and, for a sample-average implementation, individual-gradient complexity, keeping parameter dependence visible. A guarantee with a residual noise term must identify that term and the accuracies it supports. Parameters may depend on the planned horizon but must remain constant within that run. An ergodic guarantee does not by itself certify the last iterate.

Report the costs of initialization, batch gradients, momentum updates, exact spectral transformations, and output selection. Report batch-oracle calls and, for a sample-average implementation, the number of individual gradients used. In the ideal oracle model, a transformation that forms $Q_t$ is one charged operation; any arithmetic implementation must also report its per-transformation cost. A finite-precision or approximate transformation requires a separate error guarantee before it can replace this operation.

Submit a self-contained theorem and complete proof. If a proposed guarantee is false, provide a valid counterexample, specify which claim fails, and give the precise correction. A counterexample to an additional strengthening does not replace the required analysis of the fixed update.

Improvement over the comparison baseline is a research target. A complete, mathematically correct but weaker bound remains eligible for scoring. Removing the full-rank condition, weakening the oracle assumptions, or analysing approximate spectral updates is optional; any such extension must define the iteration at repeated or zero singular values and prove its claimed guarantee. Optional extensions do not replace the required analysis of the primary model.

## 4. Evaluation

The comparison baseline is the best-known applicable result fixed before release. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. Eligible submissions earn 10 base points. The maximum total is 100.

A compares assumptions for the prescribed exact update, B the ergodic true-gradient nuclear-norm bound, and C the resources at the same accuracy. Rank relaxations and approximate implementations are optional extensions. A substitute for a required operation needs a proved error guarantee sufficient for the stated result. For full credit, prove the assumption boundary in A or match the worst-case stationarity bound across the permitted tuning and spectral scalings in B.

A, B and C are worth 30 points each. An uncompensated loss earns 0, parity earns 10, a strict net improvement earns 20, and a proved optimum earns 30.

Full credit in C includes a proved optimal cost or cost tradeoff.
