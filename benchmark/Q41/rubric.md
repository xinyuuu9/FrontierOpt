# Q41. Resilient decentralized stochastic proximal optimization — Grading rubric

## Eligibility and total

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Require both self-contained finite-time bounds for the iteration in the problem, including the vanishing-error conclusion for the Byzantine-free diminishing-stepsize run. Each proof must cover all instances, initial states, selections and strategies in the stated model over its declared stepsize range. A valid smaller stepsize range or weaker numerical bound can earn credit. A proof confined to a static network, Byzantine-free messages in both runs, or zero sketch-memory error at initialization omits mandatory cases. A harmless notation error with a unique correction does not trigger this rule.

**Pure reproduction gives 0 for the entire submission.** Check only against Hu et al., arXiv:2607.10791v1, Algorithm 2, Theorem 2, Corollary 1 and their supporting analysis. Identify the substantive results covered by the reference. Using the specified iteration, obtaining the same asymptotic orders, or scoring at baseline strength does not establish pure reproduction. A substantive treatment of the corrected model can qualify at baseline strength. [Designated v1 full text](https://arxiv.org/html/2607.10791v1#S4)

After confirmed eligibility, all regular items at parity give 40 overall without any independent award. Record equivalence, a proved tradeoff or an undetermined ordering after completed review separately. While verification is incomplete, retain the supported item decisions and leave the affected item and total pending.

## Fixed comparison basis

Use the general-metric constant-step and Euclidean diminishing-step results represented by v1 Theorem 2 and Corollary 1. The benchmark-specific normalization below is fixed by the September 12 standalone problem revision. In particular, the oracle sketches $W_i^{-1}\nabla f_i$, the step uses the dual metric on the penalty, the energy includes the sketch **memory** error, and reliable edge activation is independent of the past. Use the following targets throughout this benchmark version. They follow from the revision’s assumptions and are verified below. Raw v1 coefficients or a statement about squared distance without the memory term do not by themselves certify these bounds. [Theorem 2 and Corollary 1 in the original version](https://arxiv.org/html/2607.10791v1#S4.SS2)

For the problem's $A_{\mathcal R},A_{\mathcal B}$, define
$$
a(c)=\min\left\{\frac{1/L-c}{4\nu},
\frac{c\rho}{\gamma c+4(\nu-1)}\right\},\qquad
G=16A_{\mathcal R}+4A_{\mathcal B},\qquad H=A_{\mathcal B}/\gamma.
$$

- **Constant step.** For every $0<c<1/L$ and $0<\alpha\le a(c)$, write $r=1-\gamma\alpha$. At all $k\ge0$ the target is
  $$
  \mathbb E U_k\le r^k U_0+(1-r^k)(G\alpha+H)/\gamma.
  $$
  The reliable-edge contribution to the steady-state bound is proportional to $\alpha$. The Byzantine contribution includes a term independent of $\alpha$.
- **Diminishing step.** For $W_i=I_n$, the same range of $c$, $\beta>1/\gamma$, and $\xi\ge\beta/a(c)$, let $\alpha_k=\beta/(\xi+k)$ and form $U_0$ with $\alpha_0=\beta/\xi$. The target at every $k\ge0$ is
  $$
  \mathbb E U_k\le \frac{X}{\xi+k}+\frac{H}{\gamma},\qquad
  X=\max\left\{0,\ \xi(U_0-H/\gamma),\ \frac{\beta^2G}{\gamma\beta-1}\right\}.
  $$
  The persistent term is $A_{\mathcal B}/\gamma^2$. It is zero if every reliable agent has zero Byzantine candidate degree, in particular when $\mathcal B=\varnothing$.

### Evidence for a proof

Accept any valid argument. The identities below give evaluators one way to check the constants, particularly when Byzantine messages depend on the current sketches. Write $v^\star=\operatorname{col}_i v_i(\tilde x^\star)$, $d=\operatorname{col}_iv_i(x_{i,k})-v^\star$, and $\mathbb E_k$ for expectation conditional on the past before the current draws. The projector identity and sketch moments give
$$
\mathbb E_k\|e_{k+1}\|_W^2\le(1-\rho)\|e_k\|_W^2+\|d\|_W^2,\qquad
\mathbb E_k\|g_k-v^\star\|_W^2\le2(\nu-1)\|e_k\|_W^2+2\nu\|d\|_W^2.
$$
Here $g_k$ stacks the local estimators. At $x^\star$, optimality of $J_\phi$ supplies fixed reliable edge subgradients and local regularizer subgradients. Independence of current edge activations and oddness of $q$ make the conditional mean reliable penalty at $x_k$ a subgradient of the same expected convex edge penalty. Its inner product difference against the optimal certificate is nonnegative in the descent argument. The instantaneous reliable difference has squared dual norm at most $4A_{\mathcal R}$; the Byzantine contribution has squared dual norm at most $A_{\mathcal B}$ for every realized message. This last estimate is pathwise.

Weighted strong convexity and gradient cocoercivity bound twice the gradient inner product below by $\mu\|x_k-x^\star\|_W^2+\|d\|_W^2/L$. Weighted proximal nonexpansiveness and Young's inequality then yield the common recursion
$$
\mathbb E_k U_{k+1}\le (1-\gamma\alpha_k)U_k+G\alpha_k^2+H\alpha_k
$$
when $\alpha_{k+1}\le\alpha_k\le a(c)$. The range absorbs the two coefficients $4\nu\alpha_k+c-1/L$ and $[\gamma c+4(\nu-1)]\alpha_k-c\rho$. Summing the recursion proves the geometric form. For reciprocal steps, $X\ge\xi(U_0-H/\gamma)$ establishes the initial bound, and $(\gamma\beta-1)X\ge\beta^2G$ closes induction. Award credit for direct proofs as well.

## Dimension scores

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Admissible problem, sketch, network, initialization and attack scope at the compared pair of guarantees. A stepsize-range change alone belongs to the corresponding bound. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | The general-metric constant-step range and complete explicit finite-time energy envelope, with initial memory, transient and reliable and Byzantine degree dependence. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | The fresh Euclidean diminishing-step range and complete explicit envelope, including the initial energy, transient, floor and decay without Byzantine nodes. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |

Compare at the same $k$ or the same target expected energy using compatible parameter choices within each run. Preserve initialization and dependence on curvature, sketches, degrees, penalty and metric. Quantitative comparisons use the displayed constants; a change of notation, or hiding constants or logarithms in order notation, is insufficient for an improvement. A comparison certified only up to a constant or a logarithm cannot establish sharpness of a displayed coefficient. A legitimate subclass may witness a worst-case lower bound for the fixed algorithm when the quantifiers and parameter scaling match. Failure after deleting one hypothesis does not exclude every weaker substitute. Credit a strict improvement or an attained optimum only in its own dimension, at its respective tier. No separate communication-cost, literature-review, lower-bound, or algorithm-design deliverable is required.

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
