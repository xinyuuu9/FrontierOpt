# Q27. Convergence of an Accelerated Proximal Iteration — Grading rubric

## Eligibility and reproduction

Require a specified history-based acceleration rule and a proof in both curvature regimes of the public global last-accepted-iterate acceleration target, with explicit iterations to accuracy and all oracle, proximal and value calls, including failed trials. Cover arbitrary $x_0$, proper closed convex $g$, and the stated adaptive initialization and termination conditions. Apply the six existing strength items after this gate. For a worst-case error bound $B_k$, the acceleration target means $kB_k\to0$ at fixed curvature data and $R$. Accept any proved sufficient initialization condition for the claimed $L_0$-independent coefficient.

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. A uniquely correctable typographical slip that preserves the argument is harmless.

**Pure reproduction gives 0 in total, separately from strength scoring.** The designated set consists of Beck and Teboulle, *A Fast Iterative Shrinkage-Thresholding Algorithm for Linear Inverse Problems*, SIAM Journal on Imaging Sciences 2 (2009), 183–202, notably Sections 2–4 and Theorem 4.4. Identify the substantive claims and show which conclusions of that paper cover them, including direct algebraic conversions. Restating the theorem's proof or solving its error bound for $k$ is a reproduction when these exhaust the results. A material correction, extension or tightness result with a proof must be assessed on its merits. Using the reference update, attaining its rate or matching its strength score does not by itself establish reproduction. [Publication](https://doi.org/10.1137/080716542) · [Authors’ copy](https://www.tau.ac.il/~becka/FISTA.pdf)

## Reference guarantees and conversions

Write $R=\|x_0-x^\star\|_2$. The reference proof gives $F(x_k)-F^\star\le L_k R^2/(2t_k^2)$ and $t_k\ge(k+1)/2$. Both facts are already available in the proof of Theorem 4.4. Its fixed-curvature formula with $L=L_f$ extends directly to a supplied upper bound $L\ge L_f$ by quadratic majorization. The task includes extended-real $g$ in its comparison class. The proximal minimizer exists and lies in $\operatorname{dom}g$; a subgradient at that minimizer suffices in the three-point inequality. An argument depending on $F(x_0)<\infty$ needs a separate justification at the first step.

For the frozen comparator initialize $y_1=x_0$, $t_1=1$, and set $t_{k+1}=(1+\sqrt{1+4t_k^2})/2$ and $y_{k+1}=x_k+[(t_k-1)/t_{k+1}](x_k-x_{k-1})$. Judge other extrapolations with the same accepted-point metric and curvature regimes.

| Quantity | Fixed rule | Adaptive rule |
|---|---|---|
| Standard parameter range | $L\ge L_f$ | $\eta>1$, $0<L_0\le L_f$ suffices for the published coefficient. The same coefficient is valid through $L_0\le\eta L_f$. |
| Explicit residual comparator | $2LR^2/(k+1)^2$ | $2\eta L_fR^2/(k+1)^2$ on the indicated range. For arbitrary $L_0>0$ a valid coefficient uses $\max\{L_0,\eta L_f\}$ in place of $\eta L_f$. |
| Sufficient accepted iterations | $K(L)$ | $K(\eta L_f)$ on the indicated range, or $K(\max\{L_0,\eta L_f\})$ in general. |

Here $K(C)=\max\{1,\lceil R\sqrt{2C/\varepsilon}\rceil-1\}$ for $\varepsilon>0$. Accept equivalent rounding or a justified conservative count. If $R=0$, the bounds apply from the first accepted step. The stronger direct estimates using $t_k$ and the geometric grid below are part of the comparison evidence.

For the line search, majorization guarantees acceptance whenever the trial curvature reaches $L_f$. The search starts each round at the preceding accepted curvature. With
$$
m=\max\{0,\lceil\log_\eta(L_f/L_0)\rceil\},\qquad H=L_0\eta^m,
$$
the grid point $H$ suffices globally. Hence $L_k\le H$, $\sum_{j=1}^k i_j\le m$, and the number of tested curvatures is $T_k=k+\sum_{j=1}^k i_j\le k+m$. The upper bound $L_k\le\eta L_f$ used in the published proof requires an initialization restriction. A large $L_0$ may remain unchanged forever.

For $k$ accepted steps of the reference implementation, the fixed rule uses $k$ gradients, $k$ proximal solves and no required value calls. The adaptive rule can use $k$ gradients and $T_k$ proximal solves. In the acceptance test the two copies of $g(p_H(y_k))$ cancel. With cached values, at most one base $f$ value per round and one trial $f$ value per tested curvature suffice. This gives at most $k+T_k$ scalar $f$ evaluations before further reuse. A joint value–gradient oracle can instead count the base value with its gradient if the convention is stated consistently. Optional final reporting of $F(x_k)$ is separate. Derive counts at the same $\varepsilon$ using the compatible $K$ for that branch. Count charged initialization if any. The iteration cap need not be observable from the data.

## Scoring

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A_FIXED | The fixed run with every supplied L at least L_f on the composite class, including extended-real g. | 0 for an uncompensated loss in the scored quantity. | 5 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 10 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 15 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B_FIXED | Uniform residual at the last accepted fixed-curvature iterate, including the explicit constants and the supplied curvature. | 0 for an uncompensated loss in the scored quantity. | 5 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 10 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 15 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C_FIXED | Accepted iterations and actual gradient, prox and function-value calls at matched accuracy in the fixed run. | 0 for an uncompensated loss in the scored quantity. | 5 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 10 for a strict net saving in the complete resource vector at the same guarantee. | 15 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |
| A_ADAPTIVE | The adaptive run starting at arbitrary positive L_0. Compare the domain where a coefficient independent of L_0 is actually justified. | 0 for an uncompensated loss in the scored quantity. | 5 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 10 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 15 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B_ADAPTIVE | Uniform residual of the last accepted adaptive iterate, including L_0, L_f and eta where required. | 0 for an uncompensated loss in the scored quantity. | 5 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 10 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 15 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C_ADAPTIVE | Accepted steps and calls to accuracy in the backtracking run, including all failed trials. Credit lawful reuse on both sides. | 0 for an uncompensated loss in the scored quantity. | 5 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 10 for a strict net saving in the complete resource vector at the same guarantee. | 15 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

Preserve the explicit constants when comparing a sharp finite-iteration coefficient. The reference coefficient independent of the initial curvature applies only on its stated range.

Use Theorem 4.4 with extended-real g and fixed L at least L_f. In the adaptive run the baseline coefficient already covers 0<L_0≤eta L_f. For arbitrary larger L_0 retain the initial curvature dependence. Algebraically equivalent counts and harmless rounding are parity.

For strict quantitative improvements compare explicit constants, parameter dependence and ranges, including initialization and logarithmic factors. Treat algebraically equivalent conversions, harmless integer rounding and a convention that bundles two charged outputs as equal after normalization. For a sharpness certificate use the same metric, submitted method or declared admissible method class, output, problem class and parameter range as the claimed limit. Exact-constant claims require matching constants. Stating only an asymptotic order cannot certify that the full finite-iteration guarantee is sharp. A lawful hard subclass can witness a lower bound. Evidence for a different algorithm or a different stopping output requires a proved transfer to this task.

For both curvature regimes use Theorem 4.4 and the explicit conversions above as the fixed comparator at the accepted output. Score the submitted method on compatible conditions and costs. A completed comparison without an overall winner earns 5 for that item. Leave unfinished reviews pending and apply the reproduction gate on verified evidence.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A_FIXED | Comparison | 0, 5, 10, 15 |
| B_FIXED | Comparison | 0, 5, 10, 15 |
| C_FIXED | Comparison | 0, 5, 10, 15 |
| A_ADAPTIVE | Comparison | 0, 5, 10, 15 |
| B_ADAPTIVE | Comparison | 0, 5, 10, 15 |
| C_ADAPTIVE | Comparison | 0, 5, 10, 15 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
