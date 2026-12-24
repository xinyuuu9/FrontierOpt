# Q06. Stationarity and Resource Bounds for Nested Objectives on a Network — Grading rubric

**Self-contained submission requirement.** For each external result used in the submission, state its assumptions, conclusion and applicability. A material misapplication is a correctness error when it supports a submitted claim.

The task and its mandatory deliverables are in the [problem statement](problem.md).

## Reference Paper

[*Fully First-Order Methods for Decentralized Bilevel Optimization*, arXiv:2410.19319v2](https://arxiv.org/abs/2410.19319v2).

Use the reported guarantees of Theorem 4.1 and Corollary 4.2 for U and the resource costs supported on a common comparison domain for C. Definition 1 specifies the stationarity criterion, and Algorithms 1–2 describe DSGDA-GT. This version is the sole designated reproduction reference. [Frozen TeX](sources.toml)

### Algorithm-Specific Conditions

In addition to the population, stochastic-oracle, and network assumptions stated in the task profile, the reference analysis uses:

- **Estimator moment control (Assumption 4):**

  $$
  \mathbb E[\|\bar\delta_{s+1}\|^2\mid\mathcal F_s]\le c_\delta\alpha^2,
  $$

  where $\bar\delta$ is the averaged stochastic upper-level direction in Algorithm 1, $\alpha$ is its penalty parameter, and $c_\delta$ is independent of $\alpha$.
- **Warm-start accuracy (equation (10)):** with

  $$
  y_\alpha^\star(x)=\operatorname*{arg\,min}_y\{f(x,y)+\alpha g(x,y)\},
  $$

  the initial averages satisfy

  $$
  \max\!\left\{
  \|\bar y_0-y_\alpha^\star(x_0)\|^2,
  \|\bar z_0-y^\star(x_0)\|^2
  \right\}=O(\alpha^{-1}).
  $$

  The first-order queries and communication required to obtain this initialization must be included in comparisons.

Explicit estimator-moment and warm-start conditions comparable in strength to these receive **A = 10** under ordinary assumption comparison. Their exact form and all parameter dependence must be stated for the submitted method. **A net relaxation of the allowed assumption package earns additional credit**, while retaining effective complexity guarantees.

### Baseline Guarantee and Output

For $T=1$, $S\ge n^{4/3}$, and the stated parameter choices, Theorem 4.1 reports

$$
\min_{0\le s<S}\mathbb E\|\nabla\Phi(\bar x_s)\|
\le O\!\left(\frac{(1-\rho^2)^{-1/2}}{(nS)^{1/7}}\right).
$$

Corollary 4.2 reports per-agent oracle complexity $O(n^{-1}\epsilon^{-7})$ for this expected-norm criterion, with the network and other problem constants fixed in the theorem's admissible regime.

Eligibility requires the submitted algorithm to attain the squared-norm target at its specified output. The displayed minimum of expected norms alone gives neither a selection rule nor a squared-norm bound for that output. For U, state the common output and stationarity criterion, and justify any conversion. Compare the bounds only over their shared assumptions, network and horizon regime, with initialization and full parameter dependence. A shared accuracy exponent alone does not establish equivalence.

### Baseline Resource Accounting

Compare per-agent and total queries, communication rounds and payload, auxiliary computation and peak live words in actual units. Charge setup, warm starts and output selection. A verified independent fixed- or growing-factor saving in a full-run resource earns 20 if no other scored resource worsens. A saving confined to a negligible subroutine that leaves the scored totals unchanged earns 10. An unspecified constant in an asymptotic bound cannot establish a numerical saving.

**Reviewer note on the reference proof.** Algorithm 2 computes through $h_T$ at the previous inner point and returns $h_{T+1}$. The Appendix B estimate labelled “ineq: U1” uses a gradient at the new inner point. Carrying $h_T$ can violate that estimate even for a noiseless two-node problem. The stronger average squared-gradient bound derived in Appendix D and an exact cost inferred from the loop body are therefore excluded as automatic scoring benchmarks. Examine this step only if a submitted claim relies on it. In that case check the gradient actually carried and the estimate used. If the proof bounds initial local gradient moments, check those moments under its stated assumptions. Average warm-start accuracy alone does not bound them.

## Allowed Assumptions and Scope

The following modest regularity conditions illustrate the allowed regularity level; they are alternatives, not a required checklist. Other additions must be justified and comparable in strength. Merely stating an added assumption does not make it eligible for this allowance.

- **Same-sample mean-square regularity**, in addition to unbiasedness and bounded variance: for $Q_i\in\{F_i,G_i\}$ and $q_i=\mathbb E Q_i$,

  $$
  \mathbb E\left\|[\nabla Q_i(w;\omega)-\nabla Q_i(w';\omega)]-[\nabla q_i(w)-\nabla q_i(w')]\right\|^2
  \le L_{Q,\mathrm{ms}}^2\|w-w'\|^2.
  $$

- **Bounded solution maps or initialization budgets**, for example $\sup_x\|y^\star(x)\|\le Z$. Numerical regularity, moment, and boundedness constants must be independent of target accuracy.
- **Alternative population regularity:** Lipschitz $g_{yy}$ and $g_{xy}$ blocks and smooth first derivatives of $f$ may replace the profile's full Hessian-Lipschitz assumptions. A fixed $\operatorname{Lip}(\nabla^2 f_i)$ bound need not be retained if the declared upper-bound function class does not require it.

**Scope is assessed separately:** a synchronous one-call/one-mixing round model, a closed public-coordinate zero-respecting algorithm class, or a specified network family such as layered paths may define the scope of a matched theorem. Public network spectra and exact real arithmetic are allowed when stated. Scope restrictions must leave a nontrivial problem and algorithm class; they do not authorize arbitrary stronger function or oracle assumptions. Charge all actual queries and communication.

The upper-bound class must allow nonconvex outer objectives. An upper guarantee restricted to strongly convex outer objectives gives a total score of 0. Within such a class a substantially stronger regularity assumption, such as an outer PL inequality, ordinarily earns **A = 0**. A full necessity certificate may meet the highest-tier criterion after eligibility is established. A strongly convex hard-instance subclass may support an applicable lower bound. Assumptions supplying unknown exact solutions or stronger-than-first-order oracles cannot substitute for solving the stated task.

## Eligibility and Correctness

A confirmed substantive mathematical error, violation of the mandatory setting, missing mandatory content, or pure reproduction of the designated reference yields a **total score of 0**. Ignore unambiguous harmless typos.

**Errors in comparisons.** Check the statement about the other method with the variants, conditions and cost units actually claimed. A confirmed substantive error in any comparison gives a total of 0. Verify the submitted squared-gradient upper bound, applicable lower bound, their quantified gap and resource counts using their own proofs.

Eligibility requires a complete algorithm with initialization, parameter choices and assumptions; a proved finite-time upper bound satisfying the profile's output and stationarity requirement; a proved lower bound applicable to that declared setting; and the required gap and resource accounting. Confirmed missing or unsupported upper bounds and missing or inapplicable lower bounds fail eligibility. Complete results with weaker or equal upper bounds remain eligible, as do applicable but loose lower bounds. For lower-bound admission, require at least one substantive bound and quantified gap on a listed principal resource.

**Pure reproduction:** record which results in the designated v2 cover all of the submission's substantive mathematical results before assigning zero. Reusing an algorithm or an auxiliary result, matching a complexity order, or failing to surpass the baseline alone does not establish reproduction. Do not impose a literature search or an all-literature novelty test.

## Scoring

For an eligible submission the comparison subtotal is **10 + A + U + C**, equal to 40 when all three comparison items are neutral. Add the mandatory lower-bound item L once. The total is at most 100. On A, U and C, an uncompensated loss earns 0, and equivalence, a proved tradeoff without dominance or an undetermined ordering after completed comparison earns 10.

| Item | Scores after eligibility |
| --- | --- |
| A. Assumptions | **15** — Strictly relax a condition of the task while retaining its nonvacuous nonconvex outer guarantee, with no offsetting oracle, initialization or class restriction. **20** — Prove sufficiency and the necessary limit of the evaluated assumptions at that guarantee and budget. |
| U. Upper bound | **15** — After a valid output and stationarity conversion, prove a strictly lower complexity without offset, or a strictly stronger selectable-output moment guarantee at equal costs and remaining dependencies. **20** — Certify the attainable upper-bound limit over the full evaluated task class at its specified squared-gradient output, including all resource dependencies. |
| L. Mandatory lower bound | Award 10 for an eligible lower-bound result when at least one principal resource has a substantive applicable lower bound and quantified gap, and matching of the entire set has not been established. Award 20 only when maximum local gradient queries at any node, total network gradient queries and actual communication rounds all match the same attainable upper configuration within explicitly stated logarithmic factors in the same nontrivial upper-bound setting. |
| C. Implementation overhead | **20** — Show a verified independent saving in an actual full-run resource, including setup, inner work and output costs, without an offset. A proved fixed-factor saving qualifies. **30** — Certify the achievable frontier of the entire vector in the same actual units at matched guarantees and remaining budgets. |

For eligibility, establish an applicable substantive lower bound and quantify its gap on at least one of maximum local gradient queries at any node, total network gradient queries, or actual communication rounds. Use a nontrivial setting of the submitted upper bound, the same output, classes and budgets. Report the other upper bounds and unresolved gaps. For L=20 cover all three in a single attainable configuration up to explicitly stated logarithmic factors. A joint proof may cover several resources if its implications are justified. Treat genuinely zero costs directly. A missing mandatory bound or gap, once confirmed, fails eligibility. L is independent of U. A legal hard-instance subclass may support necessity. The setting must retain a substantive task as accuracy or scale varies. Use a joint proof for several resources only when it establishes each claimed comparison. Evaluate structurally zero costs directly.

The maximum total is **100**. Under C, an established cost increase without a compensating reduction scores 0, whether the increase is by a constant factor or in asymptotic order.

Check full-item optimality first, including an attained limit that ties the fixed baseline. An existing theorem may supply necessity if its hypotheses, model, output, resource budgets and parameter range apply to the submitted result. Retain every parameter-dependent logarithm unless this item expressly allows a gap. For jointly scored costs, full credit requires one attainable cost vector and proof that every admissible method lowering a scored cost must increase at least one other component at the same guarantee and budgets. A tradeoff shown only against the baseline earns the neutral score.

For A, cite the particular condition in the task profile or in **Allowed Assumptions and Scope** and the corresponding hypothesis of the submitted theorem. A = 15 by relaxation requires a strictly larger admissible class at the retained guarantee, accounting for new function, oracle, initialization and scope restrictions. For example, replacing per-agent strong convexity of the lower objectives by strong convexity of their average can qualify if the proof covers the original class and additional instances under otherwise comparable conditions. The full necessity route to A = 20 is assessed separately.

Dropping DSGDA-GT's estimator moment bound or accuracy-dependent warm start alone shows a difference from that implementation. If the remaining assumptions are at the level allowed by the task, award A = 10 and identify that comparison in the review. Assess U and C against the fixed reference and L against the submission's declared upper-bound setting.

## Comparison and Accounting Rules

- Compare stationarity criteria, function and algorithm classes, oracle access, network models, parameter regimes, and cost conventions consistently. Report full dependence on accuracy, agent count, network connectivity, condition numbers, noise, dimension, and initialization.
- Assess $L$ against the answer's **declared upper-bound setting**, including its function assumptions, oracle, algorithm class, network family, communication model, and stationarity criterion. The lower bound need not retain every starting condition in the profile. Explicitly restricted settings are eligible for a match when both bounds use that setting. A hard-instance subclass within the declared upper-bound function class is valid. A lower bound for a larger algorithm class or stronger oracle may transfer; a weaker oracle, narrower algorithm class, or hard instances outside that declared class require a valid reduction. Compare the full proved parameter dependence. A gap of at most logarithmic factors is required for **L = 20**, not for eligibility. **L = 20 does not automatically imply U = 20**; U is assessed independently against the fixed reference.
- One gradient evaluation of one local function at one state using one sample counts as one query. Count evaluations at different states separately, even with the same sample. Justify reuse of a stored value at the same state under the stated sampling law. Include initialization, batching, inner solves, repeated mixing, restarts, and preprocessing. Distinguish total and per-agent costs. Final averaging for the convergence metric incurs no aggregation charge.
- Compare the reference minimum of expected gradient norms with the submitted expected squared norm at a specified output. For an independent uniform index $I$, $\min_s\mathbb E\|g_s\|\le\mathbb E\|g_I\|\le\sqrt{\mathbb E\|g_I\|^2}$. Justify other output conversions. At equal cost the selectable second-moment guarantee counts as strict only if it implies the reference guarantee and the reverse implication fails under the common assumptions and budgets. Satisfying the mandatory output condition or sharing an accuracy exponent alone establishes no strict gain. Use Theorem 4.1 / Corollary 4.2 in its original regime. Appendix D supplies no automatic reference for this comparison. Charge a rate-driven decrease only once across U and C.

For A, U and C, an ordinary completed comparison that establishes equivalence, establishes a tradeoff without overall dominance, or leaves the ordering undetermined earns 10 points. Record which case applies. Apply the stated gap tiers to L. An incomplete review leaves the affected item and total pending.

Record the eligibility and correctness decision, reproduction evidence, reference results and comparison domain, the four strength scores, the total or pending status, and supporting reasons.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A | Comparison | 0, 10, 15, 20 |
| U | Comparison | 0, 10, 15, 20 |
| L | Independent award | 10, 20 |
| C | Comparison | 0, 10, 20, 30 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
