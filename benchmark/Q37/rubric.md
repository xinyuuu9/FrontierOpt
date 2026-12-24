# Q37. Strongly Convex Decentralized Stochastic Optimization over Time-Varying Networks — Grading rubric

Sections 1–3 of the [problem statement](problem.md) specify the required result, model, and submission evidence.

Scoring uses the best known reference verified and fixed for this task before release. The fixed scoring baseline is Alghunaim's Theorem 1 in the version linked below. The rubric specifies the comparison metrics, cost accounting, and scope of pure-reproduction checks. [Stochastic Gradient Tracking over Time-Varying Networks: One-Step Lyapunov Analysis, arXiv:2608.16271v1](https://arxiv.org/html/2608.16271v1).

Set $\delta=(1-\lambda^2)/\tau$, $\eta=(1-\lambda)/(2\tau)$, $Q=1+8/\eta^2$, $\kappa=L/\mu$, and $\omega=16\alpha L/\delta$. For $0<\alpha\le\delta/(\sqrt{320}L\sqrt{Q\kappa})$, Theorem 1 gives $V_{k+1}\le qV_k+b$, with $q=1-\mu\alpha/2$ and $b=\alpha^2\sigma^2/N+16\alpha^3LQ\sigma^2/\delta$. Here $V_k=\mathbb E\|\bar x^k-x^\star\|^2+\omega E_k$, $E_k=N^{-1}\mathbb E[\|\widehat x^k\|_{R_k}^2+2\|z^k\|_{R_k}^2]$, $\widehat x^k=x^k-\mathbf 1\otimes\bar x^k$, and $\delta I\preceq R_k\preceq I$. Use the source's centered tracking variable $z^k=(\alpha/\eta)\widetilde y^k$, initialized by $\widetilde y^0=\nabla\mathbf f(\mathbf1\otimes x^\star)$. Then $V_K\le q^K V_0+b(1-q^K)/(1-q)$. The mean node squared error is at most $\max\{1,1/(\omega\delta)\}V_K$, by the centroid–disagreement identity. Compare on the submitted output and metric after conversion.

Updates (7a)–(7b) communicate the pair $(x_j^k-\alpha g_j^k,g_j^k)$ in one slot, or equivalent data, charging two $d$-vectors per active directed edge. With stored preceding sample gradients, initialization costs one call per node and each completed tracking update costs one new call per node. If only the terminal primal point is used, charge the actual update prefix and any query or exchange used to form the output.

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. The maximum score is 100. Pure reproduction applies when all results follow by directly applying, restating, or taking routine consequences of the designated reference and the submission makes no substantive mathematical contribution. A correct and complete submission with a substantive mathematical contribution remains eligible even if its guarantee is weaker.

An eligible submission earns 10 base points. No literature survey is required. Complete but weaker results remain eligible. Neither reaching the baseline nor designing a new algorithm is an eligibility requirement.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Strongly convex objectives, noise, network and initialization coverage and known information at a baseline-level guarantee. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | The quantitative guarantee on network-iterate errors relative to optimal consensus. Admit a one-step, finite-horizon or complexity bound with a justified conversion. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Independent payload, local computation and storage at a baseline-level guarantee, with actual slots, messages, initialization and output formation. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

For B, a valid conversion from a one-step recursion is enough when it gives a bound on errors relative to optimal consensus. Distinguish true message payload from packing several vectors in one slot.

Compare B on the common applicable scope and score coverage changes in A. An improvement or optimality award in A or C must retain a baseline-level guarantee. Normalize actual error scales and align outputs, probability guarantees and cost units; each side may use its own valid tuning. For theoretical orders, retain relevant parameters and logarithms and ignore universal constant factors. Credit the same resource benefit only once across B and C.

A submission may cite the baseline upper guarantee if it meets the mandatory requirements and its applicability is justified. Award 30 in the corresponding dimension for a rigorous proof that the applicable baseline is unimprovable. The proof must cover the complete evaluated dimension and specify the metric, problem and algorithm or protocol classes, parameter range, and constant or logarithmic tolerance. Optional lower bounds enter the relevant dimension, do not replace the mandatory upper guarantees, and earn no separate bonus. An incomplete comparison remains pending.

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
