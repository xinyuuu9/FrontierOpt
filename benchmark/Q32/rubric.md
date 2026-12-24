# Q32. Feasibility and stationarity for a fixed-penalty iteration — Grading rubric

## Frozen reference

The strength baseline is Algorithm 2.1 and Theorem 2.12 of Benqi Liu, Kangkang Deng, Zichen Wang and Zaiwen Wen, *A Fixed-Penalty Linearized Augmented Lagrangian Method with Classical Multiplier Updates*, v1. Assumptions 2.1, 2.3 and 2.5, Proposition 2.4, Theorem 2.10 and Lemma 2.11 specify its hypotheses and constants. The designated reproduction set is this paper in v1. For this comparison, full-sequence convergence under additional assumptions and stochastic guarantees are outside scope. [Version record](https://arxiv.org/abs/2608.19847v1) · [Theorem 2.12](https://arxiv.org/html/2608.19847v1#S2.Thmtheorem12)

## Eligibility

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Ignore harmless typographical errors. Check the following before awarding the **10 base points**.

- Both updates match the displayed iteration, with admissible positive $\beta,\rho$ independent of $K,\varepsilon$. The stated class includes nonconvex objectives and nonlinear constraints. The proof establishes well-definedness, a uniform multiplier bound and the validity of any local estimates from the data and initialization.
- The rule returns an actual generated pair satisfying the aggregate residual tolerance for every stated accuracy, with a quantitative finite-horizon and iteration bound. An averaged primal point, a multiplier chosen after the run, or only an expectation for a randomly returned pair does not establish the deterministic return guarantee.
- The resource account covers all requested calls, exact solves, per-step work, storage, initialization and output selection. A weaker proved rate or the absence of a uniform-index strengthening affects B. Neither is a missing mandatory part.
- To establish pure reproduction, identify how the designated v1 accounts for all substantive mathematical results of the submission. The prescribed update, the same asymptotic order, or an unchanged score on a dimension is insufficient evidence. Assess any independent proof or estimate on its mathematical content, including when its final rate matches the reference. For imported results, verify the source and the assumptions that permit their use.

## Comparison by dimension

**A. Assumptions (30 points).** The reference uses an open region $U$ with $f\ge\underline f$, $\|\nabla f\|\le G$, $\|A\|\le M$, Lipschitz constants $L_f,L_c$ for $\nabla f,A$, and $\|A(x)u\|\ge\sigma\|u\|$. Fixed $\Delta,\Lambda,\beta,\rho>0$ satisfy the four inequalities (2.4), and initialization satisfies $\|\lambda_0\|\le\Lambda$, $\rho\|c(x_0)\|\le\Lambda$. Proposition 2.4 ensures feasibility of the four inequalities. Initialization and the geometric buffer remain separate. With $H_{\rm det}$ from (2.6), the closed $\Delta$-neighborhood of $\{x:f(x)\le H_{\rm det},\ \|c(x)\|\le 2\Lambda/\rho\}$ lies in $U$. Theorem 2.10 then proves segment containment, $\|p_k\|\le\Delta$ and $\|\lambda_k\|\le\Lambda$ for every $k$. Compare the actual admissible problem, start and parameter sets after eliminating auxiliary choices. A weaker sufficient condition earns a strict improvement only if it preserves the matched guarantee and extends the admissible set.

**B. Residual and iteration bounds (30 points).** For every $K\ge2$, the reference gives

$$
\min_{2\le j\le K}R_j^2
\ \le\ \frac{1}{K-1}\sum_{j=2}^K R_j^2
\ \le\ \frac{C_{\rm det}}{K-1},
\qquad
C_{\rm det}=C_R\!\left[\Delta^2+\frac{8(\Phi_1-\underline\Phi)}{\beta}\right].
$$

Here $C_R=C_s^2+C_{\lambda,p}/\rho^2$, $C_s=\beta+\rho M(L_c/2)\Delta+L_f+L_c\Lambda$, and $\underline\Phi=\underline f-\Lambda^2/(2\rho)$. Use the definition of $C_{\lambda,p}$ before Assumption 2.3 and the potential $\Phi_1$ from (2.10) in parameter comparisons. The average is the expected squared residual of a uniform index on the *deterministic* trajectory. Scanning these indices returns a pair with $R_j\le\varepsilon$ once $K-1\ge C_{\rm det}\varepsilon^{-2}$. Compare both guarantees, the full prefactor dependence and the iteration order. A best-only guarantee at the same rate is weaker. A componentwise guarantee meets the aggregate tolerance by running at $\varepsilon/\sqrt2$.

**C. Computational cost (30 points).** The reference needs $c(x_0)$ at initialization. Each step uses one objective gradient, one Jacobian, one new constraint value and one exact symmetric positive-definite solve. After $K$ steps, a scan through $x_K$ can reuse stored or streamed values and charge one additional gradient and Jacobian at $x_K$ if needed. Thus all four counts to accuracy are $O(\varepsilon^{-2})$ for fixed problem data. Compare arithmetic and storage under the same matrix representation. The reference allows reduction to an $m\times m$ system via Woodbury. For a dense explicit Jacobian, forming $A_k^\top A_k$ and using classical Cholesky gives a comparison implementation with $O(nm^2+m^3+n)$ arithmetic operations outside the oracles and $O(nm+m^2+n)$ stored scalars per step, including the Jacobian. These are implementation upper bounds. Compare a structured implementation with the same structure made available to the reference. Compare per-step, setup and output work separately, then verify totals using the horizon justified in B. A shorter horizon by itself earns no second improvement in C.

The deterministic run and $C_{\rm det}$ are independent of $K$. Hence the bound on the partial sums already gives $\sum_{j=2}^{\infty}R_j^2\le C_{\rm det}$ and $R_j\to0$. The first index with $R_j\le\varepsilon$ is also a valid output and can be detected without knowing $C_{\rm det}$.

## Assigning scores

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Admissible nonconvex nonlinear instances, local region, initial pairs, fixed parameters and available information. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Residual bounds at generated pairs, the deterministic return budget and the uniform-index mean-square guarantee when available. A best-pair-only result can be eligible with a weaker B. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Actual derivative and constraint calls, exact SPD solves, local linear algebra, storage and the scan or test used to return the pair. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

For B, a deterministic best-pair guarantee can pass without a comparable uniform-index mean-square guarantee and may then be inferior. Keep the problem-data dependence and fixed parameter choices matched.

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
