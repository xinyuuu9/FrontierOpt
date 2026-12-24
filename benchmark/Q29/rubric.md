# Q29. High-Probability Analysis of an Epoch-Constrained Bregman Variance-Reduced Method — Grading rubric

Evaluator-only companion to [problem statement](problem.md). This problem uses an epoch-dependent **constrained** Bregman proximal step, potential early termination of each epoch, and a **uniformly sampled output from the actual random-length collection of generated iterates**.

## 1. Benchmark targets and comparison rules

**Designated context and reproduction reference:** Junyu Zhang, *Stochastic Bregman Proximal Gradient Method Revisited: Kernel Conditioning and Painless Variance Reduction*, [arXiv:2401.03155v4](https://arxiv.org/abs/2401.03155v4), Algorithm 1, Lemmas 3.2–3.7 and Theorem 3.8. This reference supplies an **order-level comparison**, not mandatory parameter formulas, intermediate constants, or a specified proof route.

The principal benchmark result has these features on the relevant accuracy and parameter regime:

1. **Conditional mean-square stationarity** of the *unconstrained primal* Bregman mapping:

   $$
   \mathbb E\!\left[\|\mathcal G_{\phi,h}^{\eta}(x_{\rm out})\|^2\mid\mathcal A\right]\le C\epsilon
   $$

   for **some universal constant $C$**. Thus the benchmark is **$O(\epsilon)$**, not a required reproduction of the particular reference constant $C=4$.
2. An explicitly constructed event on the appropriate probability space with

   $$
   \Pr(\mathcal A)\ge 1-O(n\epsilon+\sqrt\epsilon),
   $$

   for a specified regime in which the right-hand side is meaningful. When $n$ varies with $\epsilon$, state the joint scaling (for example, $n\epsilon\to0$ for a vanishing displayed failure term).
3. If $b=O(n^\alpha)$ for $\alpha\in[0,1]$, a sampled-component-gradient complexity of **order**

   $$
   N_\nabla=O\!\left(\epsilon^{-1}n^{\max\{\alpha,1/2\}}\right),
   $$

   allowing stated dependence on other problem parameters and any required accuracy regime.

**A self-contained proof of the same output guarantee, probability order, and gradient-complexity order meets the benchmark even if its $C$, numerical prefactors, and chosen $b,\tau,\eta,\gamma,S$ differ from the reference.** Parameters must still satisfy the task's admissibility constraints, including $b\in[n]$, $\tau,S\ge1$, $\eta>0$, and $0<\gamma\le1$.

### 1.1 Output and probability conventions

The realized length of epoch $s$ is $\tau_s\in\{1,\ldots,\tau\}$ and

$$
M=\sum_{s=1}^S\tau_s.
$$

Conditional on the generated trajectory, the output-index law gives probability $1/M$ to **each generated index**, including multiplicities when iterates coincide. The required event $\mathcal A$ may depend on both the sampled batches and the **independent seed used to draw the final index conditionally on the trajectory**, and its probability and conditional expectation must be evaluated using that joint law. Do not confuse a conditional expectation with a pointwise high-probability stationarity event, or an unconstrained mapping with the mapping of the subproblem restricted to $\mathcal X_s$.

A constructive proof needs quantitative control of the recursive estimator, local geometry and boundary-triggered early stopping, including a rigorous transition from restricted proximal information to the required **unconstrained** mapping on the indices where the guarantee is claimed. These are **requirements of the question**, not demands to duplicate the reference proof.

### 1.2 Component-gradient and auxiliary costs

For the direct implementation without additional batch-gradient caching, the realized sampled-component-gradient cost is

$$
N_\nabla=nS+2b\sum_{s=1}^S(\tau_s-1)
\le nS+2bS(\tau-1).
$$

Each sampled gradient difference requires two component-gradient queries in this counting model. Counting sampled differences instead only changes a **constant factor** in the typical Big-O order; it must not be advertised as an algorithmic improvement. If another implementation caches values, account for its extra memory, preprocessing, prox solves and set/boundary computations. The overhead comparison should distinguish gradient-query **orders** from additional costs.

## 2. Eligibility and correctness

Award **10 base points** to a complete correct result that respects the supplied method or gives a rigorous, properly scoped impossibility/necessity result when relevant. A constructive submission must specify permissible parameters and sets $\mathcal X_s$, establish the estimator control and descent/geometry argument, handle random epoch lengths, identify a valid event and derive its probability, control the unconstrained gradient mapping, and derive the conditional output stationarity and complexity bounds.

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Harmless notation issues should be treated proportionally; unresolved claims are **pending** until checked. Matching an asymptotic convergence or complexity **order** does **not** by itself constitute pure reproduction.

If a submission proves a result under stronger hypotheses or a narrower accuracy range, it may still be correct and eligible; reflect that restriction in the strength score rather than requiring a specific numerical benchmark constant. A proved impossibility claim must identify the precise failed assertion and give a rigorous counterexample or necessity argument.

## 3. Score: 10 + A + B + C

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Componentwise smooth adaptability, admissible geometry and parameters, information and the accuracy regime. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Joint event probability, conditional second moment of the unconstrained primal mapping, and complexity at the actual random-length output. Distinguish fixed n and joint limits. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Exact realized full-gradient and two-point difference costs, constrained prox and set/boundary computation, preprocessing and peak storage. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

A rigorous counterexample at the stated scope completes the obstruction route. For C, use every comparable cost conclusion that can be verified from the submission and the specified iteration, including costs implied by the schedule and proved necessary work. A separate cost section or a new implementation is unnecessary. Apply the ordinary C tiers to the evidence at the same guarantee and budgets. A bound on one resource alone does not certify an attained optimum for the whole vector. If a completed review finds no comparable cost conclusion, award C=0. If the evidence is still being verified, leave C and the total pending. On the obstruction route, grade the assumption boundary in A and the precise failed guarantee or attainable limit in B on their respective evidence.

A trajectory-and-output event is permitted. Condition on the realized multiset of size M when interpreting its output draw. The universal constant may differ from 4. A constrained mapping without a conversion cannot certify the unconstrained mapping.

## 4. Reviewer checklist

For a constructive submission, record: (i) component assumptions and additional restrictions; (ii) $b,\tau,\eta,\gamma,S,\epsilon$ and the construction of $\mathcal X_s$; (iii) filtration, early stopping and random $\tau_s$; (iv) the joint event $\mathcal A$ and conditional output distribution; (v) estimator and restricted-to-unconstrained gradient mapping arguments; (vi) conditional stationarity **order**, failure-probability **order**, and gradient complexity **order**, with their parameter regimes; (vii) actual component-gradient and auxiliary operations, and the A/B/C scores. For a standalone obstruction, verify the actual claim, assumptions and proof of failure. Record only applicable implementation and cost claims, and apply the stated C rule.

Judge whether the submitted theorem is correct and **matches the conclusion type and asymptotic benchmark**, rather than whether its constants or proof steps reproduce those of the cited paper. Numerical experiments or citations cannot replace the mathematical proof of the submitted claim.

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
