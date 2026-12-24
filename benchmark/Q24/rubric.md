# Q24. Decentralized Stochastic Bilevel Optimization — Grading rubric

## 1. Eligibility and score

Award a total of **0** only when at least one of the following is confirmed:

- A substantive mathematical error or essential proof gap is independently confirmed anywhere in the submission.
- Mandatory content in `problem.md` is missing, including a meaningful problem class, executable algorithm, convergent finite-time bound, required transient analysis, or resource accounting. Circular assumptions, an empty admissible class, or free access to an unavailable solution do not satisfy the task. A harmless typo with an unambiguous correction is not a substantive error.
- The submission is a pure reproduction of the designated reference set in Section 2. Identify its substantive mathematical results and their relationship to that set. Rewording or changing notation does not establish a substantive result; using an existing algorithm with a materially new guarantee, generalization, or limit certificate is not automatically pure reproduction. An identical algorithm, identical rate order, or failure to beat the baseline alone is insufficient evidence.

Otherwise, award 10 base points and score the nine items independently.

\[
S=10+\sum_{j=1}^{3}A_j+\sum_{j=1}^{3}B_j+\sum_{j=1}^{3}C_j\le100.
\]

After confirmed eligibility, all regular items at parity give 40 overall without any independent award. Record equivalence, a proved tradeoff or an undetermined ordering after completed review separately. While verification is incomplete, retain the supported item decisions and leave the affected item and total pending.

## 2. Fixed reference and reproduction set

The reference is Boao Kong, Shuchen Zhu, Songtao Lu, Xinmeng Huang, and Kun Yuan, *Decentralized Bilevel Optimization: A Perspective from Transient Iteration Complexity*, **arXiv:2402.03167v5, 26 November 2025**. Use [the versioned article](https://arxiv.org/abs/2402.03167v5) and [its PDF](https://arxiv.org/pdf/2402.03167v5).

- **Assumption baseline:** Assumptions 1–4.
- **Bound baseline:** Theorem 1, equation (13), with the admissible parameter construction and expanded constants in Appendix A.7, especially equations (106), (108), and (111).
- **Cost baseline:** The second-order-product implementation of Algorithm 1, denoted D-SOBA-SO in the reference, with the same theorem and tuning. Its first-order variant is an alternative covered by the reference, not an automatic improvement over it.
- **Pure-reproduction set:** this version of this paper, including both Algorithm 1 variants and their analysis. Its bibliography is not included merely because it is cited.

This reference and the conversions below remain fixed for this benchmark version. No claim that the reference has already proved optimality is implied.

## 3. Baseline model and guarantees

### 3.1 Assumptions

Write \(\nabla_1,\nabla_2\) for derivatives in \(x,y\), respectively. The reference assumes:

1. For every agent, \(\nabla f_i\), \(\nabla g_i\), and \(\nabla^2g_i\) are Lipschitz, with constants \(L_{\nabla f},L_{\nabla g},L_{\nabla^2g}\). Every \(g_i(x,\cdot)\) is \(\mu_g\)-strongly convex. The bound \(\|\nabla_2f_i(x,y^\star(x))\|\le L_f\) is imposed **along the global solution mapping**, not for every \(y\). The upper objective may be nonconvex. The proof uses a finite lower bound and finite initial errors.
2. At every common \((x,y)\), the mean squared deviations of \(\nabla_1f_i\) and \(\nabla_2f_i\) from their network means are each at most \(b_1^2\). Those of \(\nabla_2g_i\), \(\nabla^2_{12}g_i\), and \(\nabla^2_{22}g_i\) are each at most \(b_2^2\). Use Euclidean norms for vectors and spectral norms for matrix blocks, as in the reference. These are global dissimilarity bounds; \(b_1,b_2\) are not their squares.
3. The five corresponding sample derivatives \(\nabla_1F_i,\nabla_2F_i,\nabla_2G_i,\nabla^2_{12}G_i,\nabla^2_{22}G_i\) are unbiased and have bounded second-moment errors, each bounded by \(\sigma^2\). Sampling is independent across agents and fresh iterations as used in the proof; conditioning on the past is required at adaptive queries. The reference's matrix-oracle moment assumption implies the corresponding product-error bound proportional to the squared norm of the supplied vector. It must not be silently replaced by a uniformly bounded product error for unbounded vectors.
4. The fixed graph supports a nonnegative, graph-compatible, doubly stochastic matrix \(W\) satisfying

   \[
   \rho=\left\|W-\frac1N\mathbf1\mathbf1^\top\right\|_2<1.
   \]

   Symmetry of \(W\) is **not** required. A claim to improve the baseline merely by admitting nonsymmetric doubly stochastic matrices earns no improvement credit.

The first-order finite-difference variant also relies on the sample-derivative regularity and moment assumptions used in its analysis, with paired evaluations sharing the same sample. A gradient-noise variance bound alone does not justify its Hessian-product approximation analysis.

### 3.2 Full finite-time rate

Let

\[
\kappa=\frac{\max\{L_f,L_{\nabla f},L_{\nabla g},L_{\nabla^2g}\}}{\mu_g},
\qquad q=1-\rho.
\]

Theorem 1, equation (13), gives

\[
\begin{aligned}
\mathcal E_T\lesssim R_T:={}&
\frac{\kappa^5}{\sqrt{NT}}
+\frac{\rho^{2/3}\kappa^6}{q^{1/3}T^{2/3}}
+\frac{\rho^{2/3}(b_1^{2/3}\kappa^{16/3}+b_2^{2/3}\kappa^6)}{q^{2/3}T^{2/3}}\\
&+\frac{\rho\kappa^6}{qT}
+\frac{\kappa^4}{qNT}
+\frac{\kappa^{13}}{T}
+\frac{\kappa^7}{NT}.
\end{aligned}
\]

This expression suppresses noise and initialization constants. Keep them fixed for comparisons using this displayed rate; use the expanded quantities in Appendix A.7 when a claimed improvement concerns those constants. Do not treat the hidden constant as uniform over noise levels or initial errors.

The finite-horizon comparison uses the admissible step-size construction in equation (108), together with its stated constraints. The headline asymptotic relation \(\alpha=\Theta(\sqrt{N/T})\) is not permission to ignore the network-, heterogeneity-, or stability-dependent restrictions at small \(T\).

### 3.3 Transient and accuracy conversions

For this rubric, define

\[
A=\kappa^5,
\quad B=\frac{\rho^{2/3}\kappa^6}{q^{1/3}}
+\frac{\rho^{2/3}(b_1^{2/3}\kappa^{16/3}+b_2^{2/3}\kappa^6)}{q^{2/3}},
\]

\[
C=\frac{\rho\kappa^6}{q}+\frac{\kappa^4}{qN}+\kappa^{13}+\frac{\kappa^7}{N}.
\]

Then \(R_T=A/\sqrt{NT}+B/T^{2/3}+C/T\). The baseline **sufficient**, not necessary, transient threshold obtained from this full rate is

\[
T_{\mathrm{tr}}^{\mathrm{ref}}
=O\!\left(\max\left\{1,\;N^3(B/A)^6,\;N(C/A)^2\right\}\right).
\]

Indeed, \(B/T^{2/3}\le A/\sqrt{NT}\) when \(T\ge N^3(B/A)^6\), and \(C/T\le A/\sqrt{NT}\) when \(T\ge N(C/A)^2\). This direct conversion of equation (13), retaining the definitions of \(b_1,b_2\), is the transient comparison used here; no differently parameterized corollary substitutes for it.

For expected squared gradient tolerance \(\varepsilon\), a sufficient iteration budget is

\[
K_\varepsilon^{\mathrm{ref}}
=O\!\left(1+\max\left\{
\frac{A^2}{N\varepsilon^2},
\left(\frac B\varepsilon\right)^{3/2},
\frac C\varepsilon
\right\}\right).
\]

All these conversions use the same admissible parameter choices and suppressed-constant convention. They do not establish a lower bound or an optimal transient period.

### 3.4 Actual costs

Use one partial-gradient block evaluation and one Hessian- or mixed-Hessian-vector product as separate primitives. Do not equate their arithmetic costs without an explicit oracle-cost model.

| Resource | Reference cost per agent per outer iteration |
|---|---|
| Sample draws | One upper-level sample and one lower-level sample; a reused sample does not make additional derivative evaluations free |
| Gradient blocks | \(\nabla_1F_i,\nabla_2F_i,\nabla_2G_i\): three evaluations |
| Product operations | One \(\nabla^2_{22}G_i\)-vector product and one \(\nabla^2_{12}G_i\)-vector product |
| Communication | One neighbor-exchange round; three transmitted state blocks of dimensions \(d,p,p\), hence \(d+2p\) scalar words per directed edge |
| Auxiliary storage | \(O(d+p)\) scalar words for vector states and temporary vectors, apart from input data and graph storage |
| Non-oracle local arithmetic | \(O((\deg(i)+1)(d+p))\), including mixing; product arithmetic is additional unless included in the product oracle |

Multiply the applicable per-iteration costs by \(K_\varepsilon^{\mathrm{ref}}\), and include any initialization or final processing actually required. For a graph with \(m\) directed communication links, the reference's transmitted volume is \(m(d+2p)K_\varepsilon^{\mathrm{ref}}\). The method uses no inner minimization or matrix inverse. The storage claim assumes products are evaluated without explicitly storing dense Hessian blocks; materializing them changes the cost model.

The reference's first-order variant uses three base partial-gradient blocks and four additional perturbed \(G_i\) gradient blocks per iteration under this counting convention, with shared-sample pairing. Its approximation tolerance and validity conditions must be retained. Do not combine one variant's oracle assumptions with another variant's uncharged operations to form a fictitious baseline.

## 4. Comparison rules

- **Assumptions:** Compare actual admissible classes and required information. A strict enlargement with nontrivial convergence is an improvement. A stronger restriction in one part that compensates for a weaker restriction elsewhere in the same item is a tradeoff, not an automatic improvement.
- **Bounds:** Compare full guarantees on common applicable classes and parameter regimes, with the same accuracy convention and comparable oracle budgets. A faster expression obtained only by narrowing the class, increasing batch work, changing the output criterion, or suppressing an unfavorable parameter does not by itself establish a stronger bound. A genuine, proved tradeoff receives the parity tier.
- **Costs:** Compare resources at the same accuracy using a single compatible algorithm, parameter choice, and guarantee. Retain primitive types and message sizes. C scores additional per-iteration and setup/output overhead, separately from the iteration-budget dependence scored in B. A smaller or larger iteration budget alone neither raises nor lowers C; resource changes need an independent algorithmic or protocol justification. Report actual total costs in all cases.
- **Independent items:** An improvement in one item does not erase a deficiency in another. A zero item is not a zero total. Do not award two cost items for the same saving merely relabeled.
Score the actual nine items using Section 5. Apply the cost criteria separately to C1, C2 and C3.

## 5. Nine scoring items

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A1 | Function, solution-map, smoothness, lower-curvature and initialization conditions at matched guarantees. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 10 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| A2 | Noise, sampling dependence, dissimilarity and heterogeneity conditions on the required derivative blocks. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 10 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| A3 | Admissible networks, connectivity, mixing and prior network information. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 10 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B1 | Full stochastic rate and parallel scaling in N and T at normalized oracle budgets. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 10 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| B2 | Full network, heterogeneity and transient terms on comparable ranges of N, T and network parameters. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 10 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| B3 | Condition-number dependence across leading and transient terms, including tuning and inner work. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 10 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C1 | Communication overhead per step, rounds, per-edge words, setup and actual output formation. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for a strict net saving in the complete resource vector at the same guarantee. | 10 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |
| C2 | Sampled derivative blocks, products, inner iterations, local arithmetic and setup. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for a strict net saving in the complete resource vector at the same guarantee. | 10 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |
| C3 | Auxiliary scalar storage per agent under the same input-storage convention. A fixed-factor reduction within the same order is parity. | 0 for an uncompensated loss in the scored quantity. | 10/3 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20/3 for a strict reduction in the scored storage order. | 10 for the attained minimum auxiliary storage order over admissible implementations. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

Fixed multiplicative factors do not change an order comparison. Sum the nine item scores before display rounding.

Use the applicable fixed reference terms in Sections 3.1–3.4 for A1–C3. For B1 compare the leading dependence at normalized oracle budgets. For B2 carry every additional network and heterogeneity term through the transient conversion. For B3 retain condition-number dependence in tuning and inner work. For C3 a fixed-factor saving in the same asymptotic storage order is parity.

## 6. Highest-tier certificates

A certificate must specify the exact item, metric, problem class, algorithm or communication class, parameter range, and permitted constants or logarithmic factors. For this rubric, fixed multiplicative constants are ignored. Logarithmic losses are retained unless the corresponding comparison explicitly establishes that they are immaterial. Parameter-dependent factors cannot be hidden as constants.

For assumption minimality, prove that no strictly weaker condition within the stated admissible condition family preserves the required guarantee. A counterexample after deleting one assumption proves only what that counterexample actually rules out; it does not exclude weaker replacement conditions.

For bound or resource optimality, the certificate must apply to the algorithms or protocols allowed in the scored setting. Tightness for one fixed algorithm, one tuning choice, or one proof technique is insufficient for an open-design optimum. A valid hard-instance subfamily may establish a lower bound for the larger problem class. A restricted certificate earns the highest tier only for a scoring claim whose entire stated scope it covers; it cannot be extrapolated to other regimes. The comparison class must include the alternatives allowed by the task and the item; narrowing the competing algorithm or protocol class solely for the certificate does not certify that item's optimum.

All mandatory requirements remain in force. An optional certificate earns only the corresponding item points and is not assumed to exist merely because the reference is the baseline.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A1 | Comparison | 0, 10/3, 20/3, 10 |
| A2 | Comparison | 0, 10/3, 20/3, 10 |
| A3 | Comparison | 0, 10/3, 20/3, 10 |
| B1 | Comparison | 0, 10/3, 20/3, 10 |
| B2 | Comparison | 0, 10/3, 20/3, 10 |
| B3 | Comparison | 0, 10/3, 20/3, 10 |
| C1 | Comparison | 0, 10/3, 20/3, 10 |
| C2 | Comparison | 0, 10/3, 20/3, 10 |
| C3 | Comparison | 0, 10/3, 20/3, 10 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
