# Q44. Ergodic Stationarity of an Idealized Matrix Optimizer — Grading rubric

## 1. Scoring Structure and Eligibility

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0.

Each remaining eligible submission earns 10 base points and must include all of the following:

1. An explicit nonasymptotic theorem and a complete proof covering the fixed update in the problem statement, zero-buffer initialization, the conditional stochastic oracle, and all permitted spectral scalings.
2. A bound on the expected nuclear norm of the true gradient that specifies all parameters, initialization terms, conditions of applicability, and the residual noise term.
3. Valid tuning choices that attain the target accuracy, together with iteration and batch-oracle complexity and, for a sample-average implementation, individual-gradient complexity. State which accuracies the given bound cannot certify. Disclose the parameter information used for theoretical tuning.
4. The costs of initialization, gradient sampling, momentum, the exact spectral transformation, and output. Distinguish an ergodic guarantee from a last-iterate guarantee.

Eligibility does not require matching the strength of the baseline. A complete, correct but weaker bound is scored according to the strength levels below. Optional extensions to rank-deficient matrices, weaker oracles, or approximate spectral computations do not replace analysis of the main model.

## 2. Designated Reference Set and Basis for Comparison

The designated reference set consists solely of [arXiv:2608.25990v1](https://arxiv.org/pdf/2608.25990v1) by Xiaodong Wu, Wenyi Yu, Chao Zhang, and Philip Woodland, version dated 2026-08-26.

| Topic | Location in the original paper |
|---|---|
| Single-matrix model, zero buffer, and update | Appendix F.1, Eqs. (10)–(15), pp. 23–24 |
| Smoothness, conditional unbiasedness and conditional variance, and lower bound | Assumptions F.1–F.3, Eqs. (16)–(18), p. 24 |
| Main comparison bound | Theorem F.4, Eq. (19), p. 24 |
| Supplementary comparison for deriving tuning choices and complexity from the main bound | Corollary F.5 and Remark F.6, p. 25 |
| Spectral properties and momentum tracking used in the original proof | Appendix F.4, Eqs. (22)–(41), pp. 25–27 |

The designated v1 table fixes the comparison results and their application scope for this edition.

Determine pure reproduction by examining how the submission’s substantive conclusions, proofs, or counterexamples relate to the designated version. Merely changing notation, rearranging the original derivation, or restating existing conclusions without a substantive contribution constitutes pure reproduction. Using the same algorithm, obtaining a bound of the same order, or failing to surpass the state of the art is individually insufficient to justify a zero. A substantively new proof, a valid extension, a tightness result, or a resource lower bound requires separate review. Do not impose additional requirements of field-wide novelty or publication quality.

## 3. Mathematical Baseline and Scope of Comparison

### 3.1 Assumptions and Algorithmic Scope

The comparison model has a smooth, nonconvex, globally lower-bounded objective on a single matrix, a conditionally unbiased gradient with conditional variance $\sigma^2/B$, and $M_0=0$, $\mu\in[0,1)$, $\eta>0$, $\gamma\ge1$. Section F.1 of the paper also explicitly assumes that the momentum matrix has full rank $r=\min\{m,n\}$ for $t\ge1$ and that the ideal spectral transformation shares the corresponding left and right singular directions of that matrix.

The main bound uses only the upper and lower bounds on spectral scaling. It does not require strong convexity, convexity, bounded gradients, Hessian assumptions, gradients independent of the current iterate, a single fixed spectral shape, or head anchoring. If introduced, these conditions cannot simply be counted as existing baseline assumptions. Zero-buffer initialization and initialization with the first stochastic gradient are inequivalent. Their transient terms cannot be interchanged without proof.

An extension to rank-deficient matrices must define a measurable selection at zero and repeated singular values and prove its validity. Merely fixing a notation convention does not automatically constitute a substantive improvement. A result that genuinely extends the applicable class while preserving the guarantee should be assessed under Section 4. The mathematical definability of an exact spectral transformation does not automatically extend its guarantee to a finite number of Newton–Schulz steps, randomized SVD, or power iteration.

### 3.2 Main Bound

Let $\Delta=l(W_1)-l^*$ and $g_1=\|\nabla l(W_1)\|_F$. The baseline is
$$
\mathcal S_T\le
\frac{\Delta}{\eta T}+\frac{Lr\gamma^2\eta}{2}
+\sqrt r(1+\gamma)
\left(
\frac{\sigma\sqrt{1-\mu}}{\sqrt{B(1+\mu)}}
+\frac{\mu g_1}{(1-\mu)T}
+\frac{\sqrt r\,\gamma\eta\mu L}{1-\mu}
\right).
$$
This is a first-order ergodic guarantee on the expected nuclear norm. It gives neither a bound on the expected squared nuclear norm nor a last-iterate guarantee. Drawing $R\in\{1,\ldots,T\}$ independently and uniformly lets one interpret the left-hand side as $\mathbb E\|\nabla l(W_R)\|_*$. There is no need to identify the iterate with the smallest true gradient norm.

Retain the dependence on $\gamma,r,(1-\mu)^{-1},B,\sigma,g_1,\Delta$ in the comparison. For fixed $\mu,B$, this upper bound contains the residual noise term
$$
\sqrt r(1+\gamma)\frac{\sigma\sqrt{1-\mu}}{\sqrt{B(1+\mu)}}.
$$
This term limits the accuracy the upper bound can certify. A lower-bound proof is required to claim that it is an unavoidable floor on the algorithm’s actual error. Reducing $\eta$ does not automatically eliminate the term.

Under global smoothness and lower boundedness, one may use
$$
g_1\le\sqrt{2L\Delta}.
$$
Explain this conversion whenever it is used. The initialization term cannot simply be dropped. Handle the boundary cases $\Delta=0$, $\sigma=0$, or $\mu=0$ using the actual formulas. Do not use tuning expressions that divide by zero.

### 3.3 Tuning and Resource Baseline

The main bound with its full parameter dependence is the primary basis for comparison on all dimensions. Corollary F.5 provides a supplementary check for fixed $\gamma$:

- In the deterministic case $\sigma=0$, with fixed $\mu<1$ and $\eta=\sqrt{\Delta/(rTL)}$, the bound is $O_{\gamma,\mu}(\sqrt{rL\Delta/T})$.
- In the stochastic case $B=1$, $\sigma>0$, $\Delta>0$, setting $p=1-\mu=\min\{\sqrt{L\Delta}/(\sigma\sqrt T),1\}$ and $\eta=\sqrt{p\Delta/(rTL)}$ gives
  $$
  O_\gamma\!\left(
  \left(\frac{r^2L\Delta\sigma^2}{T}\right)^{1/4}
  +\sqrt{\frac{rL\Delta}{T}}
  +\frac{\sqrt r\,\sigma}{\sqrt T}
  \right).
  $$

A big-$O$ bound that hides dependence on fixed $\gamma$ or fixed $\mu$ cannot be treated as uniform in those parameters. The choice of $\mu$ may depend on the planned horizon $T$, but $\mu$ remains constant within a run. The main bound also permits comparison of other valid batch-size or momentum schemes. Submissions need not reproduce any particular tuning formula above.

Suppose $T$, $B$, and the hyperparameters under a compatible scheme do certify $\mathcal S_T\le\epsilon$. The baseline costs are:

| Resource | Cost |
|---|---|
| Stochastic gradient oracle | $T$ batch-oracle calls. For an explicit average of $B$ sample gradients per call, charge $BT$ individual gradients. If the primitive reveals only a batch gradient, record $T$ calls and the actual implementation if known. |
| Ideal exact spectral transformation | $T$ transformations, each forming one $Q_t$ |
| Matrix updates apart from the spectral transformation | $O(Tmn)$ scalar operations |
| Initialization and state | $O(mn)$ operations to initialize $M_0$, with $O(mn)$ matrix storage |
| Output | An independent, uniformly random candidate can be maintained online, with no additional true gradient evaluation |

If the chosen implementation costs $C_{\rm spec}(m,n)$ per spectral transformation, the total arithmetic cost must also include $T C_{\rm spec}(m,n)$, and working memory must be reported. Section F.4 of the paper does not establish a uniform FLOP optimality baseline that applies directly to arbitrary exact spectral implementations. Constant FLOP counts for a finite number of approximate operations in practice cannot be used directly as the basis for comparison in this exact model.

When comparing resource vectors, distinguish the individual sample count $BT$ for a sample-average implementation from the number of spectral transformations. Increasing the batch size may reduce the iteration count without reducing the total sample count. Do not combine $T$ from one scheme, $B$ from another, and the cost of a spectral approximation from a third. Count separately any extra gradient or function evaluations used to check a stopping condition.

## 4. Scoring on Independent Dimensions

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Strength of assumptions | 0 The same guarantee requires strictly stronger conditions than the baseline, with no offsetting advantage. | 10 The conditions are equivalent, or it is proved that neither set of conditions includes the other and that their scopes of applicability trade off. | 20 Weaken a loss, rank or conditional-oracle assumption on a strictly larger domain with the same guarantee for all permitted spectral scalings. | 30 Prove the admissibility boundary for the registered theorem, including weaker substitute conditions at the same information and budgets. |
| B | Bound | 0 Under conditions where both results apply and for the same nuclear norm guarantee, the full parameter dependence is weaker than the baseline’s. | 10 The bounds are equivalent, or it is proved that neither dominates the other across parameter ranges. | 20 Strictly sharpen the full bound on average expected true-gradient nuclear norm, including initialization and residual noise, with no offset in another parameter. | 30 Attain a matching worst-case limit on that metric for the registered exact update over the allowed tuning and spectral-scaling range. |
| C | Computational cost | 0 At the same accuracy and under compatible guarantees, the baseline dominates the full resource vector. | 10 Costs are equivalent, or a trade-off among samples, spectral transformations, arithmetic, or memory has been proved. | 20 At matched accuracy reduce batch calls, samples when priced, exact spectral work, arithmetic or storage without increasing another scored resource. | 30 Attain the lowest full cost or a proved optimal tradeoff among those resources under the same oracle and spectral computation model. |

For comparisons of order, ignore universal multiplicative constants and retain the logarithms. Assess a compensating loss in another parameter range over the full claim.

Compare assumptions while holding the guarantee fixed, bounds under conditions where both results apply, and costs at the same target accuracy under compatible guarantees. The dimensions are independent. For example, a slower bound under weaker assumptions may receive different scores for assumptions and for the bound.

An item may earn zero after the submission passes eligibility. A result at reference strength with its own valid proof earns the registered parity score.

## 5. Scope of Optimality

An optimality proof must specify the expected nuclear norm of the true gradient as the metric, the class of single-matrix smooth nonconvex problems with lower-bounded objectives, the fixed spectral update and its permitted parameter and spectral scaling ranges, the conditional stochastic oracle, the ranges of $\epsilon$ and other parameters, and any constants or logarithmic factors that may be ignored. Optimality of computational cost also requires specifying which resources are counted and the computational model for the spectral transformation.

An admissible subclass of hard instances may be used to establish a lower bound. A lower bound proved only for a particular $\mu$, $\gamma$, rank, or noise range does not automatically establish optimality over the entire range. A tight bound for the fixed update does not imply optimality among all optimization algorithms. Showing that an assumption cannot simply be removed does not rule out a weaker replacement. An error lower bound for approximate spectral transformations also cannot be used directly as a resource lower bound for all exact implementations.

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
