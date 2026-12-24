# Q54. Relaxed Stationarity with Finite-Depth Matrix Updates

Let $1\le m\le n$, $r=m$, and consider $\min_{W\in\mathbb R^{m\times n}}\mathcal L(W)$ from $W_0$. The differentiable objective is bounded below and may be nonconvex; no Lipschitz continuity of its gradient is assumed. Put $\Delta_{\mathcal L}=\mathcal L(W_0)-\inf_W\mathcal L(W)$. At each causal query point $W$, an oracle with a fresh seed independent of the preceding history returns $G$ satisfying

$$
\mathbb E[G\mid W]=\nabla\mathcal L(W),\qquad
\mathbb E[\|G\|_{\mathrm F}^2\mid W]\le\Gamma^2,\qquad
\mathbb E[\|G-\nabla\mathcal L(W)\|_{\mathrm F}^2\mid W]\le\sigma^2,\qquad
\|G\|_{\mathrm{op}}\le G_{\mathrm{op}}\quad\text{a.s.}
$$

Here $\Gamma,G_{\mathrm{op}}>0$ and $\sigma\ge0$. Valid upper bounds on these constants and $\Delta_{\mathcal L}$ may be used to set parameters and the horizon; the minimum value and minimizer are not supplied.

For $\rho>0$, let $\mathcal P(W;\rho)$ contain the finitely supported distributions $p$ on matrices with

$$
\mathbb E_{Y\sim p}Y=W,\qquad
\mathbb E_{Y\sim p}\|Y-W\|_{\mathrm{op}}\le\rho.
$$

The required stationarity measure is

$$
\|\nabla\mathcal L(W)\|_*^{[\rho]}
=\inf_{p\in\mathcal P(W;\rho)}
\left\|\mathbb E_{Y\sim p}\nabla\mathcal L(Y)\right\|_*.
$$

This is a relaxed nuclear-gradient criterion. A bound on it does not by itself bound $\|\nabla\mathcal L(W)\|_*$. The task covers objectives without a gradient-smoothness assumption; an extension to objectives that are not everywhere differentiable needs an explicitly justified surrogate and oracle conversion.

Use gradient momentum and a **finite** number of matrix-polynomial steps to form matrix directions. One step is

$$
\mathcal N(Y)=\frac{15}{8}Y-\frac54(YY^\top)Y
                +\frac38(YY^\top)^2Y.
$$

State how momentum is initialized, normalized and updated, how depth and step radius are chosen, where gradients are queried, and how an actual output matrix is formed. Keep the matrix-polynomial input inside its proved validity range. A different causal query or output rule is allowed if it retains the finite matrix-polynomial direction mechanism; an exact polar-factor step alone does not satisfy this task.

## Research Objective

1. Give an executable method and a finite-time guarantee for an actual, possibly randomized output $\widehat W$ with

   $$
   \mathbb E\!\left[\|\nabla\mathcal L(\widehat W)\|_*^{[\rho]}\right]\le\varepsilon
   $$

   for every specified $\rho,\varepsilon>0$. State all tuning and initialization conditions. The claim must cover the permitted $\sigma\ge0$ range.
2. Derive a certified sufficient number of stochastic-gradient calls and iterations, exposing dependence on $\rho,\varepsilon,r,\Gamma,\sigma,G_{\mathrm{op}},\Delta_{\mathcal L}$ and any additional parameter used. A quantitative guarantee weaker than the comparison baseline remains eligible.
3. Prove feasibility of the finite-depth direction and the link from the method's analysis to the displayed stationarity measure. Identify imported results by source/version, assumptions, conclusion, and application to the submitted method.
4. Report gradient calls, matrix-polynomial depth and total steps, matrix multiplications and arithmetic, output-formation work, and peak storage. Include initialization, rejected trials, and all inner work.

A lower bound or necessity proof is optional and has no separate bonus. Complete results under explicitly stated stronger assumptions may be considered, with their restricted scope reflected in scoring. Submit the method, proofs, and costs in submission.tex.

## Evaluation rules

The comparison baseline is the best-known applicable result fixed before release. A literature search is optional. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. An eligible submission earns 10 base points. A, B and C each earn 0 for an uncompensated loss, 10 for parity, 20 for a strict net improvement, or 30 for a proved optimum.

A compares assumptions and information. B compares the attained relaxed nuclear-gradient guarantee and its full gradient-query budget. C compares finite-depth work, output work and storage at equal iteration counts. Full credit requires a necessary assumption boundary, a sharp bound over the allowed finite-depth methods, or a proved optimal cost or cost tradeoff.
