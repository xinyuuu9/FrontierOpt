# Q21. Global Gradient Clipping for Smooth Nonconvex Optimization — Grading rubric

Maximum score 100. [Problem statement](problem.md).

The objective is differentiable, lower-bounded and Euclidean $L$-smooth, with initial gap $\Delta_0$. The conditionally unbiased stochastic-gradient oracle obeys $\mathbb E[\|g_k\|_2^\alpha\mid\mathcal F_{k-1}]\le G^\alpha$ for $1<\alpha\le2$. The target is expected squared-gradient norm at most $\varepsilon^2$.

## 1. Fixed reference and normalization

Jingzhao Zhang et al., *Why Adam Beats SGD for Attention Models*, arXiv:1912.03194v1, 6 December 2019.

The upper-bound reference is Theorem 2 (PDF pp. 5–6). Supporting material includes the global moment assumption, Algorithm 1 (p. 4), the clipping moment lemma in Appendix C, and the proof in Appendix E (p. 13). The paper supplies no lower bound for this nonconvex setting.

| Source issue | Comparison convention |
|---|---|
| Theorem 2's main-text bound omits $L$ | Use Appendix E's bound with $L\Delta_0$ |
| Theorem 2 tunes with $K+1$ in the main text and $K$ in the proof | Use the Appendix E $K$-based tuning below; the exact constant is tied to that tuning |
| Informal “noise” terminology | The relevant assumption bounds moments of the total stochastic gradient; centered-noise moments alone are a different assumption |

## 2. Theorem 2 and its proof

Under the assumptions of Q24, take zero momentum and

$$
\widehat g_k=\operatorname{GClip}_{\tau}(g_k),\qquad
x_k=x_{k-1}-\eta\widehat g_k.
$$

For $L,G,\Delta_0>0$ and $K\ge1$, the Appendix E tuning is

$$
\eta=\left(\frac{\Delta_0}{G^2K}\right)^{\alpha/(3\alpha-2)}
L^{-(2\alpha-2)/(3\alpha-2)},\qquad
\tau=\frac{G}{(\eta L)^{1/\alpha}}.
$$

The reference rate, with the proof's $L$ dependence retained, is

$$
\frac1K\sum_{k=1}^K\mathbb E\|\nabla f(x_{k-1})\|_2^2
\le 4G^{2\alpha/(3\alpha-2)}
\left(\frac{L\Delta_0}{K}\right)^{2(\alpha-1)/(3\alpha-2)}.
\tag{N}
$$

A uniform independent choice from $x_0,\ldots,x_{K-1}$ has this same expected squared-gradient guarantee. A sufficient horizon for target $\varepsilon^2$ is

$$
K_N=\max\left\{1,
\left\lceil
4^{(3\alpha-2)/(2\alpha-2)}
L\Delta_0\,G^{\alpha/(\alpha-1)}
\varepsilon^{-(3\alpha-2)/(\alpha-1)}
\right\rceil\right\}.
$$

Retain dependence on $\alpha$ near one rather than hiding it in a universal constant. At $\alpha=2$, (N) becomes
$4G\sqrt{L\Delta_0/K}$, and $K_N=O(L\Delta_0G^2\varepsilon^{-4})$.
Handle $\Delta_0=0$ or zero-gradient degeneracies directly instead of using a zero or undefined step size.

### Proof anchors

For the conditional bias $b_k=\mathbb E[\widehat g_k\mid\mathcal F_{k-1}]-\nabla f(x_{k-1})$,

$$
\|b_k\|_2\le G^\alpha\tau^{1-\alpha},\qquad
\mathbb E[\|\widehat g_k\|_2^2\mid\mathcal F_{k-1}]
\le G^\alpha\tau^{2-\alpha}.
$$

Consequently,

$$
\frac1K\sum_{k=1}^K\mathbb E\|\nabla f(x_{k-1})\|_2^2
\le\frac{2\Delta_0}{\eta K}
+\eta LG^\alpha\tau^{2-\alpha}
+G^{2\alpha}\tau^{2-2\alpha}.
$$

Substituting $\tau$ makes the last two terms $2G^2(\eta L)^{(2\alpha-2)/\alpha}$ and yields (N). No independent-coordinate hypothesis is used.

## 3. Reference overhead

The baseline uses one fresh gradient vector per update.

| Resource | Reference cost |
|---|---|
| Total oracle calls | $K_N$ |
| Non-oracle work per update | $O(d)$ norm, clipping, and vector update |
| Threshold information | Scalars $\alpha,G,L,\Delta_0,K$ for tuning |
| Peak storage | $O(d)$ for iterate, gradient, and output state |
| Output work | Independent uniform index can be chosen in advance; no full trajectory needed |

These counts exclude oracle internals and use standard scalar arithmetic, including the cost of generating scalar thresholds under a declared numerical convention. The reference assumes known parameters and uses no pilot samples. Estimation/adaptation, momentum buffers, coordinatewise threshold learning, projections onto more complicated sets, and larger batches must be charged when introduced.

## 4. Scoring and optimality

Check the mandatory upper result over the stated moment range before rating A or B. A finite-variance-only theorem may supplement it. The independent lower-bound item keeps its own scope.

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Require the upper theorem, conditional clipping estimates, actual costs and output for the full moment range including its endpoint. The independent lower-bound item is optional. The eligible total is 10 + A_N + B_N + C_N + D_N.

For pure-reproduction checks, use only the applicable results of arXiv:1912.03194v1. Establish whether those results and their routine consequences account for all substantive contributions. Pure reproduction earns 0 overall.

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A_N. Global-moment assumptions and tuning | **15** Relax an actual objective, moment-oracle or tuning requirement without losing the required upper guarantee over the original full moment range, including the endpoint, at compatible budgets. | **20** Prove the attained necessity boundary for the full-range guarantee and its budgets, including weaker substitutes. |
| B_N. Full-range query upper bound | **15** Strictly improve the full finite-time or target-query upper bound with no offset, at matched total-gradient moment, exponent, smoothness, gap, dimension and output. The upper guarantee must still cover the entire stated moment range. | **20** Match the attainable worst-case upper guarantee across the full required moment range, including the second-moment endpoint, up to universal constants in all active parameters for admissible methods. |
| D_N. Non-oracle work and storage | **15** Strictly reduce separately charged non-oracle arithmetic or peak storage without an offset at matched accuracy, moments and queries. Count tuning, thresholds, output and any pilot or projection work. | **20** At the same stationarity guarantee, moment conditions and query budget, prove that one implementation attains the minimum non-oracle overhead for the full scored vector, or prove an optimal tradeoff among its charged costs. |

| Dimension | 0 points | 10 points | 20 points | 30 points |
|---|---|---|---|---|
| C. Independent query lower bound | No applicable worst-case query lower bound growing as accuracy tightens. | Prove an applicable growing query lower bound for the allowed methods, including a bound obtained on a legitimate hard subclass. | In addition to an applicable growing query lower bound, prove a quantitative loss forced by heavy tails on a nondegenerate interval of interior moment exponents, with a justified comparison, or match the accuracy exponent of an upper guarantee for the full global-moment model on that interval. State any remaining parameter gaps. | Match an attainable query upper bound for the full global-moment model on a nondegenerate interval inside the heavy-tail range, in accuracy and all active principal parameters up to stated logarithmic factors. Align the oracle, allowed methods, output, initialization and dimension. A legal hard subclass may witness the lower bound. |


A lower-bound proof must state the function class, oracle and algorithm classes, initialization, output rule, accuracy metric, parameter range, and quantifiers over algorithms and hard instances. The algorithm class must cover the methods allowed by this problem; a hard instance for only the submitted clipping method does not show that no algorithm can do better. An original proof or a rigorous, fully justified reduction from an external lower-bound theorem is acceptable; merely quoting a theorem without checking its applicability is not. Compare upper and lower bounds only on their common valid domain, and report any gap without claiming optimality when they do not match.

B_N evaluates the attainable full-range upper guarantee. C_N evaluates the independent lower-bound result on its stated domain and tolerance. One proof can serve both only when it establishes each criterion. D_N counts separately charged non-oracle resources.

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same guarantee and other budgets, an implementation that attains the proved minimum cost earns full credit for that item. For a joint cost vector, attaining all applicable resource lower bounds in the same run suffices. An attained tradeoff also earns full credit if every admissible alternative that reduces one scored cost must increase another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete. C is optional and adds 0, 10, 20 or 30 points. Award 10 for an applicable worst-case query lower bound increasing as accuracy tightens. Award 20 if it also quantifies a heavy-tail loss or matches the accuracy exponent of an attainable full-model bound on a nondegenerate interior interval. Award 30 for matching an attainable full-model upper bound there in all active principal parameters up to stated logarithmic factors. Ordinary parity gives 40 before this award.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A_N | Comparison | 0, 10, 15, 20 |
| B_N | Comparison | 0, 10, 15, 20 |
| C_N | Independent award | 0, 10, 20, 30 |
| D_N | Comparison | 0, 10, 15, 20 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
