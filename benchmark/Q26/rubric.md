# Q26. Component Query Complexity of Finite-Sum Bilevel Optimization — Grading rubric

## Reference results and comparisons across admissible algorithms

| Fixed reference | Role and scope |
|---|---|
| [Dagréou et al., 2201.13409v4](https://arxiv.org/html/2201.13409v4#S3.SS4), Theorem 3, §2.2, Appendix C.9 and Appendix D | SABA bounds the average of the expected squared gradient norms by $O((n+m)^{2/3}/K)$. Under the paper’s assumptions and stepsizes, the number of component queries, including one full initialization, is $O(N+N^{2/3}/\varepsilon)$, where $N=n+m$. Use Assumptions 3.1–3.3 and 3.7–3.8 for the comparison, retaining the component regularity conditions and initial errors. |
| [Chu et al., 2405.18777v2](https://arxiv.org/html/2405.18777v2), Theorem 3.7, Remark 3.8, Algorithm 1 | Use the finite-sum result for SPABA. Under the paper’s regularity, batch-size, and refresh conditions, the bound on the average of the expected squared gradient norms applies to an iterate whose index is drawn uniformly and independently of the run. Including full initialization and the expected number of component queries per iteration gives $O(N+\sqrt N/\varepsilon)$ queries. |
| [Chu et al., 2505.01258v2](https://arxiv.org/html/2505.01258v2#S6), Theorems 16 and 18 | SFFBA and MSEBA provide query and storage comparisons for their respective algorithms and assumptions. When invoking the $\inf_k\mathbb E$ bound stated in the paper, specify an implementable output rule. It may be derived from the weighted sum in the corresponding proof. Simply returning an unobservable best iterate does not suffice. |
| [SICBO, 2610.24538v1](https://arxiv.org/html/2610.24538v1), Theorem 5.1 | This gradient-only reference assumes, among other conditions, componentwise strong convexity at the lower level and a globally bounded $\nabla_yf$. The paper sets the tolerance for the expected squared gradient norm to $e^2$. Setting $e=\sqrt\varepsilon$ gives $\widetilde O(N+\sqrt N\kappa^{7/2}/\varepsilon)$ queries. Retain the paper’s normalization and other parameters. Use this result only under compatible conditions. |
| [Dagréou et al., AISTATS 2024](https://proceedings.mlr.press/v238/dagreou24a.html), SRBA and Theorem 2 | The paper gives an upper bound in its model and a lower bound for linear bilevel algorithms. The lower bound has accuracy and dimension restrictions. Extending it to all algorithms requires additional justification. |

The designated reference set for checking pure reproduction consists of the full texts of the works listed above.

## Eligibility and scoring

Check that the instances covered retain coupling between the two levels and allow differences among components. If the proof covers only special cases in which the lower-level solution is already known or the components within each finite sum are identical, the required upper bound remains unproved.

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Otherwise, a mathematically correct submission that meets all mandatory requirements earns 10 base points. A harmless typo does not trigger a zero score. A finding of pure reproduction must explain how the fixed references cover every substantive result in the submission. Using the same algorithm, obtaining a bound of the same order, or failing to outperform the baseline is insufficient on its own to establish pure reproduction. Correct and complete results that are weaker than the baseline remain eligible for scoring. If a completed comparison cannot determine which result is better, award 10 for that dimension. Only an unfinished review leaves the affected dimension and the total pending.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | The effective coupled finite-sum class, component regularity, heterogeneity, known quantities and indexed oracle access. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | A guarantee at the actual output for the expected squared hypergradient and cumulative queries at tolerance epsilon. Include startup, dependence on both sum sizes and the complete applicable parameter ranges. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Independent resource composition, including indexed blocks, HVPs, mixed products, substitute primitives, arithmetic, refreshes and peak storage. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

Retain the compared powers and logarithms for ordinary comparisons. Only a full-dimension optimality or necessity certificate may use an explicitly justified gap of at most logarithmic order.

The total score is 10+A+B+C. Score A, B, and C using the four tiers in the table. Base each comparison on a single implementable scheme and account for all parameters under comparison and all prior information available to the algorithm. Assess the cost of additional assumptions under A. Under B, assess the theoretical relationship between budget and accuracy as well as the total query complexity. Under C, assess the breakdown by query type, arithmetic, memory, and other overhead for the same guarantee. Count each saving only once. Changing units, merely relabeling outer iterations, or changing only the hardware configuration earns no improvement credit. For ordinary comparisons of asymptotic order, ignore universal constants and retain the powers and logarithms under comparison.

A rigorous, applicable proof of optimality or necessity can earn full credit for the corresponding dimension. The certificate must cover the metric, function class, available information, class of algorithms, and parameters compared in that dimension. Specify the comparison tolerance, allowing at most a justified logarithmic gap. Tightness for a fixed recurrence, merely ruling out the outright removal of one assumption, or a lower bound on only one cost component is insufficient to certify optimality of a broader dimension as a whole. All mandatory requirements still apply.

For this benchmark version, use the fixed references in the table on their original domains of applicability. Compare the stated results in the listed regimes using the oracle and other resources allowed in each original model. When different results have different strengths and weaknesses, record where each applies. If an upper bound depends on selecting a method for each instance, state what information that choice requires in advance and account for its cost.

## What to check in each dimension

For A, check regularity of the aggregate functions and their components, whether lower-level strong convexity is required of the aggregate or of the components, bounds on gradients along the graph of the lower-level solution map, and whether observable information is needed in advance or a warm-up is required. For B, first compare the full complexity curve in $N,\varepsilon$, retaining the effects of unequal $m,n$, the condition number, initial errors, and batch or refresh costs. Replacing $N^{2/3}$ with the known $\sqrt N$ dependence alone can improve on the original paper’s result. On the same domain of applicability, it has the same order as the known bound among admissible algorithms. Report the start-up cost the algorithm actually requires on the common domain and the smallest total budget that can be certified. If a result being compared requires advance knowledge of a noise or conditioning parameter, record that information under A and charge the cost of acquiring it to that scheme.

For C, account separately for component gradients, HVPs, JVPs, initialization, and peak memory. A cached implementation of SABA evaluates 3 gradient blocks, 1 HVP, and 1 JVP per iteration. Its derivative table stores $n(2d_y+d_x)+m(d_y+d_x)$ scalars. Account separately for the algorithm’s working state. Filling the entire table requires $n+2m$ gradient-block evaluations, $n$ HVPs, and $n$ JVPs. When comparing across admissible algorithms, also consider known implementations that stream batch sums and those that keep no persistent per-sample table. Replacing SABA’s table with constant memory alone does not establish an improvement over the full range of known results.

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
