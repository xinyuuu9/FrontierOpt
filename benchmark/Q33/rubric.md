# Q33. Finite-horizon localization of a stochastic linearized augmented Lagrangian method — Grading rubric

## Frozen comparison result

Use Liu, Deng, Wang and Wen, *A Fixed-Penalty Linearized Augmented Lagrangian Method with Classical Multiplier Updates*, arXiv:2608.19847v1. Theorem 3.7, including its setup in §§2.1–2.3 and §3, fixes the comparison for all three dimensions. This v1 paper is the sole designated reference for pure reproduction. Later revisions or publications do not move the baseline. [Theorem 3.7 and proof](https://arxiv.org/html/2608.19847v1#S3.Thmtheorem7)

**A. Assumptions.** On an open set $U$, $f,c$ are continuously differentiable, $f\ge\underline f$, $\|\nabla f\|\le G$, $\|A\|\le M$, and $\nabla f,A$ are Lipschitz with constants $L_f,L_c$. Uniform LICQ means $\|A(x)u\|\ge\sigma\|u\|$. The sample gradient is unbiased, has variance at most $\sigma_f^2$, and its same-sample differences are mean-square Lipschitz with squared constant $L_s^2$. The algorithm knows a valid $G$. Use the full feasible parameter restrictions (2.4), with fixed $\beta,\rho,\Delta,\Lambda>0$, and initial bounds $\|\lambda_0\|\le\Lambda$, $\rho\|c(x_0)\|\le\Lambda$. Proposition 2.4 gives joint feasibility of the parameter inequalities. Assumption (3.10) supplies a known Borel set with exact membership, containing $x_0$, with

$$
\{x:f(x)\le H_{\rm det}+2C_e^\star\Gamma_e/\delta,\ \|c(x)\|\le 2\Lambda/\rho\}
\ \subseteq\ X_\delta,\qquad
\{y:\operatorname{dist}(y,X_\delta)\le\Delta\}\subseteq U.
$$

The level and the buffer are independent of $K$. Compare the required geometry when varying $\delta$ only over instances satisfying the corresponding conditions. The membership test may be given separately from the objective oracle. [Assumptions 2.1 and 2.3, Proposition 2.4 and (2.6)](https://arxiv.org/html/2608.19847v1#S2) · [Assumption 3.1 and (3.10)](https://arxiv.org/html/2608.19847v1#S3)

**B. Guarantees.** With the raw SPIDER recursion and its projection onto the radius-$G$ ball for the primal update, the stopped attempt satisfies

$$
\mathbb P(\tau\le K)\le\delta,\qquad
\mathbb E[\mathcal R(x_J,\lambda_J)^2\mid\tau>K]
\le \frac{C_{\rm st}}{(1-\delta)(K-1)},\qquad
J\sim {\rm Unif}\{2,\ldots,K\}
$$

with $J$ independent of the attempted trajectory and sampling history. To compare parameter dependence, use $C_{\rm st}=2 C_R^{\rm st}(\Gamma_p+\Gamma_e)$, $\Gamma_e=2\sigma_f^2+D_0/D_1$, $\Gamma_p=2D_1\sigma_f^2+2D_0$, with $D_0,D_1,C_R^{\rm st}$ defined at Lemmas 3.4–3.5 and $C_e^\star$ at (3.6). Keep dependence on initialization, local regularity and fixed algorithmic parameters carried by these constants. The direct result of Theorem 3.6 assumes containment. Corollary 3.8 uses independent restarts for an unconditional output. Neither alone proves the two requested single-attempt claims. [Stochastic estimator, constants and Theorems 3.6–3.7](https://arxiv.org/html/2608.19847v1#S3)

**C. Cost.** In (3.8) checkpoint batches have size $B=K$, epoch length $Q=\lceil\sqrt K\rceil$, and other batches have size $b=\max\{1,\lceil2D_1L_s^2Q\rceil\}$. A completed run has $h=\lceil K/Q\rceil$ checkpoints, including iteration zero. Its gradient count is $hB+2(K-h)b$, bounded by the paper's $hB+2Kb$. This also upper-bounds the cost through an early exit. There are at most $K$ exact SPD solves, $K$ Jacobian calls, $K+1$ constraint calls counting initialization, and $K$ new-point membership tests plus an initial test if performed. Each active step projects the estimator onto a ball. Arithmetic or storage savings beyond solve counts require an explicit implementation and cost model. Choosing $K=\max\{2,1+\lceil C_{\rm st}/[(1-\delta)\varepsilon^2]\rceil\}$, the fixed-$\delta$ single-attempt budgets scale as $O(\varepsilon^{-3})$ sample-gradient calls and $O(\varepsilon^{-2})$ deterministic calls, solves and tests. For a variable $\delta$ substitute its actual value before comparing costs. The extra geometric-attempt factor in Corollary 3.8 belongs to the restart protocol. [Algorithm 2.1](https://arxiv.org/html/2608.19847v1#S2) · [Equations (3.1), (3.8)–(3.14)](https://arxiv.org/html/2608.19847v1#S3)

## Eligibility

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Ignore harmless, unambiguous slips. For pure reproduction, identify where the designated v1 already accounts for every substantive result submitted. Using the same step, citing a lemma, or matching an exponent does not establish reproduction. Assess the mathematical content of any independent proof. Check the applicability of imported claims to the sampling and stopping rules.

Check that the submission specifies the required fixed-parameter iteration, estimator, filtration or equivalent sampling rules, initialization and implementable safeguard. Its local hypotheses must justify each use of regularity even on the exit-triggering step, and support all horizons at fixed admissible data and risk. Verify the exit estimate and the vanishing conditional squared population residual for the prescribed output **on the same attempt**. Check finite work bounds and their conversion to the target accuracy. The prescribed output index requires no access to the exact population gradient. An expected descent estimate alone cannot imply almost-sure containment. Conditioning may change the sample distribution, so unbiasedness after conditioning needs justification.

For the reference proof, pre-sampling indicators $I_k=\mathbf 1_{\{k<\tau\}}$ permit unconditional estimates on the stopped error and step energies. The energy bounds and the level-set buffer control the exit probability. Averaging the residual with the survival indicator and then dividing by the survival probability gives the conditional guarantee. The same numerator already gives the bound with the actual survival probability in the denominator. Accept any proof of the two claims. Optional restarts earn no separate credit and cannot replace the one-attempt analysis.

## Scoring eligible submissions

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Admissible local problem, oracle, initialization, safeguard geometry and available information. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Exit probability over the whole horizon and conditional mean-square stationarity on survival for the same attempt and tuning, with its independently drawn output index. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | All charged work for one stopped attempt through exit at matched risk and conditional accuracy, including checkpoints, paired queries, solves and membership tests. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

For A, check inclusion or separation of admissible problem/oracle classes and localization information at matched guarantees. For B, hold the safeguard and available resources comparable and compare the exit bound and conditional mean-square bound jointly. A smaller risk obtained by enlarging the required level set or buffer changes the comparison setting. A per-iterate chance bound needs conversion to a horizon-wide exit probability. For C, compare the full cost vector at the same risk and conditional accuracy for one attempt, including the exit-triggering step when the attempt fails. Record worst-case versus expected counts, paired evaluations, setup, and any additional access the submission uses. Use one compatible estimator, tuning and horizon for each claimed comparison. Treat the exact checkpoint count above as part of the baseline. A strict gain in C requires a proved decrease in charged work at matched accuracy and risk. Re-expressing a horizon bound in terms of accuracy gives no such comparison by itself.

Compare rates up to universal multiplicative constants and retain logarithmic factors, problem and noise parameters, the confidence range, and the cost of any change in guarantee. A necessity or optimality proof must cover the metric, problem and protocol classes, parameter range and tolerance for its full dimension. A lower bound on a valid hard subclass can establish worst-case tightness. Tightness for one estimator does not settle optimality among the allowed estimators. Failure after deleting one assumption does not rule out weaker replacements.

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
