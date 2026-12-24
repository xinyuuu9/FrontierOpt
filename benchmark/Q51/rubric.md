# Q51. Recursive Stochastic Bilinear Factor Optimization under Mean-Square Smoothness — Grading rubric

## Frozen reference baseline

**Designated baseline and pure-reproduction set:** Ru Wang, Chengchang Liu, and John C. S. Lui, *On the Convergence of Stochastic Low-Rank Adaptation*, arXiv:2607.21975v2 (26 September 2026), Algorithm 3, Proposition 5.1, and Theorem 5.2:
https://arxiv.org/abs/2607.21975v2

Let
\[
V_0=[B_0;A_0^\top],\quad R_0=\|V_0\|_F,\quad
\Delta=J(B_0,A_0)-F_\star,\quad h_0=\|\nabla F(0)\|_F.
\]
The reference uses
\[
a=T^{-2/3},\qquad \eta=T^{-5/6},
\]
and shows that under differentiability and finite lower boundedness, unbiasedness, uniform variance \(\sigma^2\), and mean-square smoothness constant \(\ell\),
\[
T=O\!\left(
 \left[
 1+\Delta+(1+R_0)(h_0+\sigma)
 +\ell(1+R_0)^2
 \right]^6\epsilon^{-6}
\right),
\qquad
\mathbb E\|\nabla J(B_I,A_I)\|_F\leq\epsilon.
\]

**Oracle accounting:** one initial matrix-gradient query yields the \(t=0\) recursive direction and the first update. For each \(t\geq1\), the current and previous products are evaluated with the **same** fresh \(\xi_t\) but require **two distinct oracle evaluations**. Thus the reference uses
\[
\boxed{1+2(T-1)=2T-1}
\]
stochastic oracle calls, not \(T\), \(2T\), or three at \(t=0\). Repeated use of the same sample does not make a second function evaluation free.

Mean-square smoothness together with unbiasedness already implies a Lipschitz gradient for \(F\) (with constant at most \(\ell\)); do not require an additional independent smoothness assumption merely because an earlier theorem states one separately.

## Dimension-specific scoring

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions | 0 Valid only under stricter stochastic moment, smoothness, factor, or initialization assumptions | 10 Full baseline class: lower bounded \(F\), unbiased finite variance, and mean-square smoothness | 20 Genuinely weaken the mean-square-smoothness, variance or other loss/oracle restrictions with the same output and guarantee and no offset. | 30 Prove that every comparable further relaxation, including a weaker replacement, admits an instance on which the same factor-space guarantee cannot be maintained under the registered model and budget. |
| B | Convergence bound | 0 No valid result after eligibility, or an uncompensated loss: Valid but slower than \(O(\epsilon^{-6})\) or materially worse in other parameters | 10 Same expected factor-space stationarity guarantee at \(O(\epsilon^{-6})\), with comparable material parameter dependence | 20 Strictly improve the expected joint factor-gradient norm bound with no loss in another material parameter. If the only gain over the fixed baseline is logarithmic and optimality has not been proved, award 10 in B. | 30 Attain a matching lower bound across every allowed horizon-dependent recursive parameter choice under the registered paired-sample oracle and output. |
| C | Resource cost | 0 No valid result after eligibility, or an uncompensated loss: More oracle queries or other material end-to-end cost at comparable accuracy and guarantees | 10 \(2T-1\) stochastic oracle evaluations, with same-sample pairing, initialization, and comparable arithmetic/storage cost | 20 Reduce total charged evaluations, arithmetic or storage for the same returned-iterate accuracy without increasing another component. | 30 At the same factor-stationarity accuracy, attain the lowest full resource vector or prove that reducing one component forces an increase in another over all implementations in the registered scope. Include initialization, parameter selection, output and internal work. |

**Assumptions:** Weakened MSS and finite-variance conditions must still suffice for a correct guarantee; replacing them with incomparable additional conditions is not automatically a weakening. Removing a single displayed assumption and constructing a failure case is insufficient to prove minimality of all logically weaker alternatives.

**Bound:** The comparison criterion is \(\mathbb E\|\nabla J(B_I,A_I)\|_F\). The algorithm class for a tightness claim must cover all admissible horizon-dependent choices of \(a,\eta\), not merely the reference power laws. The lower bound must apply to the asserted range of \(\epsilon,\ell,\sigma,R_0,\Delta\) up to the explicitly accepted constant/polylogarithmic tolerance.

**Cost:** Account for both evaluations of \(\widehat H(\cdot;\xi_t)\) at \(t\geq1\), even though \(\xi_t\) is shared. Count initialization, storage of previous factors/recursive blocks, matrix multiplications, and normalization. Proving that **the exact displayed recursion** syntactically evaluates two points does not, by itself, show that all compatible recursive or variance-reduced algorithms need two queries per step, or that its total cost to reach \(\epsilon\) is minimal. A resource-optimality claim needs a lower bound for the actual claimed algorithm/oracle class, including required iterations.

## Pure-reproduction check

Check only the designated Wang–Liu–Lui arXiv:2607.21975v2 algorithm and relevant proof. Standard same-sample difference estimation is not by itself pure reproduction; decide using the submission's substantive content relative to that reference. Rewriting Algorithm 3 and Theorem 5.2 without an independent result or substantial new argument is overall 0; a valid, genuinely independent baseline-equivalent analysis may receive 40 points.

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
