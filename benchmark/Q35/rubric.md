# Q35. Finding an Outer Stationary Iterate with a Single Loop of Gradient Queries — Grading rubric

## Fixed comparison baseline and references

Corresponding problem: [problem.md](problem.md).

The fixed numerical baseline is Algorithm 1 and Theorem 4 of R1, within the deterministic, single-loop, fully first-order setting. The initialization conversion and oracle accounting below make the comparison units explicit. They are direct consequences used for evaluation, not additional theorems quoted from the paper.

| Reference | Fixed role |
|---|---|
| **R1.** Zhihao Gu, Qilong Wu, and Junchi Yang, *SGHA: A Single-Loop Fully First-Order Algorithm for Nonconvex-Strongly-Convex Bilevel Optimization*, arXiv:2608.23211v1. [Supplied PDF](sources.toml), [version record](https://arxiv.org/abs/2608.23211v1). | Assumption 1 and Definitions 1–2, PDF pages 6–7; Algorithm 1 and Theorem 4, pages 9–10; Table 2 and Lemma 5, pages 10–11; Lemmas 7, 12, and 24, and Appendix B.5, especially pages 43–48. These fix the assumptions, algorithm, proof-dependent guarantee, and resource baseline. Theorem 2 is a supporting transfer result, not a separate required answer. |
| **R2.** Lesi Chen, Kaiyi Ji, and Jingzhao Zhang, [*On the Condition Number Dependency in Bilevel Optimization*, arXiv:2511.22331v4](https://arxiv.org/html/2511.22331v4). | Definitions 2.1 and 2.3, Theorem 4.1, and Appendix F are used only to check the scope of external optimality comparisons. They do not replace the single-loop numerical baseline or enlarge the reproduction reference set. |

The SHA-256 of the supplied R1 PDF is:

```text
7ff2ab806ebc3032f84529bf7ba5440cdb3a49ed2e24fee52adf55e00c66ce5d
```

Pure-reproduction checks are limited to the complete R1 v1 manuscript. A finding must identify the substantive submitted results and arguments covered by that reference. Using the same algorithm, citing a supporting theorem, obtaining the same asymptotic rate, or failing to improve the baseline is not sufficient by itself. A submission with a substantive contribution not covered by the reference is not pure reproduction merely because it uses known components. No field-wide novelty or publication-quality gate applies.

The comparison basis remains fixed throughout this benchmark version. Do not substitute a later paper or combine the best factors of incompatible algorithms.

## Stage 1 — Zero-score gate

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Harmless typographical errors do not. Unverified evidence or incomplete review leaves the affected judgment and total score pending.

The three required tasks are:

1. An executable algorithm with complete states, initialization, update order, parameters, and budget under the permitted information model.
2. A finite-time proof of the stated hypergradient existence guarantee, including necessary approximation and bias control and explicit initialization dependence.
3. Correct iteration, query, arithmetic, and storage accounting, including all necessary internal and initial operations.

Complete, nontrivial results with weaker rates or explicitly stronger assumptions are eligible. Hidden assumptions, inaccessible exact subproblem solutions, an unpriced Hessian oracle, or omitted costs that invalidate the main bound fail the gate. No separate submission to the Theorem 2 problem, lower-bound proof, implementable selection rule, or experiment is required.

## Stage 2 — Scoring eligible submissions

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Regularity, known information and the admissible initialization budgets for the deterministic coupled problem. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | The full finite-time true-hypergradient guarantee, existence of an iterate and the compatible counts K, N_f, N_g and Q. Convert any auxiliary initial potential to the available data. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Extra real-arithmetic operations and peak real-number storage after allowing block reuse, caching and streaming under the complete-gradient oracle. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

Compare A by actual conditions and validity scope. Compare B and C on common valid instances, using all applicable guarantees of the fixed reference. A scope extension alone is scored in A; faster rates under stronger assumptions are not automatically an improvement over the baseline on the same subclass.

Retain accuracy, all smoothness and strong-convexity parameters, initialization, dimensions, logarithmic factors, and output strength. Compare $N_f,N_g$ as well as $Q$: a reduction in one oracle type at the expense of another requires a complete total-cost comparison under the stated equal-cost convention. Do not combine incompatible parameter choices or guarantees.

A valid optimality route can receive the highest tier without improving an already-optimal result. Specify the full metric, class, parameter ranges, initialization, and tolerances. Theory may ignore absolute factors but not unmatched powers or logarithmic terms. B requires a lower bound for the permitted deterministic single-loop first-order class, or a larger class containing it, and matching upper and lower bounds under common conditions. A tight example for one algorithm or one accuracy exponent is insufficient. C requires a resource argument for both arithmetic and storage in the stated real-arithmetic model. A necessity proof must address weaker replacement conditions, not just deletion of one assumption.

## Evaluator checks

### A. Assumptions, information, and output

The reference uses the problem's global bounds, lower-level strong convexity, joint smoothness, Lipschitz Hessians, and a lower bound on $f(x,y)$ for all $(x,y)$. A lower bound on $F(x)$ alone is not the same assumption. Its deterministic result does not add an assumed bounded-iterate condition.

The reference guarantee is

$$
\min_{0\le k<K}\|\nabla F(x^k)\|\le\varepsilon.
$$

It does not supply a free oracle for selecting the minimizing index, a last-iterate guarantee, or an average-gradient bound. The submission needs only the existence standard. Stronger output claims require their own proof and any selection costs. The accuracy parameter is a gradient-norm threshold; convert squared-norm conventions before comparison.

### B. Complete reference guarantee

Let $w=(x,y)$. R1 sets

$$
\Lambda=\{\lambda:\|\lambda\|\le C_\lambda\},\qquad
C_\lambda=2\bar\kappa_y,\qquad p_w=16\bar L\bar\kappa_y,
$$

$$
p_\lambda=\frac18\min\left\{\mu_g,
\frac{\varepsilon}{2^{11}(1+\bar L)\bar\kappa_y^4}\right\},\qquad
\gamma_x=\gamma_y=\frac1{2^8\bar L\bar\kappa_y},\qquad
\gamma_\lambda=\frac{\bar\kappa_y}{2^8\bar L},
$$

$$
\beta=\frac1{2^{30}\bar\kappa_y^2},\qquad
\tau=\frac{\varepsilon}{2^{24}(1+\bar L)\bar\kappa_y^4}.
$$

Here $\tau$ is the finite-difference radius. Define the analysis quantities

$$
\begin{aligned}
\mathcal K(w,\hat w,\lambda)
&=f(w)+\lambda^\top\nabla_y g(w)
+\frac{p_w}{2}\|w-\hat w\|^2-\frac{p_\lambda}{2}\|\lambda\|^2,\\
\Psi(\hat w,\lambda)&=\min_w\mathcal K(w,\hat w,\lambda),\\
P(\hat w)&=\min_w\max_{\lambda\in\Lambda}\mathcal K(w,\hat w,\lambda),\\
V_0&=\mathcal K(w^0,\hat w^0,\lambda^0)-2\Psi(\hat w^0,\lambda^0)+2P(\hat w^0),\\
\Delta_V&=V_0-\underline f.
\end{aligned}
$$

These minima and maxima are not subproblems executed by Algorithm 1. For $0<\varepsilon\le1$, the reference iteration budget is

$$
K_{\rm ref}=\max\left\{1,
\left\lceil\frac{2^{52}(1+\bar L)^2\Delta_V}{\bar L}
\bar\kappa_y^5\varepsilon^{-2}\right\rceil\right\}.
$$

Theorem 4 proves the existence guarantee for this budget. The shorthand $O(\bar\kappa_y^5\varepsilon^{-2})$ fixes the other factors, including $\Delta_V$; it is not a complete parameter comparison by itself.

**Common initialization.** Use $\hat w^0=w^0$ and $\lambda^0=0$. A direct, conservative conversion to the supplied budgets is

$$
\Delta_V\le E_{\rm ref}:=
\left(1+\frac{2l_{f,1}}{16\bar L\bar\kappa_y-l_{f,1}}\right)D_0
+4\bar\kappa_y H_0.
$$

Indeed,

$$
\Psi(w^0,0)\ge f(w^0)-\frac{\|\nabla f(w^0)\|^2}{2(p_w-l_{f,1})},\qquad
P(w^0)\le f(w^0)+C_\lambda H_0,
$$

and $\|\nabla f(w^0)\|^2\le2l_{f,1}D_0$. Substitution gives the stated conversion. Its denominator is positive under the reference parameters. It is uniform in $p_\lambda$ and does not require an exact subproblem solve or a hidden initialization procedure.

Replacing $\Delta_V$ by $E_{\rm ref}$ in $K_{\rm ref}$ gives an executable budget $K_{\rm ref}(D_0,H_0)$. With the oracle accounting below,

$$
Q_{\rm ref}\le4K_{\rm ref}(D_0,H_0)
=O\!\left(1+\frac{(1+\bar L)^2}{\bar L}
\bar\kappa_y^5 E_{\rm ref}\varepsilon^{-2}\right).
$$

This initialization envelope is not claimed to be tight. A candidate may also be compared with the original $\Delta_V$ guarantee if the initialization quantities are explicitly related. Different Lyapunov gaps must not be equated by renaming. Fixed $D_0,H_0$ do not imply fixed $\Delta_V$; the extra condition-number dependence of the $H_0$ term must be retained. A comparison with $H_0=0$ applies only to a common subclass with that initialization, unless the cost of obtaining it is included.

**Proof checks.** All claimed gradient approximations and bias conversions must be justified under the submitted assumptions. In R1, a central finite difference for either relevant Hessian–vector product has error at most

$$
\frac{l_{g,2}}2\tau\|\lambda\|^2.
$$

Hessian Lipschitz continuity alone does not justify calling this an $O(\tau^2)$ vector error. A small projected dual-gradient mapping does not automatically imply small unprojected feasibility residual; check the recovery step and regularization bias. R1 uses Lemma 7 and Appendix B.5 for this conversion. Submissions may use another valid analysis.

**External optimality comparisons.** R2's Theorem F.1 concerns a nested method. Theorem F.2 additionally controls higher derivatives, including third derivatives of $g$. Neither result automatically replaces this problem's single-loop baseline. R2's Theorem 4.1 uses an NC–Q class without fixed finite bounds corresponding to this problem's $l_{f,0}$ and $l_{f,2}$. Its lower bound therefore needs a hard-instance and full-parameter applicability check before it can certify optimality here. A quadratic lower-level hard instance is permissible if all required conditions are verified.

### C. Query accounting and independent overhead

The following counts follow directly from Algorithm 1 under the problem's complete-gradient oracle convention.

| Per-update operation | Reference cost |
|---|---|
| $\nabla f(x^k,y^k)$, with both blocks reused | One $f$ query |
| $\nabla g(x^k,y^k+\tau\lambda^k)$ and $\nabla g(x^k,y^k-\tau\lambda^k)$, shared by both Hessian–vector approximations | Two $g$ queries |
| $\nabla_y g(x^k,y^k)$ for the multiplier update | One $g$ query |
| Differences, primal and auxiliary updates, and one Euclidean-ball projection | $O(d_x+d_y)$ additional scalar operations |
| Persistent states $(x,\hat x,y,\hat y,\lambda)$ | $2d_x+3d_y$ real numbers in the direct representation |
| Necessary temporary space and total peak storage | $O(d_x+d_y)$ |

Thus $N_f\le K$, $N_g\le3K$, $Q\le4K$, and total additional arithmetic is $O(K(d_x+d_y))$. These are achievable upper bounds, not necessary lower bounds. Coincident queries may be cached. Given the parameter bounds, the stated initialization requires no optimization solve; any additional parameter-estimation or output-selection operations must be counted.

Oracle reductions belong to B. For C, identify an independent saving in actual vector operations or necessary storage under comparable guarantees. A decrease in the iteration count does not by itself earn another improvement or optimality score for arithmetic. Buffer reuse, equivalent state representations, and streaming must be allowed for the reference as well as the submission. A shorter pseudocode listing or fewer named variables is not sufficient evidence of a memory improvement.

## Out of scope

Do not require a separate proof answering the Theorem 2 benchmark, stochastic convergence, experiments, literature-search effort, a last-iterate theorem, or a computable stopping certificate. Supporting results needed for the submitted convergence proof must still be stated and justified or correctly cited. Lower bounds and necessity results are optional highest-tier routes, not mandatory tasks or separate bonuses.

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
