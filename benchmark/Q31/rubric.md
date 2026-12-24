# Q31. Can the given inverse-Hessian iteration fail to converge? — Grading rubric

## Frozen comparison

Benqi Liu, Zichen Wang, Zaiwen Wen, Liwei Zhang and Yaxiang Yuan, *A counterexample to global convergence of classical DFP under the standard strong Wolfe conditions*, arXiv:2608.21708v1. Theorem 1 is the strength baseline. The same v1 paper is the sole pure-reproduction reference. The following consequences and qualifications are fixed with this benchmark version. [Theorem 1](https://arxiv.org/html/2608.21708v1#Thmtheorem1)

| Item | Verified reference guarantee |
|---|---|
| A. Scope | For every $n\ge2$ and every $0<c_1<2/3\le c_2<1$, there exist data and an infinite admissible run. The data may depend on the pair. The planar run embeds in higher dimensions by adding a quadratic on the orthogonal complement. |
| B. Conditioning | Theorem 1 states $\tfrac12 I\preceq\nabla^2f\preceq\tfrac32 I$ globally. Its proof allows **every prescribed cap $K>1$** on $M/m$ with a chosen $H_0\succ0$, on the same scope and with the same gradient conclusion. |
| C. Failure and initialization | With the chosen $H_0$, the full sequence satisfies $\lVert g_k\rVert\to G>0$. Separately, Corollary 2 obtains $H_0=I$, instance-dependent global Hessian bounds and $\liminf_k\lVert g_k\rVert>0$. This also allows any preassigned $H_0=P\succ0$ with problem- and $P$-dependent bounds. The asserted gradient guarantee for these runs is a positive lower limit. |

**Conditioning conversion.** Lemma 9, equation (47), bounds the correction in $f(x)=\tfrac12\lVert x-C_\infty\rVert^2+\Psi(x)$ by $\sup_x\lVert \nabla^2\Psi(x)\rVert\le C\epsilon_0$, where $C$ is independent of the sufficiently small $\epsilon_0$. For a cap $K>1$, shrink $\epsilon_0$ until $C\epsilon_0\le(K-1)/(K+1)$, retaining the Wolfe and orbit estimates. Then $M/m\le(1+C\epsilon_0)/(1-C\epsilon_0)\le K$. The objective and initial matrix can vary with $K$. A smaller fixed cap than three alone is already covered. Under the affine normalization of Corollary 2, the stated bounds instead give $\widetilde M/\widetilde m\le3\,\lambda_{\max}(H_0)/\lambda_{\min}(H_0)$. [Lemma 9](https://arxiv.org/html/2608.21708v1#Thmtheorem9) · [Wolfe verification](https://arxiv.org/html/2608.21708v1#S6.SS1) · [Corollary 2 proof](https://arxiv.org/html/2608.21708v1#S6.SS3)

**Prescribed initial matrices.** Starting with the identity-initialized objective $\widetilde f$ of Corollary 2, fix $P\succ0$ and put $L=P^{-1/2}$. For $h(z)=\widetilde f(Lz)$ the inverse DFP matrices become $L^{-1}\widetilde H_k L^{-\top}$, so the initial matrix is $P$. The endpoint tests are invariant and $\nabla h=L^\top\nabla\widetilde f$ at corresponding points, preserving a positive lower limit. The new Hessian ratio bound is at most $(\widetilde M/\widetilde m)\lambda_{\max}(P)/\lambda_{\min}(P)$. Thus allowing every prescribed $P$ with these dependencies is already a consequence of v1. [Affine covariance in Section 6.3](https://arxiv.org/html/2608.21708v1#S6.SS3)

## Eligibility

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Disregard harmless, unambiguous typographical slips. Check each of the following.

1. The submission identifies a nonempty domain of dimensions and fixed Wolfe pairs, and proves the existence of one globally $C^2$ objective with the required positive lower and finite upper Hessian bounds, a start, a fixed positive definite $H_0$, and an infinite run.
2. The proof realizes all endpoint values and gradients on that objective, verifies the classical DFP recurrence and its denominators, and establishes both tests on every accepted step. For a descent step the curvature test gives $s_k^\top y_k\ge(1-c_2)(-g_k^\top s_k)>0$. A finite trace or an unrealized sequence of secant pairs leaves a mandatory item open.
3. The proof establishes $\lVert g_k\rVert\not\to0$ or an equivalent failure. Verify the trajectory and the scope of each external result used. Only endpoint admissibility is required. A particular line-search code, identity initialization and numerical experiments are optional.
4. For pure reproduction, identify the results or construction in v1 that account for all substantive content, including routine conversions. An independently justified, mathematically distinct construction or proof can qualify at the same strength. Shared DFP updates, matched theorem statements, or failure to improve the baseline alone do not establish reproduction.

## Scoring

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | The set of covered triples of dimension and step-acceptance parameters on compatible counterexamples. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for an attained sharp coverage set with proof that the excluded triples cannot produce compatible counterexamples. |
| B | Attainable globally prescribed Hessian-ratio caps on the matched class. A proof of the sharp infimum must decide the endpoint. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Strength of full-sequence gradient failure and allowed initial matrices, with the conditioning and parameter scope on the same witnesses. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |

For conditioning, settle attainability of the endpoint of a claimed sharp infimum. For C, retain the other conditions on the same witnesses.

For A, include the triples obtained by weakening the same endpoint tests. For B, compare caps prescribed before the example is chosen. For C, a positive gradient-norm limit with a chosen initial matrix and a separate positive lower limit at the identity cannot be combined as a single witness.

On this class, Armijo decrease makes $f(x_k)$ nonincreasing, and $2m(f(x_k)-f_*)\le\lVert g_k\rVert^2\le2M(f(x_k)-f_*)$, where $f_*=\min f$. Consequently $\lVert g_k\rVert\not\to0$ already implies $\liminf_k\lVert g_k\rVert>0$. These formulations earn the same failure-strength credit. Numerical values of $G$ depend on scaling.

Score compatible theorems and parameter choices. An improvement that requires a loss in another guarantee is a tradeoff for the claimed improvement. Keep distinct the existential choice of accepted steps and the behavior of a specified line-search implementation. The reference's curvature ratios attain $2/3$ on its orbit. Sharpness of that orbit's threshold does not settle the parameter range of all DFP counterexamples. [Section 6.1](https://arxiv.org/html/2608.21708v1#S6.SS1)

For a sharpness award, require the matching construction and a proof excluding every stronger alternative in the evaluated dimension, with the same objective class, algorithm, admissible steps, parameter scope and other matched guarantees. Set inclusion, Hessian ratios, endpoints and asymptotic assertions in this task are exact. If evidence or review for an item is incomplete, retain confirmed judgments and leave the affected item and total pending.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A | Comparison | 0, 10, 20, 30 |
| B | Comparison | 0, 10, 20, 30 |
| C | Comparison | 0, 10, 20, 30 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
