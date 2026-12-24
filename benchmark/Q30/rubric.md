# Q30. Finite-Time Stationarity in Stochastic Bilevel Optimization — Grading rubric

## References for comparing algorithms

- For SOBA, use Theorem 1, §2.1 and Appendices C.7 and D of Dagréou et al. Under the paper’s uniform finite-sum sampling and direction-moment conditions, $K$ rounds give an $O(K^{-1/2})$ bound on the average squared gradient norm. For unit batch sizes this gives $O(\varepsilon^{-2})$ queries. Each round uses three gradient-block evaluations, one Hessian–vector product (HVP) and one mixed Jacobian–vector product (JVP). Retain Assumptions 3.1–3.3 and 3.6–3.7 and the initial tracking errors. The theorem directly covers the task’s finite-sum case. To transfer it to general expectations, verify the conditional unbiasedness and direction-moment conditions it requires. [Dagréou et al., arXiv:2201.13409v4](https://arxiv.org/html/2201.13409v4#S3.SS3)
- For MA-SOBA, use Algorithm 1, Assumptions 1–2 and Theorem 3 of Chen, Xiao and Balasubramanian. When $\mathcal X=\mathbb R^{d_x}$, the squared projected-gradient residual equals the squared gradient norm, and a uniformly selected iterate is an implementable output. Retain the bounds on gradient noise, the Hessian and Jacobian moment conditions and the paper’s conditional independence assumptions. Under standard population smoothness, the $K^{-1/2}$ and $\varepsilon^{-2}$ orders hold without SOBA’s Lipschitz upper-level Hessian and Lipschitz lower-level third derivative. Check the noise conditions of the two papers separately. [Chen, Xiao and Balasubramanian, JMLR 25(151)](https://www.jmlr.org/papers/volume25/23-1323/23-1323.pdf)
- Use the stochastic HVP lower bound of Chen, Ji and Zhang only where its scope applies. Convert the paper’s gradient-norm tolerance $e$ to this task’s $\varepsilon=e^2$. Check the oracle, probability guarantee, parameters, initialization and dimension. The accuracy exponent alone cannot certify optimality of the whole B dimension. [Chen, Ji and Zhang, arXiv:2511.22331v4](https://arxiv.org/html/2511.22331v4)
- For the extended model that permits reusing one sample at different points, use Theorem 3.9, Remark 3.10 and Appendix G of Chu et al. Under the paper’s mean-square smoothness and variance conditions, SPABA has sample-query complexity $O(\varepsilon^{-3/2})$. Include the initial batch and both evaluations of each paired sample. Apply this bound only to the extended oracle model. [Chu et al., arXiv:2405.18777v2](https://arxiv.org/html/2405.18777v2)

The full texts of these four fixed references form the designated pure-reproduction set.

## Eligibility and scoring

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Award 10 base points for a mathematically correct submission that completes the mandatory work and passes the reproduction check. Disregard harmless typos. A pure-reproduction finding must explain how the fixed references cover all substantive results. Reuse of an algorithm, matching the order of a bound or failure to exceed the baseline is insufficient on its own. Correct and complete weaker results remain eligible. award 10 in a dimension if a completed comparison cannot determine an ordering. Keep a dimension and the dependent total pending only while its review is incomplete.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Applicable regularity, noise, prior information and whether the oracle permits same-sample evaluations at different points. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Finite-time guarantee for the expected squared gradient at the implementable output and the total queries needed. Use the basic or extended-model comparator on its actual domain. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Separate fresh samples from individual point/block/product evaluations. Include substitute work, batch handling and peak storage. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

Retain the compared powers and logarithms for ordinary comparisons. Only a full-dimension optimality or necessity certificate may use an explicitly justified gap of at most logarithmic order.

The total score is 10 + A + B + C. Use the four tiers in the table for each dimension. Compare a single executable configuration, retaining all parameters under comparison and the prior information available. Assess added assumptions in A, theoretical budget curves and total query complexity in B, and the mix of query types, arithmetic and memory costs for the same guarantee in C. Credit a saving once. A mere change of units, outer iteration numbering or hardware earns no improvement credit. Ordinary order comparisons ignore universal constants and retain the relevant powers and logarithms.

An applicable rigorous optimality or necessity proof can earn the maximum for its dimension. The certificate must cover that dimension’s metric, function class, available information, algorithm class and parameters. State the comparison tolerance and justify any gap, which may be at most logarithmic. Tightness for one recursion, showing only that an assumption cannot be dropped outright, or a lower bound for a single cost component does not establish optimality of a broader dimension. All mandatory requirements still apply.

Use the fixed references above on their original domains. First record whether the result improves on the designated source. Then score strength against the best registered result on the same domain. Compare results from different regimes separately. Any baseline used as a single algorithm must be executable with one set of choices. The benchmark authors verify and fix the comparison regimes and baselines before release for use throughout the version.

## Task-specific comparisons

In A, compare the order of population smoothness, gradient bounds on the graph of the lower-level solution map, global or trajectory-wise moment bounds, conditional independence and prior knowledge of parameters. At the same guarantee, removing SOBA’s higher-order conditions while staying within the known MA-SOBA scope improves on SOBA. It may still match the best registered result. In B, align the squared gradient norm at the output and the total query budget before comparing dependence on conditioning, noise and initial quantities. Resampling independently for a paired difference does not justify using a variance bound that requires the same sample. For paired queries, compare B and C under that same extended oracle and record the required information and regularity in A.

In C, distinguish the number of samples actually drawn, block-gradient evaluations and product queries. The reference methods typically use a constant number of state and working vectors, with vector storage of order $O(d_x+d_y)$. Charge batch averaging, reuse of stored history and internal solves at their actual cost. For a claim that HVPs or JVPs are eliminated, check the replacement gradient queries and the statistical conditions under which they are valid.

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
