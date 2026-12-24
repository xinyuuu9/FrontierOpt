# Q52. First-Order Methods for Multi-Objective Bilevel Stationary Relaxation

## Problem

Let $x\in\mathbb R^{d_x}$ and $y\in\mathbb R^{d_y}$, and let $f_1,\ldots,f_m$ and $g$ be differentiable real-valued functions, where $m\ge2$. The motivating bilevel problem is

$$
\min_{x,y}\bigl(f_1(x,y),\ldots,f_m(x,y)\bigr),
\qquad y\in\operatorname*{arg\,min}_{u\in\mathbb R^{d_y}}g(x,u).
$$

The lower-level objective may be nonconvex. The task concerns its **lower-level stationary relaxation**, whose exact feasible set is

$$
\mathcal S=\{(x,y):\nabla_y g(x,y)=0\}.
$$

A stationary point of $g(x,\cdot)$ need not be a global minimizer. Any claim about the original bilevel feasible set must therefore be justified separately.

To make feasibility and Pareto stationarity comparable, use the following gap and relaxed sets. Choose a fixed parameter $\gamma>0$ and establish conditions under which

$$
q_\gamma(x,y)
=g(x,y)-\inf_{u\in\mathbb R^{d_y}}
\left\{g(x,u)+\frac{\|u-y\|^2}{2\gamma}\right\}
$$

is finite and nonnegative and satisfies $q_\gamma(x,y)=0\iff(x,y)\in\mathcal S$. The admissible range of $\gamma$ is part of the submission. For $z=(x,y)$, define

$$
\mathcal F_\eta=\{z:q_\gamma(z)\le\eta\},\qquad
\Delta_{m-1}=\left\{\lambda\in\mathbb R^m_+:\sum_i\lambda_i=1\right\},
$$

$$
\mathcal R(z;\eta)=
\inf_{\lambda\in\Delta_{m-1},\ n\in N_{\mathcal F_\eta}(z)}
\left\|\sum_{i=1}^m\lambda_i\nabla f_i(z)+n\right\|,
\qquad z\in\mathcal F_\eta,
$$

where $N_{\mathcal F_\eta}(z)$ is the limiting normal cone. A proved upper certificate for $\mathcal R$ is acceptable. If a gradient-multiplier certificate is used, prove that it gives a normal vector and account for feasibility and complementarity.

No analytic regularity, boundedness, curvature, error-bound, or trajectory assumptions beyond this basic setting are supplied. Choose and justify the assumptions required by your result. Aim for a nontrivial class that includes nonconvex lower-level objectives; stronger assumptions are evaluated through the assumption scores. Assumptions must define a nonempty, meaningful problem class and must not simply assume the convergence conclusion.

## Available Information and Resources

At a queried point, the algorithm may obtain the value and gradient of an individual $f_i$, or the value and gradient of $g$. Count each component-function query separately; querying all $m$ upper objectives counts as $m$ queries. Repeated evaluations at different points are separate queries.

Exact Hessians, Hessian-vector products, lower-level minimizers, proximal minimizers, and exact evaluations of the infimum in $q_\gamma$ are not supplied as unit-cost primitives. If an internal approximation or optimization routine is used, construct it from the permitted information, prove the required accuracy, and include its cost. Quantities defined through an infimum or a normal cone may be used in the analysis, but their exact values are not available to an output-selection rule without an implementation and its associated cost.

The required setting is deterministic. Stochastic extensions are optional.

## Research Objective

1. **Assumptions and target.** State all assumptions, constants, domains, and parameter ranges. Establish that the gap and stationarity target are well defined. Explain the distinction between lower-level stationarity and global lower-level optimality. If preferences or a scalarization are used, define them and justify their relationship to the vector objective.
2. **Algorithm and output.** Specify all updates, initialization, parameter choices, internal accuracies, stopping or horizon rules, and an implementable rule returning one point $\widehat z_T$. The choice of $\gamma$ must be fixed for the theorem being compared; changing the scale or target with $T$ requires an explicit conversion to a common target.
3. **Finite-time convergence.** Prove quantitative bounds on $q_\gamma(\widehat z_T)$ and $\mathcal R(\widehat z_T;\eta_T)$ for the same returned point, with $\eta_T\ge q_\gamma(\widehat z_T)$. A nonvanishing but finite, explicitly controlled gap bound together with a vanishing Pareto-stationarity bound is an admissible weaker result. Simultaneous convergence of both residuals to zero is a research target, not an eligibility gate. State whether $\eta_T$ is prescribed or chosen dynamically, and prove any asserted conversion to $\|\nabla_y g(\widehat z_T)\|$. A residual bound on $\mathcal F_{q_\gamma(\widehat z_T)}$ does not by itself establish the same bound on a different, prescribed relaxed set or on $\mathcal S$.
4. **Parameter and cost accounting.** Report dependence on the target tolerances, $m$, $d_x,d_y$, regularity and curvature constants, any preference and smoothing parameters, and initial errors. Count upper and lower component queries, initialization, internal work, scalar arithmetic and elementary-function evaluations, and working memory in stored scalar words. Derive total costs at the claimed accuracy using a single compatible parameter scheme.

Assumption-necessity results, lower bounds and proofs of minimum resources are optional. They can establish a scored limit. The algorithm and its finite-time guarantee are mandatory. Any claim of global lower-level optimality requires its own assumptions and proof.

For any imported theorem, lemma, algorithm, or bound, identify the source and version, state the relevant hypotheses and conclusion, and explain applicability and any required conversion. A full reproduction of a standard proof is unnecessary when these points are clear.

## Evaluation

The comparison baseline is the best-known applicable result fixed before release. A literature search is optional. Maximum score: 100. A confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0, even in an optional claim. Missing mandatory content or pure reproduction also gives a total of 0. An eligible submission earns 10 base points. Each of the nine items earns 0 for an uncompensated loss, 10/3 for parity, 20/3 for a strict net improvement, or 10 for a proved optimum.

A1–A3 compare analytic regularity, lower-level geometry and boundedness. B1–B3 compare stationarity at controlled feasibility, the joint rate and the remaining parameters/output guarantee. C1–C3 compare extra component queries, arithmetic and working memory separately. Full credit requires a necessary assumption boundary, an attained limiting guarantee, or the proved minimum for the particular resource. For quantitative B/C optimality certificates only, a specified fixed-degree polylogarithmic gap is permitted. A proved optimal tradeoff also earns full credit within a jointly measured cost item.
