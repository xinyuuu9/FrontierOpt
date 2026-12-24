# Q22. Coordinate Gradient Clipping for Strongly Convex Optimization — Grading rubric

Maximum score 100. [Problem statement](problem.md).

The objective is differentiable and $\mu$-strongly convex on a supplied compact box $\mathcal X$. The conditionally unbiased stochastic-gradient oracle obeys $\mathbb E[|g_{k,i}|^\alpha\mid\mathcal F_{k-1}]\le B_i^\alpha$ in each coordinate for $1<\alpha\le2$. The target is an expected objective gap at most $\delta$. The reference projects each update onto the box.

## 1. Fixed reference and normalization

Jingzhao Zhang et al., *Why Adam Beats SGD for Attention Models*, arXiv:1912.03194v1, 6 December 2019.

Theorem 3 (PDF p. 6) supplies the upper-bound reference. Theorem 4 supplies the lower-bound comparator. Supporting material includes the coordinate moment assumption, Algorithm 1 (p. 4), the clipping moment lemma in Appendix C, and the proof in Appendix F.2 (pp. 14–15).

| Source issue | Comparison convention |
|---|---|
| Theorem 3 prints $\boldsymbol\tau_k=Bk^{\alpha-1}$ | Use the proof's $\tau_{k,i}=B_i k^{1/\alpha}$ |
| Global strong convexity plus uniform total-gradient moments on all $\mathbb R^d$ | Use the explicitly declared compact box and projected recursion in the problem |
| Informal “noise” terminology | The relevant assumption bounds moments of the total stochastic gradient; centered-noise moments alone are a different assumption |

The domain convention is an explicit benchmark normalization, not a claim that projection was printed in Theorem 3. Its justification is
$\|\Pi_{\mathcal X}(z)-x^\star\|^2\le\|z-x^\star\|^2$, which preserves the upper distance recursion. Strong convexity and conditional Jensen otherwise give bounded $\|\nabla f(x)\|$ from bounded gradient moments, contradicting the gradient growth forced by global strong convexity on an unbounded domain. Do not award points for solving an empty class.

## 2. Theorem 3 and its proof

Under the assumptions of Q25, take zero momentum and

$$
\tau_{k,i}=B_i k^{1/\alpha},\qquad
\eta_k=\frac{4}{\mu(k+1)},\qquad
x_k=\Pi_{\mathcal X}(x_{k-1}-\eta_k\widehat g_k),
$$
$$
\widehat g_k=\operatorname{CClip}_{\boldsymbol\tau_k}(g_k),\qquad
\bar x_K=\frac{2}{K(K+1)}\sum_{k=1}^K kx_{k-1}.
$$

If $B_i=0$, the moment condition gives $g_{k,i}=0$ almost surely; define that clipped coordinate as zero. The source's reference conclusion is

$$
\mathbb E[f(\bar x_K)-f(x^\star)]
\le\frac{16\|B\|_2^2}{\mu(K+1)^{2(\alpha-1)/\alpha}}.
\tag{S}
$$

The projected-domain normalization preserves this bound. A sufficient integer horizon for objective gap $\delta$ is

$$
K_S=\max\left\{1,
\left\lceil
\left(\frac{16\|B\|_2^2}{\mu\delta}\right)^{\alpha/(2(\alpha-1))}
\right\rceil\right\}.
$$

At $\alpha=2$, the bound is $16\|B\|_2^2/(\mu(K+1))$. Objective gap $\delta$ and squared-gradient target $\varepsilon^2$ are different metrics and must not be compared as if identical.

### Proof anchors

Write $b_{k,i}=\mathbb E[\widehat g_{k,i}\mid\mathcal F_{k-1}]-\nabla_i f(x_{k-1})$. The coordinatewise bias and second-moment bounds are

$$
|b_{k,i}|\le B_i^\alpha\tau_{k,i}^{1-\alpha},\qquad
\mathbb E[\widehat g_{k,i}^2\mid\mathcal F_{k-1}]
\le B_i^\alpha\tau_{k,i}^{2-\alpha}.
$$

Summing over coordinates gives

$$
\|b_k\|_2^2\le\|B\|_2^2 k^{-2(\alpha-1)/\alpha},\qquad
\mathbb E[\|\widehat g_k\|_2^2\mid\mathcal F_{k-1}]
\le\|B\|_2^2 k^{(2-\alpha)/\alpha}.
$$

Use projection nonexpansiveness, strong convexity, a bias inner-product bound, and the $k$-weighted telescope. No smoothness assumption is needed for this argument.
For clarity on the constant after projection, writing $D_k=\mathbb E\|x_k-x^\star\|_2^2$ and $p=(2-\alpha)/\alpha$, Young's inequality gives the $k$-weighted one-step error at most $3\|B\|_2^2k^p/\mu$. The distance terms telescope, and $\sum_{k=1}^K k^p\le K(K+1)^p$ yields the valid stronger bound $6\|B\|_2^2/[\mu(K+1)^{2(\alpha-1)/\alpha}]$, hence the frozen reference constant 16. This check does not change the scoring comparator.

### Interpretation of the coordinate advantage

The main text compares (S) with Corollary 1's GClip upper bound
$16d\|B\|_\alpha^2/(\mu(K+1)^{2(\alpha-1)/\alpha})$.
This is the paper's reported comparator, not a proved unavoidable dimension penalty for GClip.

Indeed, for $1<\alpha\le2$,

$$
\|g\|_2^\alpha\le\sum_i|g_i|^\alpha,\qquad
\mathbb E\|g\|_2^\alpha\le\|B\|_\alpha^\alpha.
$$

Thus $G=\|B\|_\alpha$ is already a valid global moment bound, and the global-clipping analysis supplies a sharper comparator without the paper's extra $d$. Any claimed separation must survive this alignment. Also, $\|B\|_2^2$ itself can grow with $d$; (S) has no extra explicit dimension multiplier, rather than being dimension independent for arbitrary $B$.

## 3. Reference overhead

The baseline uses one fresh gradient vector per update.

| Resource | Reference cost |
|---|---|
| Total oracle calls | $K_S$ |
| Non-oracle work per update | $O(d)$ coordinate clipping, box projection, and weighted averaging |
| Threshold information | Scalars $\alpha,\mu$ and vector $B$; box endpoints |
| Peak storage | $O(d)$ for iterate, gradient, $B$, box endpoints, and running average |
| Output work | A running weighted sum, with $O(d)$ state |

These counts exclude oracle internals and use standard scalar arithmetic, including the cost of generating scalar thresholds under a declared numerical convention. The reference assumes known parameters and uses no pilot samples. Estimation/adaptation, momentum buffers, coordinatewise threshold learning, projections onto more complicated sets, and larger batches must be charged when introduced.

## 4. Scoring and optimality

Check the multidimensional upper theorem on the coordinate-moment model, including unequal scales and dependent coordinates, before scoring its strength. A one-dimensional witness is assessed separately under the lower-bound criterion.

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. An eligible submission earns 10 base points. The score is $S_S=10+A_S+B_S+C_S+D_S$, out of 100. Omitting the optional lower bound gives 0 for that dimension. Apply the mathematical correctness rule to any asserted bound.

For pure-reproduction checks, use only the applicable results of arXiv:1912.03194v1. Establish whether those results and their routine consequences account for all substantive contributions. Pure reproduction earns 0 overall.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A_S | Effective coordinate-moment and tuning assumptions for all dimensions, unequal scales and dependent coordinates on the supplied box. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 15 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 20 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B_S | The entire attained upper bound on the expected gap and target-query budget, with its dimension, moment and strong-convexity dependence. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 15 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 20 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C_S | Worst-case query lower bound over the allowed algorithms at the same output and accuracy. An applicable Theorem 4 transfer can establish the reference level. A new hard family alone does not strengthen it. | 0 for no applicable lower bound or one below the fixed reference. | 15 for a rigorously applicable lower bound at the Theorem 4 level. | 22.5 for a strictly stronger quantitative lower bound without a compensating loss. | 30 for a universal lower bound matched by an attainable upper bound throughout the scored class and parameter range. |
| D_S | Arithmetic for thresholds, clipping, projection, setup and output, with the input moment vector and all peak storage accounted for. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 15 for a strict net saving in the complete resource vector at the same guarantee. | 20 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

Theorem 4 can supply the 15 award after a valid transfer. Matching only its accuracy exponent need not settle the dependence on dimension, moment scales or strong convexity.

The eligibility scope in Section 4 concerns the multidimensional upper theorem. A one-dimensional admissible family may witness a universal worst-case lower bound. Maintain conditional moment, initialization, feasible output and the allowed randomized algorithm class.

A lower-bound proof must state the function class, oracle and algorithm classes, initialization, output rule, accuracy metric, parameter range, and quantifiers over algorithms and hard instances. The algorithm class must cover the methods allowed by this problem; a hard instance for only the submitted clipping method does not show that no algorithm can do better. An original proof or a rigorous, fully justified reduction from an external lower-bound theorem is acceptable; merely quoting a theorem without checking its applicability is not. Compare upper and lower bounds only on their common valid domain, and report any gap without claiming optimality when they do not match.

Theorem 4 concerns one-dimensional quadratics $f_b(x)=(x-b)^2/2$ on $[0,1/2]$, with $b\in[0,1/2]$, $\mu=L=1$, and an unbiased stochastic-gradient oracle with total-gradient $\alpha$-moment at most one. It states that, for every possibly randomized algorithm using $K$ gradient queries, a valid instance has expected objective gap at least $c_\alpha K^{-2(\alpha-1)/\alpha}$ for a positive constant $c_\alpha$ in its stated parameter regime. This can justify the 15-point reference-level award for $C_S$ when transferred to this benchmark's domain and oracle conventions. It does **not** establish full dependence on $\|B\|_2$ and $d$, or a universal Adam–SGD separation. Appendix F's nonconvex CClip Theorem 5 is supplementary and does not replace the requested Theorem 3 upper bound.

Score the upper guarantee under $B_S$ and impossibility results under $C_S$. Compare complete upper bounds at matched accuracy, including parameter dependence, output guarantee, and validity regime. A universal-constant change alone is parity for the upper-bound order. Use $D_S$ for additional per-update work and peak storage. Credit a reduction in query count once. Full-credit necessity or resource-optimality claims must cover the entire evaluated dimension, class, parameter regime, and comparison tolerance. A matching accuracy exponent alone does not establish optimal dependence on $\alpha,\mu,B$ or dimension.

A complete independent result matching the reference assumptions, upper bound and overhead earns 40 points without a lower bound, or 55 with an applicable reference-level lower bound. A strictly stronger applicable lower bound without a matching attainable upper bound gives 62.5 with parity on A, B and D. For A, B and D, award 10 points if a completed comparison cannot rank the results. An unfinished comparison leaves the affected dimension and total pending.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A_S | Comparison | 0, 10, 15, 20 |
| B_S | Comparison | 0, 10, 15, 20 |
| C_S | Independent award | 0, 15, 22.5, 30 |
| D_S | Comparison | 0, 10, 15, 20 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
