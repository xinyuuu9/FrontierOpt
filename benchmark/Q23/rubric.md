# Q23. Adaptive Stochastic Projected Gradients with Sampled Curvature — Grading rubric

## 1. Required result and eligibility

**Task.** Analyze **both** curvature estimators in the problem, each in its own run. For each estimator and every $\epsilon>0$, give an implementable output index $R$ and a finite horizon and batch policy that certify
$$
\mathbb E\bigl\|P_X(x_R,\nabla f(x_R),\gamma_{R+1})\bigr\|^2\le\epsilon^2 .
$$
Here $X$ is nonempty, compact, and convex with diameter $D_X>0$. The objective has an $L$-Lipschitz gradient and lower curvature bound $-l$, with $0\le l\le L$. The sample function and gradient are unbiased, the gradient noise has second moment at most $\sigma^2$, and the sample gradient is $\mathcal L(\xi)$-Lipschitz almost surely, with $\mathcal L(\xi)\le H$, $\mathbb E\mathcal L(\xi)^2\le\overline{\mathcal L}^{\,2}$, and $L\le H$. A sample permits evaluations at more than one point. Exact projection is available.

An eligible answer must do all of the following.

1. Require the designed causal scale rule to use the selected curvature feedback in each run, starting from every admissible $0<a_0\le H$. Check the projected update, the two fresh batches, the zero-step convention and the floor $\gamma_t\ge a_0$. The scale rule uses no supplied global curvature constants, line search or backtracking. For quantitative comparisons, align the mapping scales or prove a conversion.
2. Specify when the positive integer batch sizes $b_t,b'_t$ are chosen (before step $t$) and use the required conditional independence: fresh samples within each batch and a fresh curvature batch independent of the gradient batch and prior history. Distinguish results valid for arbitrary positive curvature batch sizes from any stronger result requiring a particular schedule. Identify information used for the horizon, tuning, and output. The curvature update itself is not supplied with the global curvature constants.
3. Prove the displayed guarantee for the chosen output, stating the applicable horizons, full parameter dependence, the effect of $l=0$, and whether the result needs $f(x_0)-f^*$. Explain the stationarity meaning: the true mapping vanishes exactly at constrained first-order stationary points. For a small mapping $g=P_X(x,\nabla f(x),\gamma)$, the nearby point $y=x-g/\gamma$ satisfies $\operatorname{dist}(0,\nabla f(y)+N_X(y))\le(1+L/\gamma)\|g\|$, with $N_X$ the convex normal cone. A bound only on the stochastic update direction, the expected norm, or a tail probability requires a valid conversion to the required expected squared true norm.
4. Give iteration, sample, function-evaluation, gradient-evaluation, and projection counts **per run**, including initialization, curvature estimation, output selection, and any extra stationarity checks. An output rule that uses unavailable true gradients is inadmissible under the stated oracle.

A correct, complete but slower guarantee that certifies the target accuracy for both estimators is eligible. The sharper weakly convex rate is a strength target. A particular reference batch schedule or proof technique is optional. A counterexample to a proposed strengthening affects only that strengthening and does not discharge the two required analyses.

## 2. Fixed reference and comparison baseline

Use Guanghui Lan, Tianjiao Li, and Yangyang Xu, *Projected gradient methods for nonconvex and stochastic optimization: new complexities and auto-conditioned stepsizes*, arXiv:2412.14291v2. Algorithm 4, Theorem 4(a)–(b) and its stochastic analysis are the fixed comparison and pure-reproduction reference. Assumptions 1–3 and Eqs. (3.18)–(3.20) specify the oracle and estimators. Equations (3.33)–(3.48) specify the update, output and bounds. The source labels are `alg_2` and `thm_2`. [Versioned TeX](https://arxiv.org/src/2412.14291v2) · [Reference, pp. 12–20](https://arxiv.org/pdf/2412.14291v2#page=15)

In each reference run, $A_0=a_0$, $\gamma_t=4A_{t-1}$ and $A_t=\max\{A_{t-1},\bar a_t\}$. The gradient batch determines the projected step. An independent curvature batch provides $\bar a_t$, the mean of the sample curvature quotients for I, or their maximum together with $a_0$ for II. These recursions specify the comparator. Score other admissible curvature rules using the actual run and tuning policy submitted.

**Output.** For the estimator in use, start a new segment when $\bar a_t>\tfrac32A_{t-1}$. Write $I(t)$ for the position of update $t$ in its segment, starting at 1, and set $I(0)=0$. With $k$ updates, let
$$
M_S=1+\left\lfloor\log_{3/2}(H/a_0)\right\rfloor,\qquad
w_t=\begin{cases}3I(t)/16-1/4,&I(t)\ge2,\\0,&I(t)=1,\end{cases}
\qquad Z_k=\sum_{t=1}^k w_t/\gamma_t .
$$
For $k>M_S$ the denominator $Z_k$ is positive. Conditional on the trajectory, draw the **index** $R=t-1$ with probability $(w_t/\gamma_t)/Z_k$. This uses observed quantities. The corresponding theoretical metric uses $\nabla f(x_{t-1})$ and $\gamma_t$. Accept any other implementable output rule with a proof of the required guarantee.

**Finite-horizon bounds.** The following deterministic upper envelopes put Eqs. (3.43)–(3.48) in the notation of this rubric. They use the uniform segment-count bound $M_S$ so that no random segment count is taken outside an expectation. Write
$$
V_k=\mathbb E\|P_X(x_R,\nabla f(x_R),\gamma_{R+1})\|^2,\quad
h_t=(11I(t-1)+7)/8,\quad
b_t=\max\{1,\lceil h_t\alpha/\gamma_t\rceil\},\quad \alpha>0.
$$

- **Estimator I or II, arbitrary positive $b'_t$.** For $k>M_S$,
  $$
  V_k\le
  \frac{64(10+k)H^2D_X^2+64klHD_X^2+128kH\sigma^2/\alpha}{(k-M_S)^2}.
  $$
  The $kH^2D_X^2$ term persists even for convex objectives.
- **Estimator II, sufficiently large curvature batches.** Let $q_{u,v}(\xi)$ be the sample curvature quotient defined in the problem at the fixed pair $(u,v)$, using $G(v,\xi)$ for the linear term. Let $q_{u,v}=\mathbb E q_{u,v}(\xi)$, with both quotients zero at $u=v$. Use $0<\beta<1$ satisfying
  $$
  \sup_{u,v\in X}\Pr\{\max(a_0,q_{u,v}(\xi))\le q_{u,v}/2\}\le\beta .
  $$
  With the same gradient batches and $b'_t\ge d_k:=\max\{1,\lceil 2\log(k+1)/\log(1/\beta)\rceil\}$, the comparison is
  $$
  V_k\le
  \frac{672H^2D_X^2+64klHD_X^2+128kH\sigma^2/\alpha}{(k-M_S)^2},
  \qquad k>M_S .
  $$
  This removes the $kH^2D_X^2$ term. At $l=0$, the weak-convexity term also vanishes; the noise term remains when $\sigma>0$. A usable upper bound on the underestimation probability must be available to implement this schedule. For example, if $H$ is known for tuning, $\beta=1-a_0/(2H)$ suffices: the bad event is empty for $q_{u,v}<2a_0$, and otherwise $q_{u,v}(\xi)\le H$ and its mean $q_{u,v}$ imply $\Pr(q_{u,v}(\xi)>q_{u,v}/2)\ge q_{u,v}/(2H-q_{u,v})\ge a_0/H$.

Neither envelope uses the initial objective gap. For an explicit horizon, write the applicable numerator as $U+kV$ with $\alpha>0$ fixed. It suffices to take an integer
$$
k\ge\max\{2M_S,\sqrt{8U}/\epsilon,8V/\epsilon^2\}.
$$
Indeed, the envelope is then at most $4U/k^2+4V/k\le\epsilon^2$. Use this same $k$ when setting the curvature batch for the strengthened II bound. For the reference alternative $b_t=b$ (a constant gradient batch per run), replace the entire noise contribution, including its denominator, in the corresponding bound by
$$
\frac{2(11k+3)kH\sigma^2}{b\,a_0(k-M_S)^2}.
$$
When $\sigma>0$, this contribution has a positive limit for fixed $b$. Any accuracy claim based on this formula must choose $b$ as well as $k$ so that the full bound certifies the target.

**Cost and output.** Let $S_g=\sum_{t=1}^k b_t$ and $S_c=\sum_{t=1}^k b'_t$. Count the following for the chosen estimator and batch policy.

| Resource | Cost for one run of $k$ updates |
|---|---|
| Iterations and update projections | $k$ iterations and $k$ projections |
| Fresh independent samples | $S_g+S_c$ |
| Stochastic gradient evaluations | $S_g+S_c$ |
| Stochastic function evaluations | $2S_c$ |
| Initialization and output | $a_0$ initializes $A_0$. The weighted draw uses recorded weights and no additional oracle calls. Count any extra checks actually performed. |

Each curvature sample supplies two function values at different query points and one gradient at the earlier point. The displayed evaluation counts are for the stated two-point scheme; justify any savings from actual reuse. Under the adaptive gradient batches above,
$$
S_g\le k+\frac{\alpha(11k^2+3k)}{64a_0}.
$$
For the general bound one may take $b'_t=1$, giving $S_c=k$ for either estimator. For the strengthened II bound, taking $b'_t=d_k$ gives $S_c=kd_k$. With a fixed gradient batch, $S_g=kb$. Use the horizon, guarantee, and costs of the **same** scheme, retaining initialization, logarithmic factors, and any tuning dependence on $\beta$.

## 3. Scoring — 100 points

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Assess the substantive results for the two variants together. Using the reference analysis for one variant while making a substantive contribution on the other does not by itself establish pure reproduction. A harmless typo is immaterial.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Oracle and tuning information for each feedback variant. Any low-underestimation probability bound or batch schedule used to strengthen II must be justified. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Both true projected-gradient guarantees at the actual sample-implementable outputs, with the correct mapping scales, squared target, initial scales and curvature range. A gain for one variant can count if the other is no worse. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | The resources of each compatible run, counting fresh samples, function evaluations, gradient evaluations and projections through its certified output. Distinct point evaluations of a shared sample are charged separately. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

Compare the two estimators jointly. A gain for I with no loss for II, or vice versa, can earn B=20. An unrestricted gradient output oracle is unavailable.

Ignore only multiplicative constants independent of all problem parameters in order comparisons. Retain logarithmic factors, batch costs and dependencies for the regimes claimed. For an optimality score, specify the expected squared true mapping, problem and oracle classes, admissible causal curvature rules, permitted batch and output policies, parameter range, accuracy, and resources being counted. A hard subclass may establish a worst-case lower bound. A result confined to one estimator or regime must justify any claim about the whole dimension. Failure after deleting one assumption does not rule out weaker replacements.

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
