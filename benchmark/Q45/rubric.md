# Q45. Unified Accelerated-Gradient Dynamics: Exact Reductions, Lyapunov Theory, and Order-Level Comparisons — Grading rubric

Evaluator-only companion to [problem statement](problem.md).

## 1. Benchmark setting and comparison standard

**Designated reference:** Danqing Zhou, Shiqian Ma, and Junfeng Yang, *UGM: A Unified Framework and New Perspectives for Accelerated Gradient Methods in Smooth and Strongly Convex Optimization*, [arXiv:2608.27368v1](https://arxiv.org/abs/2608.27368v1), Sections 2–3 and Appendix B. Use this version for the designated comparison and reproduction check; the paper's unified iteration is **not** supplied as an input to the research problem.

The task is to discover a low-dimensional, one-fresh-gradient-per-iteration framework for the five **specified update rules**: GD, FGM, TM, SC-OGM, and AOR-HB. The required algebraic reductions for every method **claimed** to be included remain exact, including initial conditions, gradient-evaluation points, and state correspondences. In contrast, **convergence benchmarks are compared at the level of theorem type and asymptotic order**; reproducing the reference's exact Lyapunov coefficients or finite-$\kappa$ contraction constants is not required.

### 1.1 Registered convergence-order targets

| Algorithmic class | Baseline order | Comparison qualification |
|---|---|---|
| GD with step $1/L$ | Geometric factor $1-\Theta(1/\kappa)$ | Interpret for a specified objective/distance/potential quantity; do not substitute a different GD stepsize silently. |
| FGM, TM, SC-OGM, AOR-HB | Accelerated geometric factor $1-\Theta(1/\sqrt\kappa)$ | A valid full-class Lyapunov or primal convergence result of the same order is benchmark-level, even if its leading constant differs. |

Here $\kappa=L/\mu>1$. State the range of $\kappa$ and how the potential bound implies the claimed **observable** convergence guarantee. Distinguish Q-linear contraction of an auxiliary potential, R-linear bounds for $f(x^k)-f_*$ or distances, and spectral rates proved only for quadratic instances. These guarantees need not have the same exact contraction factor. A submission may use its own potential, a different but equivalent state, or a small family of potentials.

When rates are expressed as oracle complexity, accelerated order means $O(\sqrt\kappa\log(C_{\rm init}/\varepsilon))$ gradient evaluations for an appropriately controlled nonnegative observable, with the initialization factor and domain of validity stated; the GD order is $O(\kappa\log(C_{\rm init}/\varepsilon))$. These order-level comparisons do **not** require equality of paper-specific constants or prefactors.

### 1.2 Algorithmic overhead target

For the prescribed constant-parameter methods, the comparison model charges **one new gradient query per iteration**, except for disclosed startup queries; a previous gradient used by AOR-HB can be cached. The reference implementations use a constant number of $n$-vectors and $O(n)$ local vector arithmetic per iteration, apart from the gradient oracle. Report new gradient evaluations, cached values, stored state, and extra operations separately. A new state representation with unchanged costs is a theoretical reformulation, not an automatic runtime saving.

## 2. Eligibility and correctness

Award **10 eligibility point** when a complete, mathematically correct submission meets the following core requirements:

1. It specifies one unified iteration, its parameter domain, initialization, and gradient-evaluation rule; provides **exact reductions for GD plus at least two distinct accelerated methods**, including all claimed observable sequences and startup cases; and discloses any methods not covered.
2. It derives a nonnegative Lyapunov function, or a small shared family, for **at least two accelerated instances**, proves a parameter-dependent one-step inequality under $L$-smoothness and $\mu$-strong convexity, and obtains a valid geometric guarantee with a conversion to a declared observable.
3. It explains the acceleration/stabilization mechanism, identifies the sign and parameter constraints needed in its proof, and states implementable gradient, vector-operation and storage costs.
Compare the submitted guarantees on compatible function classes, observables, initializations, parameter ranges and oracle units when assigning dimension scores.

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0. Required reductions, proofs and mechanism are specified above.

**Pure reproduction is not the same as matching the benchmark.** Merely achieving the same $1-\Theta(1/\sqrt\kappa)$ order, using a known algorithm as an example, or obtaining a different universal constant does **not** by itself establish reproduction. Apply this gate only if the submission's substantive mathematical contribution is fully contained in the designated reference, not merely because its **conclusion order** agrees.

## 3. Strength score: 10 + A + B + C

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Algorithmic coverage, assumptions, and information | 0 Does not cover all five methods; needs a narrower function/initialization class or additional oracle information | 10 Covers all five with exact reductions on comparable admissible initializations and function assumptions, or proves a genuine non-dominating tradeoff | 20 Give initialized exact reductions for a strictly larger comparable family or genuinely weaker conditions/information with previous coverage intact. | 30 Prove the coverage or necessity boundary for the registered family, function class, admissible starts and information at the same guarantee. |
| B | Lyapunov and convergence theory | 0 Does not obtain the accelerated order for claimed accelerated methods on the full specified class, or proves only a narrower metric/class | 10 Establishes valid shared-potential accelerated order $1-\Theta(1/\sqrt\kappa)$ with matching theorem type and observable control; **exact coefficients need not match** | 20 Obtain a stronger order, admissible stability region or observable guarantee for the same class and theorem type without loss. | 30 Attain and prove the applicable limit for the declared observable and theorem type over the allowed first-order framework at the same costs. |
| C | Implementation cost | 0 More oracle calls, memory, or relevant operations for the same covered methods/guarantees without a compensating saving | 10 One fresh gradient per iteration with comparable state and vector-operation orders, or a rigorously demonstrated resource tradeoff | 20 Demonstrate an executable saving in new gradients, vector work or state without a compensating increase, including startup. An exact count matters when the resource model prices it. | 30 Attain the minimum cost or prove an optimal tradeoff among all scored implementation resources for the same initialized coverage and guarantee. |

A comparison in **B** is primarily by **asymptotic dependence** and theorem type. A larger or smaller universal constant by itself is **not** grounds to move a mathematically valid same-order result from parity to the weaker tier, and does not automatically earn 30. To claim a stronger *order*, show it uniformly on a stated common parameter regime; to claim a stronger guarantee of a different kind, prove the logical conversion. Never upgrade a quadratic-only result to the full nonlinear class without proof.

For **A**, a complete core result covering GD plus two accelerated methods is eligible but may receive 0 in the **relative-coverage** dimension if the reference covers all five; this is a strength score, **not** a failure of the problem requirements. For **C**, check actual executable costs; one iteration of two methods with different numbers of new gradient queries is not the same budget. Record proven incomparable results as **I** and assign the parity tier in that dimension.

## 4. Reviewer record

Record: (i) precisely which methods are covered and their exact state transformations; (ii) assumptions and admissible initializations; (iii) Lyapunov function and one-step inequality; (iv) convergence **metric and asymptotic order** plus initial constants as needed for validity; (v) oracle, memory, and arithmetic costs; (vi) common comparison regime and evidence; and (vii) eligibility and the A/B/C scores.

Do not require a specific reference formula or proof architecture. A citation or numerical experiment without a proof of the submitted assertion cannot establish mathematical correctness. When neither result can be judged better after comparison, award 10 for that dimension. Leave only unfinished item reviews pending. Do not count the same claimed gain separately in theory and cost unless both distinct benefits are demonstrated.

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
