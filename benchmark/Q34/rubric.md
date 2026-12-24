# Q34. Certifying the Outer Gradient from Primal and Dual Residuals — Grading rubric

## Fixed comparison baseline and references

Corresponding problem: [problem.md](problem.md).

The fixed comparison baseline is Theorem 2 and its proof in Appendix A.2 of the following manuscript. It is used for the assumptions, global validity range, and quantitative stationarity-transfer coefficients. It is not an algorithmic complexity baseline.

| Reference | Fixed role |
|---|---|
| Zhihao Gu, Qilong Wu, and Junchi Yang, *SGHA: A Single-Loop Fully First-Order Algorithm for Nonconvex-Strongly-Convex Bilevel Optimization*, arXiv:2608.23211v1. [Supplied PDF](sources.toml), [version record](https://arxiv.org/abs/2608.23211v1). | Theorem 2, PDF page 8, and Appendix A.2, pages 24–25, establish the quantitative transfer. Assumption 1, Definition 1, and Section 3.2, pages 6–7, give the original setting and equality-constrained formulation. |

The SHA-256 of the supplied PDF is:

```text
7ff2ab806ebc3032f84529bf7ba5440cdb3a49ed2e24fee52adf55e00c66ce5d
```

The problem uses the assumptions actually needed by Appendix A.2: continuously differentiable $f$ with Lipschitz gradient and bounded $\nabla_y f$, and twice continuously differentiable $g$ with lower-level strong convexity, Lipschitz gradient, and Lipschitz Hessian. The source's additional lower bound on $f$ and Lipschitz Hessian assumption on $f$ are not used in this static argument. Their omission is already incorporated into the comparison baseline and is not an additional improvement.

Pure-reproduction checks are limited to this exact manuscript version. Identify the submitted substantive results and arguments and their relation to the reference. Identical coefficients, an equivalent final theorem, or the use of standard differentiation results do not by themselves establish reproduction. A pure-reproduction finding requires evidence that all substantive mathematical content merely reproduces the designated reference. No field-wide novelty or publication-quality gate applies. Later versions and publications do not change the comparison basis.

## Stage 1 — Zero-score gate

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Harmless typographical errors do not. Incomplete review or unavailable evidence leaves the affected judgment and final score pending.

The three required tasks are:

1. Justify the lower-level solution map, differentiate the hyperobjective, and relate the bilevel feasible graph to the equality constraint.
2. Prove a finite quantitative transfer bound for the unscaled residuals, including nonzero lower-level infeasibility, with its complete parameter dependence and stated scope.
3. Give sufficient residual tolerances for a specified hypergradient accuracy and state the exact and approximate implications with correct quantifiers.

Correct, nontrivial results under explicitly stronger conditions remain eligible. Restricting the theorem to exact feasibility alone, proving only an exact KKT implication, or leaving a required proof unsupported does not complete the task. A scope restriction must be declared; it cannot appear only inside the proof.

## Stage 2 — Scoring eligible submissions

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | The effective conditions and evaluation-point and multiplier range of the differentiable solution-map and transfer guarantee. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | The full pair of primal residual coefficients at the same point and the same unscaled residuals. Check any effect on infeasibility amplification. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | The full amplification of lower-level infeasibility and its unequal residual-budget conversion. Check the other residual coefficients on the same domain. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |

For B and C, comparisons use a common valid problem class and identical raw residual budgets, retaining any dimension dependence. The baseline coefficients are dimension-free. A coefficient tradeoff is scored at the parity tier in the affected dimensions; do not combine incompatible inequalities to create a coefficient triple that has not been proved. A scope extension alone belongs to A. Numerical strength under the common scope belongs to B or C.

The highest-tier optimality route must specify the function class, fixed smoothness and strong-convexity budgets, dimensions, residual ranges, evaluation-point restrictions, and tolerance. Absolute factors may be ignored, but parameter powers and logarithmic factors may not. For B, evidence for only one of the two primal coefficients is insufficient. For C, a tight example for only one summand or a special parameter regime does not settle the full evaluated dependence. An admissible hard-instance subfamily can establish a lower bound. Proving that a particular proof technique is tight cannot establish optimality of all valid transfer inequalities.

For A, showing that one assumption cannot simply be deleted is not a proof that no weaker replacement exists. A necessity claim must state the family of alternative conditions it excludes. All required tasks remain mandatory on the optimality route.

## Evaluator checks

### A. Solution map and effective assumptions

Strong convexity implies a unique lower-level minimizer and an invertible lower-level Hessian. Verify the hypotheses of the implicit function theorem and the chain rule, rather than assuming differentiability of $y^*$ without justification. The constraint $\nabla_y g(x,y)=0$ identifies exactly $y=y^*(x)$.

With

$$
H(x,y):=\nabla^2_{yy}g(x,y),\qquad
J(x,y):=\nabla^2_{xy}g(x,y),
$$

the relevant formulas are

$$
\nabla F(x)=\nabla_x f(x,y^*)-J(x,y^*)H(x,y^*)^{-1}\nabla_y f(x,y^*),
$$

$$
\nabla_x\mathcal L=\nabla_x f+J\lambda,\qquad
\nabla_y\mathcal L=\nabla_y f+H\lambda,\qquad
\nabla_\lambda\mathcal L=\nabla_y g.
$$

The theorem does not require $f$ to be bounded below, $\nabla^2 f$ to be Lipschitz, a bounded multiplier, an iterative algorithm, or a compact feasible set. A result requiring any of these must account for that restriction in A unless it is redundant under the submission's other assumptions.

### B. Primal residual amplification

Define the off-solution hypergradient expression

$$
G(x,y):=\nabla_x f(x,y)-J(x,y)H(x,y)^{-1}\nabla_y f(x,y).
$$

The reference uses the identity

$$
G(x,y)=\nabla_x\mathcal L-J(x,y)H(x,y)^{-1}\nabla_y\mathcal L
$$

and the bound $\|JH^{-1}\|\le l_{g,1}/\mu_g$ to obtain the baseline primal coefficient pair

$$
(a_{\rm ref},b_{\rm ref})=(1,\kappa_y).
$$

This is uniform in $\lambda$; there is no multiplier-radius factor. Other proofs are allowed. Check signs, matrix dimensions, and whether a claimed improvement is only a change of norm, constraint scaling, or multiplier parameterization.

### C. Infeasibility amplification and accuracy conversion

The complete reference bound is

$$
\|\nabla F(x)\|\le r_x+\kappa_y r_y+c_{\rm ref}r_c,
$$

where

$$
\begin{aligned}
c_{\rm ref}
&=\frac{L_{\bar F,y}}{\mu_g},\\
L_{\bar F,y}
&=l_{f,1}(1+\kappa_y)
+l_{f,0}l_{g,2}\left(\frac1{\mu_g}+\frac{l_{g,1}}{\mu_g^2}\right).
\end{aligned}
$$

The comparison retains all three terms

$$
c_{\rm ref}
=\frac{l_{f,1}(1+\kappa_y)}{\mu_g}
+\frac{l_{f,0}l_{g,2}}{\mu_g^2}
+\frac{l_{f,0}l_{g,2}l_{g,1}}{\mu_g^3}.
$$

Check the inverse-Hessian variation and the factors $l_{f,0}$ and $l_{g,2}$. The reference proves that $G(x,\cdot)$ is $L_{\bar F,y}$-Lipschitz and uses

$$
\|y-y^*(x)\|\le\frac{r_c}{\mu_g},\qquad
G(x,y^*(x))=\nabla F(x).
$$

For residual budgets $(\delta_x,\delta_y,\delta_c)$, the reference sufficient region is

$$
\delta_x+\kappa_y\delta_y+c_{\rm ref}\delta_c\le\varepsilon.
$$

The submission may allocate the tolerances differently. It must not confuse a norm threshold with a squared-norm threshold or claim that each residual may independently consume the entire accuracy budget. A sufficient region is not automatically a necessary one. Deriving this region from an already-scored inequality does not earn an additional bonus.

## Out of scope

Do not require or score an optimization algorithm, convergence rate, query complexity, arithmetic or storage cost, experiments, or literature-search effort. A solution to the separate Theorem 4 problem is not required. Optimality and necessity proofs are optional and contribute only through the stated highest-tier criteria.

After confirmed eligibility, all regular items at parity give 40 overall without any independent award. Record equivalence, a proved tradeoff or an undetermined ordering after completed review separately. While verification is incomplete, retain the supported item decisions and leave the affected item and total pending.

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
