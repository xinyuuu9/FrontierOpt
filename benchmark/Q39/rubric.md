# Q39. Outer Complexity of Adaptive Augmented Lagrangian Methods — Grading rubric

Corresponding [problem statement](problem.md).

## Fixed comparison and reproduction source

The baseline is Algorithm 1 of Liu and O'Neill, *An Adaptive Augmented Lagrangian Method for Deterministic and Stochastic Nonconvex Optimization*, **arXiv:2608.27676v1**, with the residual in (4), Lemmas 5.1–5.2, and Theorem 5.3. This version is the sole designated reproduction source. Use the outer oracle contract for this task. The overall complexity of any particular inner solver is a separate result. [Paper](https://arxiv.org/html/2608.27676v1#S5.SS1)

### Conditions and termination bound

The source states Assumptions 1 and 2. For its outer argument the needed parts of Assumption 1 are uniform bounds $\lambda_f,\lambda_J$ on the norms of $\nabla f,J$ at accepted points. The argument is conditional on certified inner returns. The regularity inequality at each such point $z=x_{k+1}$ is

$$
\nu\|c(z)\|\le
\operatorname{dist}\big(-J(z)^\top c(z),\ \beta_k^{-1}\partial g(z)\big),
\qquad \nu>0.
$$

The inner stationarity tolerance is $\eta_k=\min\{\eta'_k,1/\beta_k\}$. Let $N_\varepsilon\ge1$ satisfy $\eta_k\le\varepsilon/2$ for all $k\ge N_\varepsilon$. On a nonterminal step the method clips the full dual trial $\widehat y_{k+1}=y_k+\beta_k c(x_{k+1})$ to the box $[-y_{\max},y_{\max}]^m$. It retains $\beta_k$ if the residual norm contracts by factor $\tau\in(0,1)$, and otherwise multiplies it by $\gamma>1$. The returned pair uses $\widehat y_{k+1}$ before clipping. The inner certificate gives an upper bound on the stationarity part of $\mathcal R(x_{k+1},\widehat y_{k+1})$.

Use the following finite count, with the failed contraction attempts and final solve included. Write $Y=\max\{\|y_1\|,\sqrt m\,y_{\max}\}$, $q=(\lambda_f+\lambda_JY+\beta_1^{-1})/\nu$, and $C_c=\max\{\|c(x_1)\|,q/\beta_1\}$. By regularity and the inner certificate, $\|c(x_{k+1})\|\le q/\beta_k\le C_c$, and $\|\widehat y_{k+1}\|\le Y+q$. The sufficient penalty from Lemma 5.2 is

$$
b_\varepsilon=
\frac{\nu+\lambda_f+\lambda_JY+
\sqrt{(\nu+\lambda_f+\lambda_JY)^2+4\nu\varepsilon}}
{2\nu\varepsilon}.
$$

At $\beta_k\ge b_\varepsilon$, the residual certificate is at most
$1/\beta_k+(\lambda_f+\lambda_JY+1/\beta_k)/(\nu\beta_k)\le\varepsilon$.
Define

$$
\begin{aligned}
a_\varepsilon &=
\max\left\{1,N_\varepsilon,
\left\lceil\frac{\log(2C_c/\varepsilon)}{|\log\tau|}\right\rceil\right\},\\
P_\varepsilon &=
\max\left\{0,\left\lceil
\frac{\log(b_\varepsilon/\beta_1)}{\log\gamma}\right\rceil\right\}.
\end{aligned}
$$

At any penalty level below $b_\varepsilon$, $a_\varepsilon$ successful consecutive contractions suffice because the initial residual is at most $C_c$ and the last tolerance is at most $\varepsilon/2$. An earlier failure either terminates or moves to the next penalty level. There are at most $P_\varepsilon$ such levels, followed by at most one solve at or above the sufficient penalty. The fixed envelope is therefore

$$
T_{\rm out}\le a_\varepsilon P_\varepsilon+1,\qquad
\max_k\beta_k\le\beta_1\gamma^{P_\varepsilon}.
$$

This covers the case $\beta_1\ge b_\varepsilon$ and corrects the counting convention in the product printed in Theorem 5.3. For fixed problem and update parameters and $N_\varepsilon=O(1+\log(1/\varepsilon))$, the worst-case outer count is $O((1+\log(1/\varepsilon))^2)$. A contracting run can finish without reaching $b_\varepsilon$. Keep $N_\varepsilon$ and the penalty factors when comparing nonstandard schedules.

### Outer costs

One certified inner invocation is charged per attempt. The outer method can use the certified upper bound for the stationarity test. It needs a constraint evaluation at each accepted candidate and initially at $x_1$ unless the corresponding residual is already available under the same solver interface. Record any independent verification of the first-order certificate separately. With the certificate supplied, the outer update uses $O(n+m)$ working words for iterates and residuals, and $O(m)$ auxiliary work per iteration for norms, the multiplier update and box projection. No inner work or exact distance-to-subdifferential oracle is included in these counts.

## Eligibility and scoring

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Identify the designated reference claims covering the submitted results before declaring reproduction. Sharing its update or order alone is insufficient. A complete, correct, eligible submission earns **10 base points**. A valid weaker theorem is scored for strength. An end-to-end inner complexity result is optional.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Regularity, initialization, known constants and the certified subproblem interface required for the conditional outer guarantee. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Worst-case outer invocations including retries and termination, peak penalty and requested inner tolerances for the actual returned pair. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Independent verification, constraint calls, multiplier safeguards, arithmetic and storage outside the certified solver. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

- **Assumptions.** Compare uniform regularity, gradient and Jacobian bounds on relevant points, initialization, and the certified solver and information required. The source's global smoothness and lower bounds do not enter the conditional outer count. A weaker regularity condition must still justify the claimed bound over its declared trajectories.
- **Bounds.** Compare $T_{\rm out}$, peak penalty, and requested tolerances on the common class. Include startup, failed contraction attempts, and the terminating solve. A run that is faster only with stricter inner certificates, much larger penalties, or a premise guaranteeing the favorable branch needs a matched comparison or a proved tradeoff. Require the stated sum residual for the actual output multiplier.
- **Cost.** Compare per-attempt and cumulative work outside the certified solver at compatible tolerances and accuracy. Charge verification, residual queries, clipping or replacement safeguards, and setup. Attribute reductions that come solely from fewer attempts to Bounds.

Award the highest tier first when its criterion is established. Compare on the common admissible setting and score additional restrictions under Assumptions. A strict improvement requires a gain without an offsetting loss in that dimension over the comparison range. Keep the parameter and logarithmic dependence up to universal constants, with exact invocation and evaluation counts when claimed. A top-tier necessity or optimality proof must cover the evaluated dimension in the declared problem and adaptive-method class and identify the metric, parameter range, and matching tolerance. The bound for one fixed penalty rule alone is insufficient.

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
