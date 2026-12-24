# Q28. High-Probability First-Hit Complexity for Adaptive Stochastic Bregman Iterations — Grading rubric

Evaluator-only companion to [problem statement](problem.md). This task concerns the **unconstrained** stochastic Bregman proximal iteration with adaptive steps, a SARAH/SPIDER-type estimator, and a **random first-hit index**. It is distinct from Q33’s epoch-constrained method and randomized-output guarantee.

## 1. Reference benchmark: theorem type and asymptotic order

**Designated context and reproduction reference:** Junyu Zhang, *Stochastic Bregman Proximal Gradient Method Revisited: Kernel Conditioning and Painless Variance Reduction*, [arXiv:2401.03155v4](https://arxiv.org/abs/2401.03155v4), Section 4.2, Lemmas 4.9–4.10 and Theorem 4.11. This version fixes the comparison context, not a mandatory proof or parameter recipe.

The **benchmark-level targets**, on the stated problem class and relevant parameter regime, are:

1. A first-hit index $(S_\epsilon,K_\epsilon)$ exists on an event of probability at least **$1-q$**, where the failure allocation accounts for the adaptively selected stopping time and all tests before it.
2. At the first hit, the **exact dual** Bregman gradient mapping obeys $\|\mathcal D_{\phi,h}^{\eta}(x)\|^2\le C\epsilon$ for **some universal constant $C$**, i.e., $\|\mathcal D\|^2=O(\epsilon)$. The reference value $C=2.5$ is **optional context**, not a threshold for matching the benchmark.
3. There is a finite high-probability bound on the number of epochs and tests, with component-gradient cost of the **order**

   $$
   N_\nabla=\widetilde O\!\left(\frac{\sqrt n\,L_h(\mathcal X_\epsilon)}{\epsilon}\right),
   $$

   where the geometric localization $\mathcal X_\epsilon$, $L_h(\mathcal X_\epsilon)$ and relevant dependence on $L,L_{\max},\mu,\rho,\delta,\kappa_h^\delta,\Delta_\Psi,q$ are justified. The tilde notation may hide specified logarithmic factors, not an unmentioned extra polynomial in $n$ or $\epsilon^{-1}$.
Use the exact count in §1.2 before simplifying the order. Report $nS_\epsilon$ and all batch differences, retaining ceilings and confidence dependence. Use the displayed short order only on a regime where these terms are proved to be absorbed. Every nonempty execution pays at least $n$ gradients.

**Matching the conclusion and its asymptotic order earns the benchmark-level theory tier.** A different universal constant, confidence allocation, batch-size prefactor, or localization construction is acceptable. The solution must not silently assume globally bounded iterates or a global Hessian bound when the problem did not provide them.

### 1.1 Comparison conventions

- Compare **first-hit** high-probability guarantees only with the same type of result. A bound on the expectation at a uniformly sampled iterate is not automatically equivalent.
- Check the correct **exact dual mapping**, not just the stochastic surrogate; a quantitative conversion is required.
- The stochastic process, sampling with replacement, conditional estimator concentration, and stopping-time measurability must be justified.
- A local Hessian bound may be derived on any convenient compact set containing all objects actually used by the proof (including relevant trial points and segments). The set and its size **need not be identical** to a paper's construction.
- The asymptotic dependence on $\epsilon$ and $n$ and the probability statement are the main complexity benchmarks. A harmless fixed factor in cost or a different numerical constant does not change the order.

### 1.2 Component-gradient accounting

If each sampled gradient difference is implemented by two component-gradient evaluations and no additional cache is used, a first hit at $(S_\epsilon,K_\epsilon)$ incurs

$$
N_\nabla=nS_\epsilon+2(\tau-1)\sum_{s=1}^{S_\epsilon-1}b_s+2K_\epsilon b_{S_\epsilon}.
$$

The sample-pair count $\sum_s(n+\tau b_s)$ has the same typical **order** up to constant factors, but is not the exact query count for this implementation. A different caching/implementation model is allowed if stated and costed. Report any proximal solves, kernel evaluations, vector storage, and full-gradient restarts separately when assessing overhead.

## 2. Eligibility and mathematical correctness

Award the **10-point base** to a mathematically complete submission that respects the stated algorithm and includes either a constructive theorem/proof or a rigorous obstruction/necessity result at the claimed scope.

For a constructive solution, the mandatory elements are: explicit admissible integer $\tau,b_s$ and confidence schedule; proper conditioning of the estimator; descent/path and localization controls; finiteness of first hit on the claimed event; conversion from surrogate to exact dual mapping; and a justified epoch/test/gradient-cost bound. The exact coefficients of any reference theorem are **not mandatory**. If an additional hypothesis is used, disclose it and score its effect on scope.

A rigorous obstruction result must identify a precisely formulated unattainable assertion and prove a counterexample or necessity claim. Unsupported concerns or purely verbal objections are insufficient.

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Matching the reference's **order** or using its stochastic estimator **does not itself constitute reproduction**. Leave an unfinished review pending. After a completed comparison, award 10 in a dimension if the ordering remains undetermined.

## 3. Score: 10 + A + B + C

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Function, component, kernel and information assumptions. Any local curvature bound used in the constructive theorem must hold on every relevant point or segment. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | High-probability finite first hit, squared exact dual mapping, epoch and test bounds and actual gradient budget. Use a simplified order only on ranges where all terms, including each full-gradient restart, are absorbed. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Separate full-gradient restarts, both evaluations of uncached differences, proximal and kernel work, storage and stopping tests in the same run. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

A rigorous counterexample at the stated scope completes the obstruction route. For C, use every comparable cost conclusion that can be verified from the submission and the specified iteration, including costs implied by the schedule and proved necessary work. A separate cost section or a new implementation is unnecessary. Apply the ordinary C tiers to the evidence at the same guarantee and budgets. A bound on one resource alone does not certify an attained optimum for the whole vector. If a completed review finds no comparable cost conclusion, award C=0. If the evidence is still being verified, leave C and the total pending. On the obstruction route, grade the assumption boundary in A and the precise failed guarantee or attainable limit in B on their respective evidence.

Approximation of the exact dual mapping by the stopping surrogate requires proof. The universal stationarity constant may differ from 2.5. The soft order in Section 1 is a reference budget only in its proved parameter regime and does not give an additional optimality tolerance.

## 4. Reviewer checklist

For a constructive submission, record: (i) function/kernel assumptions; (ii) algorithm, parameters, and sampling filtration; (iii) first-hit event and confidence; (iv) estimator bound, path/localization argument, and exact dual-mapping guarantee; (v) the explicit **order** in $n,\epsilon,q$ and local geometry; (vi) component-gradient and other resource accounting; (vii) designated-reference comparison, eligibility, A/B/C scores, and any pending or incomparability flag. For a standalone obstruction, verify the actual claim, assumptions and proof of failure. Record only applicable implementation and cost claims, and apply the stated C rule.

Evaluate mathematical correctness independently, but **do not require exact reproduction** of any paper's numeric constant, potential construction, batch coefficient, or proof layout. The criterion is a valid result of **matching conclusion type and asymptotic strength** on the stated problem class.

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
