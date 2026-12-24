# Q54. Relaxed Stationarity with Finite-Depth Matrix Updates — Grading rubric

Corresponding [problem statement](problem.md).

## Fixed reference

The designated comparison and pure-reproduction reference for this benchmark version is Li and Tsuchiya, *Muon with Finite Newton–Schulz: The Smoothing Benefit in Nonsmooth Nonconvex Optimization*, [arXiv:2608.26288v1](https://arxiv.org/html/2608.26288v1), **Theorem 5.3**, with Assumption 2.1, Definition 2.2, Algorithms 1–2, Lemmas 3.1 and 5.2, Theorem 5.1, and Appendix D.3. Freeze this version for scoring. Later revisions and other papers do not silently change the reference or the pure-reproduction set.

The reference assumes a differentiable lower-bounded objective, without gradient smoothness, a fresh conditionally unbiased oracle with Frobenius second moment at most $\Gamma^2$, noise second moment at most $\sigma^2$, and an almost-sure operator-norm bound $G_{\mathrm{op}}$. It controls the *expected relaxed nuclear-gradient measure* at a randomized actual output. It does not establish the same bound for the ordinary nuclear gradient or directly cover a nondifferentiable objective without a justified surrogate.

Let $A=15/8$, $r=\min(m,n)$, and $B_{\mathrm{NS}}=\sqrt r((1+2A)\Gamma+\sigma)$. Given $\rho,\varepsilon>0$, the reference sets

$$
1-\beta=\min\left\{\frac19,\left(\frac{\varepsilon}{3B_{\mathrm{NS}}}\right)^2\right\},\qquad
D=\frac{(1-\beta)\rho}{4\beta},\qquad
q=\left\lceil\log_A\max\left\{1,\frac{3B_{\mathrm{NS}}G_{\mathrm{op}}\sqrt r}{\Gamma\varepsilon}\right\}\right\rceil.
$$

Algorithm 1 initializes $M_0=0$ and $X_1=0$, updates $M_t=\beta M_{t-1}+(1-\beta)G_t$, normalizes with $C_t=G_{\mathrm{op}}$, and sets $X_{t+1}=-D\mathcal N^{\circ q}(M_t/G_{\mathrm{op}})$. The oracle bound implies $\|M_t/G_{\mathrm{op}}\|_{\mathrm{op}}\le1$, so each Newton–Schulz input remains in the valid singular-value range. Algorithm 2 sets $W_t=W_{t-1}+X_t$ and queries once per round at $\widetilde W_t=W_{t-1}+u_tX_t$, with $u_t$ uniform on $[0,1]$. The output is

$$
\bar W_t=\frac{1-\beta}{1-\beta^t}\sum_{s=1}^t\beta^{t-s}\widetilde W_s,\qquad
\mathbb P(\tau=t)=
\begin{cases}
(1-\beta^t)/T,&1\le t<T,\\
(1-\beta^T)/((1-\beta)T),&t=T,
\end{cases}
\qquad \widehat W=\bar W_\tau.
$$

For $\varepsilon\le B_{\mathrm{NS}}$, the proof gives the more explicit sufficient bound

$$
\mathbb E\!\left[\|\nabla\mathcal L(\bar W_\tau)\|_*^{[\rho]}\right]
\le
\frac{4\Delta_{\mathcal L}}{(1-\beta)\rho T}
+B_{\mathrm{NS}}\left(\sqrt{1-\beta}+\frac{\beta}{T\sqrt{1-\beta}}\right).
\tag{R61.1}
$$

With the stated parameters, this is

$$
\mathbb E\!\left[\|\nabla\mathcal L(\bar W_\tau)\|_*^{[\rho]}\right]
\le\frac{\varepsilon}{3}
+O\!\left(
\frac{\Delta_{\mathcal L}r(\Gamma+\sigma)^2}{\rho\varepsilon^2T}
+\frac{r(\Gamma+\sigma)^2}{\varepsilon T}
\right),
\tag{R61.2}
$$

and a sufficient number of gradient calls is

$$
T_{\mathrm{ref}}=O\!\left(\max\left\{
1,\frac{\Delta_{\mathcal L}r(\Gamma+\sigma)^2}{\rho\varepsilon^3},
\frac{r(\Gamma+\sigma)^2}{\varepsilon^2}
\right\}\right).
\tag{R61.3}
$$

The explicit $1$ records the integer-horizon convention. If $\varepsilon>B_{\mathrm{NS}}$, the paper's proof observes that every point has relaxed measure at most $\sqrt r\,\Gamma<\varepsilon/3$. More generally, a certified $\varepsilon\ge\sqrt r\,\Gamma$ permits returning $W_0$ without an update call. Equation (R61.3) concerns the nontrivial regime. The $\rho^{-1}\varepsilon^{-3}$ and $\varepsilon^{-2}$ terms both matter; retain all parameter factors in comparisons.

The proof first controls discounted regret of the finite-depth learner, then applies the discounted online-to-nonconvex conversion to the weighted randomized output. The definition of $\mathcal P(W;\rho)$ and its barycenter condition are essential. A result only for $\min_t\mathbb E\|\nabla\mathcal L(W_t)\|_*^{[\rho]}$, the ordinary gradient norm, a squared norm, or an unspecified output is not automatically equivalent. An ordinary-gradient guarantee with an applicable conversion may be stronger.

**Reference work.** One stochastic-gradient call is made per O2NC round, hence $T$ calls. Each executed Newton–Schulz step forms $YY^\top$, $(YY^\top)Y$, and $(YY^\top)^2Y$: three dense matrix multiplications, or $O(m^2n)$ arithmetic for $m\le n$, plus lower-order operations. Depth is logarithmic in $\max\{1,B_{\mathrm{NS}}G_{\mathrm{op}}\sqrt r/(\Gamma\varepsilon)\}$; at most $Tq$ steps and $3Tq$ products are executed, with the unused final direction omittable. Streaming momentum and weighted-output updates take $O(mn)$ arithmetic per round and $O(mn)$ peak matrix storage. The output time can be sampled in advance, so only the selected $\bar W_\tau$ need be retained. Charge any extra scale estimation, inner calls, or output work. Do not equate (R61.3) with total arithmetic.

## Eligibility and scoring

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0. Ignore harmless typos. A correct method with a slower rate or a declared nontrivial stronger setting can pass; its scope affects A. Eligibility requires an executable finite-depth algorithm, an expected $\rho$-relaxed nuclear-gradient guarantee for an actual output, the permitted $\sigma\ge0$ range, a quantitative sufficient gradient budget, and complete work accounting.

Pure reproduction requires identifying results in the designated v1 that cover all substantive mathematical results of the submission. Merely reusing finite Newton–Schulz, matching an order, or not improving the baseline is insufficient. External results need source, applicable assumptions, conclusion, and conversion; a literature survey is not mandatory. Omitting only the citation version warrants a reminder with no loss of eligibility or points. A material misapplication of a cited result supporting a claim is a mathematical error.

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions and information | 0 Stronger requirements without offset | 10 Equivalent, or proved incomparable tradeoff | 20 Weaken assumptions at the same relaxed stationarity guarantee without imposing hidden smoothness. | 30 Establish a necessary boundary over the admissible nonsmooth-gradient model and permitted information. |
| B | Stationarity and sample complexity | 0 Inferior guarantee or budget without offset | 10 Baseline-equivalent, or proved incomparable tradeoff | 20 Improve the complete gradient-query budget for the actual output at matched radius and accuracy, including the coarse and zero-noise cases. | 30 Match an attainable lower limit over the permitted methods for the same relaxed nuclear-gradient metric and all scored parameters. |
| C | Additional implementation cost | 0 Higher work/storage without offset | 10 Equivalent, or proved resource tradeoff | 20 At equal horizons save executed matrix products, output work or live memory with no offset. | 30 Prove an attained minimum or an optimal tradeoff over legal finite-depth implementations with the same guarantee. |

For B, compare $\mathbb E[\|\nabla\mathcal L(\widehat W)\|_*^{[\rho]}]$ at the same $\rho,\varepsilon$, oracle model, scope and initialization. Preserve full dependence on $r,\Gamma,\sigma,G_{\mathrm{op}},\Delta_{\mathcal L},\rho,\varepsilon$, all validity thresholds and the $\sigma=0$ endpoint. A claim for a larger relaxation radius or a point selected by an unavailable best-iterate rule is not equivalent. Universal constant-only improvements stay in the middle tier. Compare total gradient calls under B.

For C, compare additional work at the same iteration budget and target guarantee: gradient calls per round, Newton–Schulz depth, matrix products and dimensions, normalization, output formation, scalar work, and peak storage. Evaluate total arithmetic at the certified horizon as a consistency check, without awarding an iteration gain in both B and C.

An optimality or necessity certificate earning 30 must cover its whole dimension and specify the metric, guarantee, problem/oracle and finite-depth algorithm classes, parameter range, and constant or logarithmic-factor tolerance. A legal hard-instance subclass may yield a lower bound. Tightness for a fixed depth or a sample-call lower bound alone does not establish optimality of the entire cost dimension. Failure from simply deleting an assumption does not rule out weaker replacements.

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
