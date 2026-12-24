# Q50. Deterministic Bilinear Factor Optimization — Grading rubric

## Frozen reference baseline

**Designated baseline:** Ru Wang, Chengchang Liu, and John C. S. Lui, *On the Convergence of Stochastic Low-Rank Adaptation*, arXiv:2607.21975v2 (26 September 2026), Theorem 3.1 and Algorithm 1:
https://arxiv.org/abs/2607.21975v2

The prescribed simultaneous-gradient update is also treated in Mu and Klabjan, *On the Convergence Rate of LoRA Gradient Descent* (arXiv:2512.18248v3, including Theorem 3.5 and its proof). Use this earlier work for the history of the update and the designated pure-reproduction comparison, **not** as the SOTA rate baseline.

Write
\[
V_0=[B_0;A_0^\top],\qquad
R_0=\|V_0\|_F,\qquad
\Delta=J(B_0,A_0)-F_\star.
\]
The comparison theorem permits
\[
\eta_t=\min\!\left\{1,\;
\frac{1}{4\sqrt{2}\rho\bigl(\|B_t\|_F^2+
                                  \|A_t\|_F^2+
                                  \|\nabla F(B_tA_t)\|_F\bigr)}
\right\},
\]
with the harmless convention \(\eta_t=1\) if the displayed denominator vanishes. It guarantees
\[
T=O\!\left(
  \left\{1+\Delta^2
   [\,1+\rho R_0^2+\rho\Delta+\rho^{3/2}\sqrt{\Delta}\,]^2\right\}
  \epsilon^{-4}
\right),
\quad
\|\nabla J(B_{\widehat t},A_{\widehat t})\|_F\leq\epsilon.
\]
The baseline counts **\(T\) full-gradient oracle evaluations**. Each evaluation supplies \(H_t\), from which both factor gradients are formed without another full-gradient query. Count any additional gradient queries required by a submitted stepsize or implementation.

The baseline assumptions are differentiability, globally Lipschitz \(\nabla F\) (some finite \(\rho\geq1\)), and finite lower boundedness of \(F\), with arbitrary factor initialization. These are the frozen comparison data; the question sheet must not disclose the reference theorem's rate or tuning.

## Dimension-specific scoring

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions | 0 A correct theorem only on a properly narrower loss/initialization class | 10 A theorem on the complete baseline class, with no additional substantive condition | 20 Enlarge the class of admissible losses or starting factors at the same guarantee without stronger oracle information. | 30 Prove that every comparable further relaxation, including a weaker replacement, admits an instance on which the same factor-space guarantee cannot be maintained under the registered model and budget. |
| B | Convergence bound | 0 No valid result after eligibility, or an uncompensated loss: Valid but asymptotically worse rate or materially worse parameter dependence | 10 Same \(O(\epsilon^{-4})\) guarantee with equivalent material parameter dependence and same stationarity/output criterion | 20 Strictly sharpen the horizon/rate for the actual best evaluated factor-gradient iterate with full initialization and accuracy dependence. If the only gain over the fixed baseline is logarithmic and optimality has not been proved, award 10 in B. | 30 Match a worst-case limit for the prescribed simultaneous recursion across the admissible history-measurable scalar stepsize family. |
| C | Resource cost | 0 No valid result after eligibility, or an uncompensated loss: More full-gradient queries or demonstrably greater material internal cost for a comparable guarantee | 10 \(T\) full-gradient queries with comparable computation and storage, fully accounting for the returned iterate | 20 Strictly save total full-gradient calls, arithmetic or state for the returned best evaluated point without increasing another scored cost. | 30 At the same factor-stationarity accuracy, attain the lowest full resource vector or prove that reducing one component forces an increase in another over all implementations in the registered scope. Include initialization, parameter selection, output and internal work. |

**Assumptions:** A loss-specific or initialization-specific result does not establish a uniform weakening. The restriction \(\rho\geq1\) is a normalization of a smoothness constant, not a substantive barrier. A counterexample showing that one condition cannot simply be deleted does not prove its minimality among alternative regularity assumptions.

**Bound:** Q57 is a prescribed simultaneous factor-GD scheme with an admissible history-measurable scalar stepsize and minimum-gradient iterate selection. Optimality limited to one fixed stepsize formula does not establish a lower bound for the complete permitted adaptive-stepsize family. A lower bound for this family also cannot be described as a lower bound for all first-order optimization algorithms.

**Cost:** Compare the total cost to reach the **same** \(\epsilon\) guarantee. Count any gradients queried for adaptive step selection, initialization, and final-iterate identification, plus factor products and other explicit operations. The one-evaluation-per-iteration identity alone does not prove optimal total \(\epsilon\)-complexity; a full-cost optimality claim must include the required iteration count for its stated comparison class.

## Pure-reproduction check

The designated check set is (i) Wang–Liu–Lui arXiv:2607.21975v2, Theorem 3.1/Algorithm 1 and supporting arguments, and (ii) Mu–Klabjan, arXiv:2512.18248v3 for the earlier deterministic update and its analysis. Check **substantive mathematical results and reasoning**, not superficial similarity. Repeating the same update or obtaining the same \(\epsilon^{-4}\) exponent is not sufficient to establish pure reproduction. A genuinely independent, non-equivalent mathematical analysis with baseline-level results may receive 40 points; restating a designated proof or theorem without an independent substantive contribution receives overall 0.

## General grading rules

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0.
- **Completeness (10 points):** Award 10 only for a correct, independently substantiated, non-vacuous finite-time stationarity result, an admissible parameter rule for the prescribed algorithm, a correct treatment of zero-direction/degenerate cases where relevant, and basic end-to-end resource accounting. A uniform theorem on an explicitly declared nontrivial proper subclass meets this gate when all mandatory components are complete. In that case award 0 for assumptions and evaluate the convergence and resource dimensions independently on the common domain.
For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100. An uncompensated loss or lack of a valid item result after eligibility earns 0.
For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.
- **Independent improvements:** A 0 in one individual dimension does not itself erase the other dimension scores after the mandatory-content gate is met. A 30 in one dimension does not confer a 100 overall.
- **Comparability:** Compare the same factor-space stationarity guarantee and success criterion, uniformly across the stated admissible class. Preserve all nonconstant parameter dependence, parameter ranges, initialization effects, and oracle access restrictions. A bound under strictly stronger assumptions is not automatically a like-for-like rate or cost improvement. Compatible algorithm and tuning choices must be used when comparing convergence and cost. A faster convergence rate alone does not automatically raise the resource score: the full end-to-end cost must be calculated and actually improve.
- **Improvement threshold:** A strictly better accuracy exponent or a uniform, nontrivial asymptotic improvement in another material parameter/resource dependence can qualify. Constant-factor differences or merely rewriting \(\mathcal O(\cdot)\) expressions do not; logarithmic changes alone are not counted as a full-tier improvement. The claimed improvement must not hide a compensating deterioration of the same metric elsewhere in the stated comparison regime.
- **Optimality burden:** Specify the performance metric, worst-case input class, admissible algorithm/tuning or oracle protocol, parameter regime, and the treatment of constants and polylogarithmic factors. Show a matching lower bound or impossibility theorem over that entire claimed scope. A hard instance can lie in a legal subclass, but a bound for one chosen instance or one fixed hyperparameter setting alone is not sufficient. Tightness for a fixed algorithm does not imply optimality over all algorithms. Failure from merely deleting one assumption does not preclude a weaker replacement.
- **Alternative constructions:** Any cheaper/different algorithm is an optional supplement. It cannot substitute for the mandatory analysis of the specified update. For a resource or lower-bound claim about a broader algorithm class, the theorem must actually cover that broader class.
- **Evidence handling:** Freeze the designated baseline and pure-reproduction set for this benchmark version. If only a particular comparison item is not yet verified, leave that item and the total pending while retaining all independently confirmed scores; do not assign a spurious 0 or baseline equivalence.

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
