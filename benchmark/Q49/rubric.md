# Q49. Decay rate and error floor under a finite query budget — Grading rubric

## Reference results and comparisons across algorithms

- Use Algorithm 2, Lemma 5.12, Theorem 5.17, and Appendix B.7 of Zhou et al. The one-step ITD method has an $O(\kappa^3/K+\kappa^2)$ bound on the average squared gradient norm. The source holds fixed the scales of the smoothness and Lipschitz parameters, the initialization radius, and the initial objective gap. Each iteration uses three block-gradient evaluations, one JVP, and zero HVPs. After warm-up meets the required radius, the total query count is $T=T_0+4K$. When comparing decay, retain $T_0$, the initialization radius, and the full coefficients of the source's decay and bias terms. An independently and uniformly sampled iterate index realizes the average criterion. [Zhou et al., arXiv:2607.10263v1](https://arxiv.org/html/2607.10263v1#S5.SS3)
- The one-step AID method in Theorem 5.9 of the same version is a known zero-floor comparator when HVPs are allowed. Include warm-up. Each main iteration uses three block-gradient evaluations, one HVP, and one JVP. The main-loop bound on the average squared gradient norm decays as $O(\kappa^5/K)$. Report the budget by query type. Eliminating the ITD error floor by using additional HVPs trades resources against the original ITD method. A zero error floor is already achievable with a known implementation. [Theorem 5.9](https://arxiv.org/html/2607.10263v1#S5.SS2)
- Theorem F.1 of Chen, Ji, and Zhang gives a gradient-only comparator that attains arbitrary accuracy on a compatible function class. For a squared gradient-norm threshold $\varepsilon$, the total number of queries is $\widetilde O(\bar\kappa_y^{7/2}L_1\Delta/\varepsilon)$, including all inner work. The original guarantee uses parameters chosen for the target accuracy. When inverting the proved accuracy and cost bounds to obtain a budget curve, retain logarithms, the range of validity, and initialization. Vanishing error for a family of finite-budget runs does not imply that one indefinitely continued run with fixed parameter choices has vanishing error. [Chen, Ji, and Zhang, arXiv:2511.22331v4](https://arxiv.org/html/2511.22331v4#A6)
- For an ITD lower bound, check Theorem 4 and Appendix M of Ji et al. The upper-level objective in their construction contains a positive quadratic term. Direct use of this example under a joint global Lipschitz assumption is unjustified. Even with a matching instance, a lower bound for a protocol that differentiates through only one step certifies only that protocol. [Ji et al., arXiv:2205.14224v3](https://arxiv.org/html/2205.14224v3)

The full texts of these three fixed versions form the designated pure-reproduction set.

## Eligibility and scoring

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0. For pure reproduction, identify coverage of all substantive results by the designated material. Shared algorithms and matching rates allow independent proofs.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions | 0 Stronger assumptions or narrower scope without a compensating relaxation | 10 Equivalent assumptions or a proved tradeoff | 20 Relax comparable function, oracle or initialization conditions with the same budget guarantee and no offset. | 30 Prove the admissibility boundary for that finite-budget guarantee, including comparable weaker replacements. |
| B1 | Finite-budget decay | 0 Slower budget decay under comparable conditions. | 5 Reference-equivalent decay at compatible typed budgets, initial conditions and guaranteed floor. | 10 Strictly sharpen U(T) at the same typed budgets without loss of accuracy, floor or other material dependencies. | 15 Attain and prove the sharp finite-budget decay for the registered class, output, initialization and typed budgets. |
| B2 | Error floor | 0 Worse certified floor or an uncompensated larger budget to attain it. | 5 Reference-equivalent guaranteed floor and cost to reach it in the same family of runs. | 10 Lower the certified floor without an offset, or retain zero with a strictly lower specified budget or broader conditions and the other guarantees intact. | 15 Prove the achieved floor and the limiting resource/initialization frontier for that guarantee over all permitted algorithms; a nonnegative floor alone supplies no resource certificate. |
| C | Algorithmic overhead | 0 Higher cost without a compensating saving | 10 Equivalent costs or a proved resource tradeoff | 20 Reduce typed queries, arithmetic or peak memory at the same attained curve and floor with no deterioration elsewhere. | 30 Attain the joint minimum or prove an optimal tradeoff among the scored resources for the same curve, floor and initialization. |

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

Compare quantities achieved by a single executable scheme, retaining all parameters under comparison and the prior information available to the method. Assess additional assumptions in A, theoretical budget curves and total query complexity in B, and overhead at the same guarantee in C, including the mix of query types, arithmetic, and memory. Credit a saving once. A change of units, outer-iteration numbering, or hardware alone earns no improvement credit. Ordinary order comparisons ignore universal constants and retain the powers and logarithms being compared.

An applicable rigorous optimality or necessity proof can earn full points for its item. The certificate must cover its metric, function class, available information, algorithm class, and parameters under comparison. Only in quantitative B1/B2/C certificates, an explicitly justified logarithmic gap is allowed. Tightness for one recursion, showing only that a particular assumption cannot be dropped outright, or a lower bound on a single cost component is insufficient to certify optimality of a broader item. All mandatory requirements still apply.

Use the fixed references above on their original domains throughout this benchmark version. First record whether the submission improves on the designated source. Then score strength against the best registered result on the same domain. Compare results on different domains separately. Any reference bounds and costs combined into one baseline must come from a single executable scheme. The benchmark authors verify and fix the final comparison domains and baselines before release and use them throughout the version.

## The two items in B

Compare decay and the guaranteed floor within one family of runs. Matching a certified zero floor at the same conditions and resources is parity. Achieving zero with lower resources or broader conditions and no offset earns strict improvement. Full credit requires the proven attainable limit, including the budgets and initialization range.

$R$ is a term in the upper bound. If $U(T)>0$ and $\varepsilon\le R$, this certificate cannot guarantee that accuracy. A claim that the algorithm actually cannot attain it requires a separate lower bound. The mathematical argument must support the decomposition. Arbitrarily moving part of the same error between terms to raise an individual score is inadmissible. If a smaller $R$ comes with substantially slower decay of $U$ or a more expensive budget by query type, assess the proved tradeoff. Include initialization and inner steps in budget comparisons and use a consistent classification of queries. One baseline algorithm cannot be assembled by taking separate advantages from several known methods.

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
| B1 | Comparison | 0, 5, 10, 15 |
| B2 | Comparison | 0, 5, 10, 15 |
| C | Comparison | 0, 10, 20, 30 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
