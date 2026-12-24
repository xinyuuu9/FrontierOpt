# Q02. Open-ended Algorithm Design Benchmark for Decentralized Convex Composite Optimization — Grading rubric

**Self-contained submission requirement.** Any external theorem, lemma, algorithm, bound, or lower-bound result used in `submission.tex` must be stated with its assumptions, conclusion, and applicability to this task; a citation alone is insufficient. An incorrect or unsupported statement in this part is treated as a mathematical error in the submission.

Corresponding [problem statement](problem.md).

## 1. Scoring Rules

The maximum score is **100 points**.

### 1.1 Scoring eligibility

A confirmed substantive mathematical error, essential proof gap, missing mandatory content, or failure to satisfy the mandatory task scope results in a total score of **0**, with no base, strength, or bonus points. Harmless typographical or notation errors with a unique correction that does not change the mathematical claim or argument are excluded. Eligibility requires the complete algorithm, valid upper bound, and resource accounting required by Section 3 of the problem statement. The matching lower bound is optional; its absence is not missing mandatory content.

**Errors in comparisons.** Check the statement about the other method with the variants, conditions and cost units actually claimed. A confirmed substantive error in any comparison gives a total of 0. On the route that uses a cited upper bound as its only upper-bound result, check its applicability and the promised new lower bound.

**Designated-reference reproduction.** Check pure reproduction only against the fixed reference set in Section 2. A confirmed pure reproduction receives a total score of **0**; the decision must identify the designated reference conclusions covering the submission's substantive claims and the supporting evidence. The same algorithm, the same order of bound, or failure to exceed SOTA is not by itself sufficient. Substantive results not covered by that set are scored normally; neither field-wide novelty nor publication quality is an additional gate. References to a “new” matching lower bound below use this same designated set, not a search of the entire literature.

Award **10 base points** only after correctness, completeness, task scope, and the reproduction check have all passed. Stronger admissible assumptions do not automatically fail eligibility; replacing the task with a nonconvex, strongly convex, PL, or centralized problem remains outside its scope.

### 1.2 Result strength

Score the three dimensions separately against the fixed baseline in Section 2:

| Dimension | Strict improvement (17.5) | Proved necessity or optimality (25) |
| --- | --- | --- |
| A. Assumptions and prior information | Strictly enlarge the admissible class or remove required inputs while retaining the guarantee. Quantities used only in the analysis are free of input requirements. | Prove the attained condition or information boundary at the same target and budgets, including weaker replacements. |
| B. Unified iteration complexity | Strictly tighten the unified iteration upper bound at the same average-output objective error and comparable resources. Expand growing inner loops and charge initialization. | Attain and match the class-wide unit-iteration limit from Sections 2–3, including every parameter and logarithm, for all legal deterministic and randomized methods. |
| C. Additional overhead | Reduce an actual cost without offset at the same guarantee and compatible tuning. Count peak words, per-operation payload, auxiliary arithmetic, coordination and preprocessing. | Certify the achievable frontier in those same actual cost units over all admissible implementations at the prescribed guarantee and budgets. |

For a completed comparison, equivalence, a proved tradeoff without dominance or an undetermined ordering earns 10 points. A strictly weaker result without compensation earns 0. An unfinished review leaves the affected item and total pending. Check full-item optimality first, including an attained limit that ties the fixed baseline. An existing theorem may supply necessity if its hypotheses, model, output, resource budgets and parameter range apply to the submitted result. Retain every parameter-dependent logarithm unless this item expressly allows a gap. For jointly scored costs, full credit requires one attainable cost vector and proof that every admissible method lowering a scored cost must increase at least one other component at the same guarantee and budgets. A tradeoff shown only against the baseline earns the neutral score.

For the ordinary optimality tier, consider all decentralized methods permitted by Sections 2–3, including randomized methods and methods introducing previously inactive coordinates. With a fixed horizon $T$ obeyed on every run, require expected objective error at the average local output at most $\varepsilon$ on each admissible instance. For each algorithm the hard instance is fixed before its random draws. A unit iteration allows at most one exact local gradient, one exact proximal query and one communication round per node. Include initialization and growing inner loops. Keep all parameter and logarithmic dependencies. Gradient, proximal and communication counts determine the unified bound.

Claims of improvement must be justified mathematically. Changing notation, hiding parameters in constants, or comparing unspecified big-$\mathcal O$ constants does not establish a strict improvement. Compare compatible algorithm and parameter choices at the same target accuracy, counting initialization and inner operations; do not combine incompatible guarantees or cost claims into a fictitious joint result. Admissible hard-instance subfamilies may support lower bounds, but a tight example for one fixed algorithm does not establish optimality over the required algorithm class.

### 1.3 Bonus and total score

Award **15 additional points** for a new matching-lower-bound result satisfying [Section 4 of the problem statement](problem.md#4-optional-matching-lower-bound). The bonus is awarded once. Reproducing a matching result already covered by the designated reference set does not earn this bonus. The same algorithm can receive the bonus and normal strength scoring.

Section 4 separately evaluates a new matching result on its deterministic zero-respecting class, with the stated polylogarithmic tolerance, membership of the submitted method and a uniform upper bound over the Section 2 instance classes. The same proof may earn both awards if it independently meets both standards.

For an eligible, mathematically correct and complete submission with all scoring decisions resolved,

$$
S=10+s_{\mathrm{assumptions}}+s_{\mathrm{bounds}}+s_{\mathrm{overhead}}+b_{\mathrm{lower}}.
$$

Each comparison item accepts **0, 10, 17.5 or 25**. The independent bonus accepts **0 or 15**.

### 1.4 Unresolved evidence and review records

Unfinished review of a submission, unverified evidence supporting its claims or comparison conversions, or infrastructure failure remains pending, not automatically zero, equivalent, or incomparable. If no eligibility failure has been confirmed but unresolved matters affect eligibility or the total, do not issue a final numerical score.

Record each eligibility decision, dimension score, and bonus decision with its proof or cost evidence, frozen comparison result, and applicable scope. Record any pending issue and the evidence needed to resolve it.

## 2. Fixed Baseline and Reference Set

The designated reproduction set consists solely of ODAPG in Haishan Ye and Xiangyu Chang, *Optimal Decentralized Composite Optimization for Convex Functions*, arXiv:2312.15845v3 (2024), Algorithm 1, Theorem 3 and Corollary 4. [Paper](https://arxiv.org/abs/2312.15845v3). This reference set and version do not change within a benchmark version.

The scoring baseline uses ODAPG under the assumptions, output convention and unit-iteration convention of the problem statement. Its sole unified iteration-complexity baseline is

$$
\mathcal O\!\left(\sqrt{\frac{\Delta+LR^2+G/(nL)}{(1-\rho)\varepsilon}}\right).
$$

Here $G$ has the definition in Section 2 of the problem statement: an upper bound on the sum of the squared initial local-gradient disagreements. Initialization and preprocessing costs are included.

For the unified bound use the initialization and time conversion below. This benchmark calculation differs from the printed coefficient of Theorem 3 and is excluded from pure-reproduction checks. A submission must justify any disputed step that it uses.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| STR_ASSUMPTIONS | Comparison | 0, 10, 17.5, 25 |
| STR_COMPLEXITY | Comparison | 0, 10, 17.5, 25 |
| STR_OVERHEAD | Comparison | 0, 10, 17.5, 25 |
| BONUS_LOWER | Independent award | 0, 15 |

For pure reproduction, check only the explicitly designated results from [sources](sources.toml) published before this version was frozen. Other baselines are for strength only.

## Fixed comparison details

For absolute accuracy $\varepsilon$ set $C_0=15\Delta+400LR^2+52G/(1701nL)$. The initial point is available at time zero if $\Delta\le\varepsilon$. This is a first-attainment statement and does not give the algorithm access to unknown instance data. Otherwise the certified output is the average of the $y_T$ states at $T=\max\{2,\lceil\sqrt{C_0/\varepsilon}\rceil-3\}$. In the task's units the cost is at most $1+(T-1)(2+3K)$. For $0<\rho<1$, choose $K=\lceil\operatorname{arccosh}(8)/\operatorname{arccosh}(1/\rho)\rceil$. The Chebyshev filter $T_K(W/\rho)/T_K(1/\rho)$ costs $K$ mixings and contracts disagreement by at least a factor eight. For $\rho=0$ take one mixing by $W$. Compare on the same exposed output and count the initial query once.
