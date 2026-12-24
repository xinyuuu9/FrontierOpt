# Q55. Nuclear-Norm Stationarity with Finite-Depth Matrix Updates

Let $1\le m\le n$, $r=m$, and consider $\min_{W\in\mathbb R^{m\times n}}\mathcal L(W)$ from an initial matrix $W_0$. The differentiable objective is bounded below and may be nonconvex. Assume there is $L_{\mathrm{op}}>0$ such that

$$
\|\nabla\mathcal L(U)-\nabla\mathcal L(V)\|_*
\le L_{\mathrm{op}}\|U-V\|_{\mathrm{op}}
\qquad\text{for all }U,V.
$$

Write $\Delta_{\mathcal L}=\mathcal L(W_0)-\inf_W\mathcal L(W)$. At each causal query point $W$, a fresh stochastic-gradient call returns $G$ such that, conditionally on the query history,

$$
\mathbb E[G\mid W]=\nabla\mathcal L(W),\qquad
\mathbb E[\|G\|_{\mathrm F}^2\mid W]\le\Gamma^2,\qquad
\mathbb E[\|G-\nabla\mathcal L(W)\|_{\mathrm F}^2\mid W]\le\sigma^2,\qquad
\|G\|_{\mathrm{op}}\le G_{\mathrm{op}}\ \text{a.s.}
$$

Here $\Gamma,G_{\mathrm{op}}>0$ and $\sigma\ge0$; the deterministic case $\sigma=0$ is part of the task. Valid upper bounds on $L_{\mathrm{op}},\sigma,G_{\mathrm{op}}$ and $\Delta_{\mathcal L}$ may be used for tuning and the horizon; $\Gamma$ may be analysis-only. The minimizer and minimum value are not supplied.

Use gradient momentum together with a **finite** number of matrix-polynomial steps to form matrix directions. One step is

$$
\mathcal N(Y)=\frac{15}{8}Y-\frac54(YY^\top)Y
                +\frac38(YY^\top)^2Y.
$$

State how the momentum is initialized, normalized and updated, how the finite depth and step radius are chosen, where each stochastic gradient is queried, and how an actual output matrix is formed. Any normalization must keep the matrix-polynomial input in its proved validity range. A method may use a different causal query or output rule, but must retain the stated finite matrix-polynomial direction mechanism; an exact polar-factor step alone does not satisfy this task.

## Research Objective

1. Provide a complete executable method and a finite-time guarantee for an actual, possibly randomized output $\widehat W$ satisfying

   $$
   \mathbb E\|\nabla\mathcal L(\widehat W)\|_*\le\varepsilon
   $$

   for every $\varepsilon>0$ in the declared regime. The guarantee must cover both $\sigma>0$ and $\sigma=0$, with all tuning choices and initialization conditions stated.
2. Derive a certified sufficient number of stochastic-gradient calls and iterations, exposing dependence on $\varepsilon,r,L_{\mathrm{op}},\Delta_{\mathcal L},\sigma,G_{\mathrm{op}}$, and any further parameter actually used. A quantitative bound weaker than the comparison baseline remains eligible.
3. Prove that the finite-depth direction is feasible and that any conversion from a relaxed or auxiliary stationarity criterion to the displayed nuclear-gradient guarantee is valid. Identify imported results with source/version, assumptions, conclusion, and their application to the submitted method.
4. Report gradient calls, matrix-polynomial depth and total steps, matrix multiplications and arithmetic, output-formation work, and peak storage. Include initialization, rejected trials, and all inner work.

A lower bound or necessity proof is optional and has no separate bonus. Complete results under explicitly stated stronger assumptions may be considered, with their restricted scope reflected in scoring. Submit the method, proofs, and costs in submission.tex.

## Evaluation rules

The comparison baseline is the best-known applicable result fixed before release. A literature search is optional. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. An eligible submission earns 10 base points. A, B and C each earn 0 for an uncompensated loss, 10 for parity, 20 for a strict net improvement, or 30 for a proved optimum.

A compares assumptions and information. B compares the expected ordinary nuclear-gradient norm and the complete deterministic and stochastic query budgets. C compares the charged finite-depth arithmetic and storage at equal iteration counts. Full credit requires a necessary boundary, a sharp corresponding guarantee over the allowed methods, or a proved optimal cost or cost tradeoff.
