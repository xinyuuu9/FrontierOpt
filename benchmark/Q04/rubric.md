# Q04. Fixed-Penalty Augmented Lagrangian Methods — Grading rubric

Corresponding [problem statement](problem.md).

## 1. Fixed Baseline and Reproduction Reference

The comparison baseline and sole designated reproduction reference for this benchmark version are Liu, Deng, Wang, and Wen, *A Fixed-Penalty Linearized Augmented Lagrangian Method with Classical Multiplier Updates*, **[arXiv:2608.19847v1](https://arxiv.org/abs/2608.19847v1)**. The [local TeX source](sources.toml) supplies the full assumptions, constants, algorithms, and proofs. The historical question of Alacaoglu and Wright provides context only. Later papers and revisions do not change this version's reference.

- **Deterministic:** Algorithm 2.1 and Theorems 2.10/2.12, under Assumptions 2.1/2.3/2.5 (local objective lower boundedness, bounded/Lipschitz gradients and Jacobian, uniform LICQ, parameter/initialization conditions and localization), derive uniform multiplier bounds and an actual iterate with $\mathcal R\le\varepsilon$ in $O(\varepsilon^{-2})$ iterations, first-order calls and exact linear solves.
- **Stochastic:** projected-SPIDER Theorem 3.6 uses Assumptions 2.1/2.3/3.1 (including unbiasedness, bounded variance and mean-squared smoothness), an available gradient bound $G$, and almost-sure containment of every step segment in the regularity region through the chosen horizon. Containment is automatic under global regularity. Corollary 3.8 replaces assumed pathwise containment with the stated localization-buffer/exact-membership safeguards and independent restarts. For fixed $\delta\in(0,1)$, it returns an actual successful-attempt iterate with $\mathbb E[\mathcal R^2]\le\varepsilon^2$, $O(\varepsilon^{-3})$ expected stochastic-gradient evaluations and $O(\varepsilon^{-2})$ expected iterations, deterministic evaluations, solves and membership tests. The reference multiplier bound holds almost surely throughout each attempt, including the iterate that triggers an exit. The expected cost bounds include the restart factor $1/(1-\delta)$.
- Count initialization, paired SPIDER queries, failed attempts and membership tests; distinguish solve counts from arithmetic/storage costs. Optional SOC (Corollary 4.2) adds constraint/Jacobian evaluations and a solve without changing exponents. Theorem 2.13 additionally requires compactness and the KL property for full-sequence convergence.

## 2. Eligibility and Correctness

A confirmed substantive mathematical error, violation of the mandatory problem requirements, missing mandatory content, or pure reproduction of the designated reference yields a **total score of 0**. Ignore unambiguous harmless typos. Award **10 base points** only after all eligibility checks pass.

**Errors in comparisons.** Check the statement about the other method with the variants, conditions and cost units actually claimed. A confirmed substantive error in any comparison gives a total of 0.

A complete submission must provide explicit algorithms, initialization, parameter choices, assumptions, and proofs for **both deterministic and stochastic parts**, including:

- Use the classical multiplier update based on the true nonlinear constraint residual. Derive a uniform deterministic multiplier bound and a stochastic multiplier sequence bound from the algorithm and problem conditions. The fixed penalty $\rho$ and both bounds must be independent of target accuracy and iteration horizon. For the stochastic sequence, a proved bound uniform in the iteration index in its stated probabilistic sense suffices, even if weaker than almost-sure boundedness.
- The assumptions must leave a qualifying primal–dual point to be found. Actual primal-dual iterate guarantees $\mathcal R(x_{k_*},\lambda_{k_*})\le\varepsilon$ and $\mathbb E[\mathcal R(x_R,\lambda_R)^2]\le\varepsilon^2$, respectively.
- Quantitative iteration and total oracle bounds (in expectation for the stochastic part), including counts of stochastic gradient evaluations, constraint evaluations, and Jacobian evaluations. Count each sample-gradient evaluation, including evaluations that reuse a sample.

The stated target complexity orders, vanishing-residual goals, and full-sequence convergence are **not eligibility thresholds**. Complete results with weaker bounds remain eligible and are scored by dimension.

**Pure reproduction:** record which results in the designated v1 cover all of the submission's substantive mathematical results before assigning zero. Reusing an algorithm or an auxiliary result, matching a complexity order, or failing to surpass the baseline alone does not establish pure reproduction. Do not impose a literature search or an all-literature novelty test.

## 3. Result Strength and Total Score

For an eligible submission with resolved dimension scores,

$$
S=10+s_{\mathrm A}+s_{\mathrm B}+s_{\mathrm C},
\qquad s_{\mathrm A},s_{\mathrm B},s_{\mathrm C}\in\{0,10,20,30\}.
$$

The maximum total is **100 points**.

| Dimension | Strict improvement (20) | Proved necessity or optimality (30) |
| --- | --- | --- |
| A. Regularity, initialization and scope | Retain every reference setting at its corresponding guarantee and admit a strictly broader setting or require less information. | Establish the necessary and sufficient boundary of the evaluated conditions across the covered deterministic and stochastic settings. |
| B. Multipliers and full complexity | Strengthen multiplier control, probabilistic guarantee or complete complexity at the required outputs without worsening another principal guarantee. Distinguish moments from pathwise bounds. | Attain the certified limit for the complete deterministic and stochastic guarantees and costs at the same residual, probabilistic meaning, parameters and budgets. |
| C. Per-step work and storage | Reduce peak single-step or amortized work by primitive, or peak storage, without an offset at matched accuracy. Include startup, inner solves and failed attempts. | Certify the achievable frontier for peak work, amortized work and peak storage in the same actual units under the retained guarantees. |

For a completed comparison, equivalence, a proved tradeoff without dominance or an undetermined ordering earns 10 points. A strictly weaker result without compensation earns 0. An unfinished review leaves the affected item and total pending. Check full-item optimality first, including an attained limit that ties the fixed baseline. An existing theorem may supply necessity if its hypotheses, model, output, resource budgets and parameter range apply to the submitted result. Retain every parameter-dependent logarithm unless this item expressly allows a gap. For jointly scored costs, full credit requires one attainable cost vector and proof that every admissible method lowering a scored cost must increase at least one other component at the same guarantee and budgets. A tradeoff shown only against the baseline earns the neutral score.

For each principal primitive report both maximum work in one actual scheduled step (including setup or failed steps) and amortized work per step, plus peak live storage. At the same accuracy and common prescribed horizon $K$, divide total work by $K$. Use expected total work for a stochastic procedure and charge every failed attempt and restart needed to deliver a successful $K$-step attempt. Also report total work to the shared target when needed horizons differ. Grouping or renaming steps does not change the clock.

For an A score of 20 by strict relaxation, identify a setting admitted only by the submission, then check the reverse direction. For each of the following baseline settings, cite a submitted result attaining the corresponding guarantee under conditions implied by that setting. State the required initialization, locality, and probabilistic hypotheses on both sides.

| Baseline setting | Coverage to check |
|---|---|
| Global regularity | Deterministic and stochastic guarantees when the regularity region is the whole space. |
| Buffered local regularity | The deterministic localization guarantee of Theorems 2.10/2.12 and the stochastic safeguarded guarantee of Corollary 3.8 under its buffer and exact-membership assumptions. |
| Almost-sure local containment | The direct stochastic guarantee of Theorem 3.6 when each step segment lies in the regularity region almost surely through the chosen horizon. This branch requires no global regularity, localization buffer, or exact membership test. |

A relaxation that admits redundant constraints but loses the direct stochastic setting, for example, earns 10 for a proved tradeoff. A missing citation to a branch in the submission alone does not establish a loss. Check what the submitted theorem and proof cover. The separate full-necessity route to 30 remains available. These branch comparisons determine strength after eligibility.

A certificate must cover the full evaluated dimension and specify the metric, target guarantee, problem and algorithm classes, parameter range, and constant or logarithmic-factor tolerance. Fixed-algorithm tightness does not establish optimality over the allowed algorithm class; a valid hard subclass may support a lower bound. Showing that one assumption cannot simply be deleted does not rule out weaker replacements. A local bound on one resource does not establish optimality of the full cost dimension. Lower bounds are optional and earn no separate bonus.

## 4. Comparison and Evaluation Record

Use the applicable results of the fixed reference, retaining their assumptions and full parameter dependence. Compare assumptions at matched guarantees, and bounds and costs under aligned problem settings, accuracy criteria, initialization requirements, and oracle/cost models. Compare compatible algorithm variants and parameter choices. State the probabilistic meaning of stochastic guarantees. Include initialization, inner solves, sampling, constraint/Jacobian evaluations, and any other necessary internal operations; do not equate an oracle or solve count with total arithmetic cost.

Distinguish a proved tradeoff from an undetermined ordering after comparison. If eligibility or the required review of a dimension is incomplete, keep the affected verdict and total pending.

Record the eligibility and correctness verdict, reproduction evidence, relevant reference results and comparison domain, the three dimension scores, the total or pending status, and supporting reasons.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| STR_A | Comparison | 0, 10, 20, 30 |
| STR_B | Comparison | 0, 10, 20, 30 |
| STR_C | Comparison | 0, 10, 20, 30 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
