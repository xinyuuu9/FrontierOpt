# Q40. Deterministic End-to-End Complexity of Adaptive Augmented Lagrangian Methods — Grading rubric

Corresponding [problem statement](problem.md).

## Fixed comparison and reproduction source

The baseline is the deterministic proximal-gradient realization of Algorithm 1 in Liu and O'Neill, *An Adaptive Augmented Lagrangian Method for Deterministic and Stochastic Nonconvex Optimization*, **arXiv:2608.27676v1**, Theorem 5.8, Lemmas 5.4–5.7, and the outer analysis in Section 5.1. This pinned paper is the sole designated reproduction source. Use the audited realization below, which has the stated $\widetilde O(\varepsilon^{-3})$ order in total proximal-gradient steps. [Paper](https://arxiv.org/html/2608.27676v1#S5.SS2)

### Conditions and outer budgets

Use the source's Assumptions 1 and 2. The functions $f$ and $g$ are lower bounded by $f_{\min},g_{\min}$. The maps $\nabla f,J,c$ are Lipschitz with constants $L_f,L_J,L_c$, and $\|\nabla f\|\le\lambda_f$, $\|J\|\le\lambda_J$. At each accepted inner output $z=x_{k+1}$ there is uniform $\nu>0$ with

$$
\nu\|c(z)\|\le
\operatorname{dist}\big(-J(z)^\top c(z),\ \beta_k^{-1}\partial g(z)\big).
$$

Start in $\operatorname{dom}g$. On nonterminal iterations retain the penalty if $\|c(x_{k+1})\|\le\tau\|c(x_k)\|$ and multiply it by $\gamma>1$ otherwise. The full dual trial $\widehat y_{k+1}=y_k+\beta_k c(x_{k+1})$ is clipped to $[-y_{\max},y_{\max}]^m$ for the next solve. The output test certifies $\mathcal R(x_{k+1},\widehat y_{k+1})$ before clipping. Set $\eta_k=\min\{\varepsilon/2,1/\beta_k\}$ during the run. This is a target-dependent forcing schedule. It can be extended by a decreasing tail after the finite run.

Let $Y=\max\{\|y_1\|,\sqrt m\,y_{\max}\}$, $b=\nu+\lambda_f+\lambda_JY$, $q=(\lambda_f+\lambda_JY+\beta_1^{-1})/\nu$, and $C_c=\max\{\|c(x_1)\|,q/\beta_1\}$. Define

$$
\begin{aligned}
b_\varepsilon&=(b+\sqrt{b^2+4\nu\varepsilon})/(2\nu\varepsilon),\\
P&=\max\left\{0,\left\lceil\frac{\log(b_\varepsilon/\beta_1)}{\log\gamma}\right\rceil\right\},
\qquad
a=\max\left\{1,\left\lceil\frac{\log(2C_c/\varepsilon)}{|\log\tau|}\right\rceil\right\},\\
\beta^{(j)}&=\beta_1\gamma^j\qquad (0\le j\le P).
\end{aligned}
$$

The inner stationarity certificate and regularity give $\|c(x_{k+1})\|\le q/\beta_k$, and hence the uniform outer bound $C_c$. A block of $a$ contractions at one penalty level certifies termination. A solve at $\beta_k\ge b_\varepsilon$ also certifies termination since $\eta_k+\|c(x_{k+1})\|\le1/\beta_k+(\lambda_f+\lambda_JY+1/\beta_k)/(\nu\beta_k)$. Thus there are at most $a$ solves at each level $j<P$ and one at $j=P$.

### Inner smoothness and total work

The proof of Lemma 5.4 uses $C_c$ from outer iterates as if it bounded every inner point. The source assumptions alone give no such global bound on $c$. The audited implementation uses a slope bound at the current inner point and an energy estimate on the points it visits. It requires $L_f,L_J,L_c,\lambda_J,Y$ as available upper bounds for its step rule. The stopping proof may use other constants analytically.

Write $\phi_k(x)=f(x)+g(x)+y_k^\top c(x)+(\beta_k/2)\|c(x)\|^2$. The inner solver starts at $x_k$ and decreases $\phi_k$. At the next outer step the change of parameters increases the warm-start value by at most $C_0/\beta_k$, where $C_0=2Yq+(\gamma-1)q^2/2$. This follows from $\|y_{k+1}-y_k\|\le2Y$ and $\|c(x_{k+1})\|\le q/\beta_k$. Summing at most $a$ increases per geometric penalty level gives a uniform inner gap bound

$$
H=\phi_1(x_1)-f_{\min}-g_{\min}+\frac{Y^2}{2\beta_1}
+\frac{a C_0}{\beta_1(1-\gamma^{-1})}.
$$

Completing the square shows that $\phi_k\ge f_{\min}+g_{\min}-Y^2/(2\beta_1)$ and that any visited point $x$ with $\phi_k(x)\le\phi_k(x_k)$ has $\|c(x)\|\le Y/\beta_k+\sqrt{2H/\beta_k}$.

At that point take a proximal-gradient step with reciprocal step size

$$
\ell_k(x)=1+L_f+YL_J+\beta_k\big(\lambda_J L_c+L_J\|c(x)\|\big).
$$

For any trial $v$, expand $J(v)^\top c(v)-J(x)^\top c(x)$ as $J(v)^\top(c(v)-c(x))+(J(v)-J(x))^\top c(x)$. Thus $\ell_k(x)$ controls the smooth gradient difference from $x$ to $v$, including all points on the trial segment. This suffices for proximal descent. If $z$ is the trial and $w=\ell_k(x)(x-z)$, the proximal optimality witness gives inner stationarity at $z$ at most $2\|w\|$. Descent is at least $\|w\|^2/(2\ell_k(x))$. Stop when $2\|w\|\le\eta_k$ and use that bound plus $\|c(z)\|$ for the outer test.

At level $j$ the per-solve and total iteration envelopes are

$$
\begin{aligned}
\ell_j^{\max}&=1+L_f+2YL_J+\beta^{(j)}\lambda_J L_c
                    +L_J\sqrt{2\beta^{(j)}H},\\
h_j&=\min\{\varepsilon/2,1/\beta^{(j)}\},
\qquad I_j=1+\left\lceil 8\ell_j^{\max}H/h_j^2\right\rceil,\\
U_\varepsilon&=a\sum_{j=0}^{P-1}I_j+I_P .
\end{aligned}
$$

Each step uses one $\nabla f$, one $c$, one $J$, and one exact prox call. The output and penalty tests use at most one further constraint evaluation per solve, with reuse allowed. No objective values or exact distance-to-subdifferential calls are needed. The total primitive count is $O(U_\varepsilon)$, including setup and the final test. With other parameters fixed, the geometric sum and $H=O(1+\log(1/\varepsilon))$ give $U_\varepsilon=O(\varepsilon^{-3}(1+\log(1/\varepsilon))^2)$. Use the finite envelope for parameter or logarithmic comparisons. The power of $\varepsilon^{-1}$ agrees with Theorem 5.8.

With dense $J$ returned explicitly, one $J^\top(y_k+\beta_k c)$ product costs $O(nm)$ arithmetic per step, plus $O(n+m)$ vector work. Workspace is $O(n+m)$ aside from $O(nm)$ for the current Jacobian. Box clipping takes $O(m)$ arithmetic on nonterminal outer steps. Count all trial and setup work of any alternative under its stated access model.

## Eligibility and scoring

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Identify the substantive results covered by the designated reference before applying that rule. The same outer update or complexity order alone is insufficient. A substantive valid repair or extension is eligible. Award **10 base points** after these checks.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Regularity on all used trial points, initialization and information needed to execute a deterministic inner solver. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Total primitive evaluations through the actual primal–dual residual, including all inner work, rejected trials and final tests. Check the exact finite envelope before simplifying it. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Auxiliary arithmetic, matrix work and peak workspace of the implementation independently of a reduction already credited to the total primitive count. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

- **Assumptions.** Compare the regularity scope, smoothness and lower bounds, permitted starting points, and information needed by an implementable solver. A global constraint bound or a supplied localization region is an additional condition if used. A proof that establishes inner localization from the stated hypotheses can be compared without that extra premise.
- **Bounds.** Compare the sum of gradient, constraint, Jacobian, proximal, and any value evaluation counts at $\mathcal R\le\varepsilon$. Keep the breakdown and the initialization and tolerance choices aligned. Include all inner iterations and rejected trials. Prove any conversion from a mapping norm to the residual of the returned pair. The outer penalty and tolerance estimates must support the stated total work.
- **Cost.** Compare arithmetic, matrix work, and workspace for a single run realizing the bound at the same accuracy. Include projections, factorizations, certificate computations, and setup when used. Attribute savings due solely to a smaller primitive count to Bounds.

Award the highest tier first when its criterion is established. Compare on the common admissible setting and score additional restrictions under Assumptions. A strict improvement requires a gain without an offsetting loss in that dimension over the comparison range. Retain parameter and logarithmic dependence up to universal constants. Use exact primitive counts when comparing discrete reductions. An optional necessity or optimality proof must match the guarantee, oracle and method class, parameter range, and comparison tolerance. An inner-solver lower bound alone cannot certify optimality of the end-to-end dimension unless it also lower bounds the allowed end-to-end methods.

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
