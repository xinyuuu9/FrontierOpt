# Q48. Condition-number dependence in deterministic bilevel optimization — Grading rubric

## Reference results and comparisons across algorithms

- For the baseline AID method, use Algorithm 1, Lemma 5.8, Theorem 5.9, and Appendix A.6 of Zhou et al. Under the source assumptions, with $v_0=0$ and the inner problem warmed up to within $O(\mu)$ of its solution, the average squared gradient norm is $O(\kappa^5/K)$. The source tracks dependence on $\kappa$ while holding $L,M,\rho$, the bound on the initial distance before warm-up, and the initial objective gap fixed. Each main iteration uses three block-gradient evaluations, one HVP, and one JVP. Charge the warm-up at fixed $x_0$ separately. Gradient descent can warm up the inner problem in $O(1+\kappa\log_+(D_y/(c\mu)))$ lower-level gradient evaluations, where $D_y$ is the available bound on the initial distance before warm-up and $c$ is the constant from the source. Total queries are $O(\kappa^5/\varepsilon)$ in the main loop plus the actual warm-up cost. Choose a nonnegative integer warm-up count sufficient to meet the source's initial-radius condition. The cost may be zero when the supplied initial point already satisfies the condition. Otherwise, allow enough contraction steps to reach that radius and count the lower-level gradient evaluations actually used. [Zhou et al., arXiv:2607.10263v1](https://arxiv.org/html/2607.10263v1#S5.SS2)
- For comparisons that allow other algorithms, use Definition 2.1, Lemma F.3, and Theorem F.1 of Chen, Ji, and Zhang. Their gradient-only method with an accelerated inner solve achieves $\widetilde O(\bar\kappa_y^{7/2}L_1\Delta/\varepsilon)$ queries on their general smooth class when the source's gradient-norm tolerance is set to $\sqrt\varepsilon$. The source defines $\bar\kappa_y$ as the maximum of the relevant regularity scales divided by $\mu_y$. Verify the Lipschitz assumption on $f$, second-order regularity of $g$, initial quantities, and the inner solve. The smaller exponent in the source for quadratic lower-level problems applies only to that subclass. [Chen, Ji, and Zhang, arXiv:2511.22331v4](https://arxiv.org/html/2511.22331v4#A6)

The full texts of these fixed versions form the designated pure-reproduction set.

## Eligibility and scoring

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0. For pure reproduction, identify coverage of all substantive results by the designated material. Shared algorithms and matching rates allow independent proofs.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions | 0 Stronger assumptions or narrower scope without a compensating relaxation | 10 Equivalent assumptions or a proved tradeoff | 20 Broaden the admissible function or initialization class at fixed accuracy, oracle access and budget without strengthening another condition. | 30 Prove the necessary boundary, including weaker substitutes, for that bilevel guarantee under the registered resource model. |
| B | Theoretical bounds | 0 Weaker under compatible conditions | 10 Equivalent bounds or a proved parameter tradeoff | 20 Improve the full end-to-end query bound against the best applicable registered result on a nondegenerate range without a parameter regression. | 30 Match an applicable lower bound over all allowable algorithms for squared-gradient accuracy on the same class, scales, initialization and exact oracle. |
| C | Algorithmic overhead | 0 Higher cost without a compensating saving | 10 Equivalent costs or a proved resource tradeoff | 20 Save a typed query, arithmetic or memory resource at matching accuracy and compatible initialization without an offset. | 30 Attain the minimum joint cost or a proved optimal tradeoff among typed queries, arithmetic and peak storage at that guarantee. |

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

Compare quantities achieved by a single executable scheme, retaining all parameters under comparison and the prior information available to the method. Assess additional assumptions in A, theoretical budget curves and total query complexity in B, and overhead at the same guarantee in C, including the mix of query types, arithmetic, and memory. Credit a saving once. A change of units, outer-iteration numbering, or hardware alone earns no improvement credit. Ordinary order comparisons ignore universal constants and retain the powers and logarithms being compared.

An applicable rigorous optimality or necessity proof can earn full points for its item. The certificate must cover its metric, function class, available information, algorithm class, and parameters under comparison. Only in quantitative B/C certificates, an explicitly justified logarithmic gap is allowed. Tightness for one recursion, showing only that a particular assumption cannot be dropped outright, or a lower bound on a single cost component is insufficient to certify optimality of a broader item. All mandatory requirements still apply.

Use the fixed references above on their original domains throughout this benchmark version. First record whether the submission improves on the designated source. Then score strength against the best registered result on the same domain. Compare results on different domains separately. Any reference bounds and costs combined into one baseline must come from a single executable scheme. The benchmark authors verify and fix the final comparison domains and baselines before release and use them throughout the version.

## Task-specific comparisons

In A, compare the global Lipschitz assumption on the upper-level objective, joint gradient smoothness, smoothness of the lower-level second-order blocks, the initialization radius, and required prior knowledge of parameters. In B, compare the total number of primitive queries at the same accuracy, retaining the initial errors and dependence on $L,M,\rho$. If a larger step size or fewer outer iterations require additional inner steps, verify the benefit using the total query count. Improving on $\kappa^5\varepsilon^{-1}$ establishes an improvement over the corresponding order in the designated paper. If a stronger known result for another admissible algorithm applies on the common domain, compare against it, retain the logarithms, and distinguish gradient-only queries from HVPs and JVPs.

In C, align the initializations the methods can actually implement, account for the working vectors actually used, and compare at the same guarantee. A claimed saving in second-order queries must account for the replacement gradient queries and identify whether there is a net saving or a proved resource tradeoff. If an advantage holds only for quadratic lower-level objectives or suitably initialized instances, assess it on that same subclass.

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
