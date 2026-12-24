# Q55. Nuclear-Norm Stationarity with Finite-Depth Matrix Updates — Grading rubric

Corresponding [problem statement](problem.md).

## Fixed reference

The designated comparison and pure-reproduction reference for this benchmark version is Li and Tsuchiya, *Muon with Finite Newton–Schulz: The Smoothing Benefit in Nonsmooth Nonconvex Optimization*, [arXiv:2608.26288v1](https://arxiv.org/html/2608.26288v1), **Theorem 5.6**, with Assumptions 2.1 and 5.4, Algorithms 1–2, Lemmas 3.1, 5.2 and 5.5, and the proof in Appendix D.4. Freeze this version for scoring. Later revisions and other papers do not silently change the reference or the pure-reproduction set.

The baseline covers differentiable lower-bounded $\mathcal L$ with operator-to-nuclear gradient Lipschitz constant $L_{\mathrm{op}}$, a fresh conditionally unbiased oracle with Frobenius second moment at most $\Gamma^2$, noise second moment at most $\sigma^2$, and an almost-sure operator-norm bound $G_{\mathrm{op}}$. Its output is the randomized exponentially weighted average of segment-query points from Algorithm 2, not an unproved best iterate or an expectation of a squared norm.

Let $A=15/8$ and $r=\min(m,n)$. For accuracy $\varepsilon>0$, the reference uses

$$
1-\beta=\min\left\{\frac12,\frac{\varepsilon^2}{144r\sigma^2}\right\},
\qquad
D=\frac{(1-\beta)\varepsilon}{48\beta L_{\mathrm{op}}},
\qquad
q=\left\lceil\log_A\max\left\{1,\frac{12rG_{\mathrm{op}}}{\varepsilon}\right\}\right\rceil.
$$

At $\sigma=0$, read the minimum as $1/2$; this is the deterministic endpoint of the parameter rule. Algorithm 1 sets $M_0=0$, uses $C_t=G_{\mathrm{op}}$, and takes the finite-depth direction $X_{t+1}=-D\mathcal N^{\circ q}(M_t/G_{\mathrm{op}})$. The almost-sure bound ensures $\|M_t/G_{\mathrm{op}}\|_{\mathrm{op}}\le1$, so the polynomial iteration is in its valid singular-value range. Algorithm 2 sets $X_1=0$, $W_t=W_{t-1}+X_t$, and makes one stochastic-gradient query per round at $\widetilde W_t=W_{t-1}+u_tX_t$ with $u_t$ uniform on $[0,1]$. Its output is

$$
\bar W_t=\frac{1-\beta}{1-\beta^t}\sum_{s=1}^t\beta^{t-s}\widetilde W_s,
\qquad
\mathbb P(\tau=t)=
\begin{cases}
(1-\beta^t)/T,&1\le t<T,\\
(1-\beta^T)/((1-\beta)T),&t=T,
\end{cases}
\qquad \widehat W=\bar W_\tau .
$$

The reference guarantee is

$$
\mathbb E\|\nabla\mathcal L(\bar W_\tau)\|_*
\le\frac23\varepsilon+
O\!\left(
\frac{\varepsilon}{T}
+\frac{L_{\mathrm{op}}\Delta_{\mathcal L}}{\varepsilon T}
+\frac{r\sigma^2}{\varepsilon T}
+\frac{r\sigma^2L_{\mathrm{op}}\Delta_{\mathcal L}}{\varepsilon^3T}
\right), \tag{R62.1}
$$

and therefore a sufficient gradient-query budget is

$$
T_{\mathrm{ref}}=
O\!\left(
\max\left\{
1,\frac{L_{\mathrm{op}}\Delta_{\mathcal L}}{\varepsilon^2},
\frac{r\sigma^2}{\varepsilon^2},
\frac{r\sigma^2L_{\mathrm{op}}\Delta_{\mathcal L}}{\varepsilon^4}
\right\}
\right). \tag{R62.2}
$$

The explicit $1$ records the integer-horizon convention. If the supplied bounds certify $\varepsilon\ge\sqrt r\,\Gamma$, the initial point is already $\varepsilon$-stationary by $\|\nabla\mathcal L(W_0)\|_*\le\sqrt r\,\Gamma$ and may be returned with zero update calls. In the nontrivial deterministic case $\sigma=0$, (R62.2) has $O(L_{\mathrm{op}}\Delta_{\mathcal L}/\varepsilon^2)$ dependence, subject to the integer horizon. In the stochastic case, retain all three displayed terms and their parameter factors.

If $\Gamma$ is analysis-only but a bound on $G_{\mathrm{op}}$ is supplied, the implementable test $\varepsilon\ge rG_{\mathrm{op}}$ also certifies zero calls since $\|\nabla\mathcal L(W_0)\|_*\le r\|\nabla\mathcal L(W_0)\|_{\mathrm{op}}\le rG_{\mathrm{op}}$. A stopping decision may use only supplied or computed bounds.

The proof uses the Bregman-divergence form of Theorem 4.2 rather than only its coarser expected-regret bound. Lemma 5.5 converts the relaxed stationarity bound to the nuclear gradient norm under operator-to-nuclear smoothness. An applicable lower bound for a broader oracle class may establish an exponent, but an $\varepsilon^{-2}$ or $\varepsilon^{-4}$ exponent alone does not prove optimality of every $r,\sigma,L_{\mathrm{op}},\Delta_{\mathcal L}$ dependence or of finite-depth arithmetic.

**Reference work.** There is one stochastic-gradient call per O2NC round, hence $T$ calls. Each executed Newton–Schulz step forms $YY^\top$, $(YY^\top)Y$, and $(YY^\top)^2Y$: three dense matrix multiplications, or $O(m^2n)$ arithmetic for $m\le n$, plus lower-order matrix operations. Depth is $q=O(\log\max\{1,rG_{\mathrm{op}}/\varepsilon\})$; at most $Tq$ steps and $3Tq$ products are executed, with the unused final direction omittable. Streaming momentum and weighted-output updates use $O(mn)$ arithmetic per round and $O(mn)$ peak matrix storage. The output time can be sampled in advance from its specified distribution, so only the selected $\bar W_\tau$ need be retained. Charge any extra work needed to choose scales, estimate parameters, or output a point. Do not equate the gradient-query complexity in (R62.2) with total arithmetic complexity.

## Eligibility and scoring

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0. Ignore harmless typos. A correct method with a slower rate or a declared nontrivial stronger setting can pass; its scope affects A. Eligibility requires an executable finite-depth algorithm, an expected nuclear-gradient guarantee for an actual output, both $\sigma=0$ and $\sigma>0$ cases, a quantitative sufficient gradient budget, and complete work accounting. An auxiliary or relaxed stationarity claim alone is insufficient.

Pure reproduction requires identifying results in the designated v1 that cover all substantive mathematical results of the submission. Merely reusing finite Newton–Schulz, matching an order, or not improving the baseline is insufficient. External results need source, applicable assumptions, conclusion, and conversion; a literature survey is not mandatory. Omitting only the citation version warrants a reminder with no loss of eligibility or points. A material misapplication of a cited result supporting a claim is a mathematical error.

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions and information | 0 Stronger requirements without offset | 10 Equivalent, or proved incomparable tradeoff | 20 Weaken the oracle or regularity conditions while preserving the ordinary-gradient guarantee. | 30 Characterize the necessary condition boundary for the true nuclear-gradient guarantee in the permitted model. |
| B | Stationarity and sample complexity | 0 Inferior guarantee or budget without offset | 10 Baseline-equivalent, or proved incomparable tradeoff | 20 Improve the complete query guarantee across the deterministic and noisy branches with no offset. | 30 Attain and prove a matching limit for the ordinary nuclear-gradient target across the registered regimes and parameters. |
| C | Additional implementation cost | 0 Higher work/storage without offset | 10 Equivalent, or proved resource tradeoff | 20 At equal horizons reduce charged matrix arithmetic or storage without shifting work into the oracle or output. | 30 Prove an attained minimum or a Pareto-optimal implementation for the registered costs at a compatible guarantee. |

For B, compare $\mathbb E\|\nabla\mathcal L(\widehat W)\|_*$ at the same $\varepsilon$, oracle model, scope and initialization. Preserve full dependence on $r,L_{\mathrm{op}},\Delta_{\mathcal L},\sigma,G_{\mathrm{op}}$, all validity thresholds, and the $\sigma=0$ endpoint; do not replace the criterion by a squared norm, Goldstein measure, or guarantee on a best iterate without a valid conversion. Universal constant-only improvements stay in the middle tier. Compare total gradient calls under B.

For C, compare additional work at the same iteration budget and target guarantee: number of gradient calls per round, Newton–Schulz depth, matrix products and dimensions, normalization, output formation, scalar work, and peak storage. Evaluate total arithmetic at the certified horizon as a consistency check, without awarding the iteration gain in both B and C.

An optimality or necessity certificate earning 30 must cover its whole dimension and specify the metric, guarantee, problem/oracle and finite-depth algorithm classes, parameter range, and constant or logarithmic-factor tolerance. A legal hard-instance subclass may yield a lower bound. Tightness for a fixed depth or a lower bound on sample calls alone does not establish optimality of the entire cost dimension. Failure from simply deleting an assumption does not rule out weaker replacements.

Record eligibility, reproduction evidence, comparator, scope, individual scores and their total or pending status.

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
