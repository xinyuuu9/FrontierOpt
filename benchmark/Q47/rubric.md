# Q47. Normalized Stochastic Bilinear Factor Optimization with Momentum — Grading rubric

## Frozen reference baseline

**Designated baseline and pure-reproduction set:** Ru Wang, Chengchang Liu, and John C. S. Lui, *On the Convergence of Stochastic Low-Rank Adaptation*, arXiv:2607.21975v2 (26 September 2026), Algorithm 2 and Theorem 4.5:
https://arxiv.org/abs/2607.21975v2

Let
\[
V_0=[B_0;A_0^\top],\quad R_0=\|V_0\|_F,\quad
\Delta=J(B_0,A_0)-F_\star,\quad h_0=\|\nabla F(0)\|_F.
\]
An admissible baseline calibration is
\[
\alpha=T^{-1/2},\qquad \gamma=T^{-7/8}.
\]
Under differentiability, a globally Lipschitz matrix gradient, finite lower bound, unbiased fresh stochastic oracle and uniformly bounded variance, the theorem gives
\[
T=O\!\left(
 \left[
  1+\Delta+(1+R_0)(h_0+\sigma)
  +\rho\bigl(R_0^3+(1+R_0)^2\bigr)
 \right]^8\epsilon^{-8}
\right),
\quad
\mathbb E\|\nabla J(B_I,A_I)\|_F\leq\epsilon.
\]

The reference requires **one stochastic matrix-gradient oracle evaluation per iteration**, hence **\(T\) calls in total**, plus two factor-gradient products, joint normalization, updates, and storage of both momentum blocks. The two factor blocks use **one shared** matrix-gradient sample, not two oracle queries. The uniform output index \(I\) is independent of the oracle samples.

## Dimension-specific scoring

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions | 0 A valid theorem requiring stronger assumptions (for example, additional oracle regularity) or restricting the baseline class | 10 The complete unbiased, finite-variance, smooth, lower-bounded setting with arbitrary initial factors | 20 Genuinely enlarge the smooth loss or unbiased finite-variance oracle class while retaining the guarantee and initialization range. | 30 Prove that every comparable further relaxation, including a weaker replacement, admits an instance on which the same factor-space guarantee cannot be maintained under the registered model and budget. |
| B | Convergence bound | 0 No valid result after eligibility, or an uncompensated loss: Valid but slower guarantee than the reference or materially worse parameter dependence | 10 Same expected factor-gradient criterion with \(O(\epsilon^{-8})\) and equivalent material parameter dependence | 20 Uniformly improve the bound for the expected joint factor-gradient norm with no regression in initialization, noise or another material parameter. If the only gain over the fixed baseline is logarithmic and optimality has not been proved, award 10 in B. | 30 Attain and match the worst-case rate over all permitted horizon-dependent momentum and stepsize choices for the prescribed update. |
| C | Resource cost | 0 No valid result after eligibility, or an uncompensated loss: Greater total stochastic oracle or internal cost at matched accuracy and guarantee | 10 One matrix-gradient query per iteration, \(T\) calls, and comparable momentum/computation/storage accounting | 20 Reduce total queries, factor/momentum work or peak storage at matched accuracy without worsening another scored resource. | 30 At the same factor-stationarity accuracy, attain the lowest full resource vector or prove that reducing one component forces an increase in another over all implementations in the registered scope. Include initialization, parameter selection, output and internal work. |

**Assumptions:** Unbiasedness and uniform variance are properties of the matrix oracle, not merely of a factor-gradient estimator after multiplication by \(A,B\). Restricting the noise tails, adding bounded-factor assumptions, or imposing MSS is a stronger requirement unless logically implied by the original assumptions. Showing that plain, unnormalized LoRA-SGD can fail does **not** prove that normalization or the baseline assumptions are information-theoretically necessary.

**Bound:** Compare \(\mathbb E\|\nabla J(B_I,A_I)\|_F\), **not** squared expected gradient, matrix-space \(\|\nabla F(BA)\|\), or a last-iterate guarantee substituted without justification. The baseline is the class of prescribed momentum recursions with tunable, horizon-dependent admissible \(\alpha,\gamma\). Tightness at \(\alpha=T^{-1/2}\), \(\gamma=T^{-7/8}\) alone does not imply tightness over all admissible tunings. A rate improvement obtained only by adding MSS is not automatically comparable to the baseline finite-variance class.

**Cost:** Count queries needed to choose parameters if any, all internal matrix products and block momentum operations, initialization and the returned iterate. An exact one-query-per-iteration identity for the prescribed update alone is not a proof of worst-case optimal end-to-end sample complexity over a broader class of stochastic algorithms. Strict cost improvements must retain a compatible stationarity guarantee and assumption class.

## Pure-reproduction check

Check only the designated Wang–Liu–Lui arXiv:2607.21975v2 method and its relevant analysis. A standard momentum or normalization operation is not, by itself, proof of reproduction. Confirm whether the submission adds genuinely independent technical analysis or results; identical steps/proofs under different notation are pure reproduction and yield overall 0. A valid independent baseline-equivalent analysis can score 40 points.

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
