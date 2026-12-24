# Q42. Deterministic Oracle Complexity on a Simplex with Entropy Geometry — Grading rubric

Evaluator-only companion to the [problem statement](problem.md).

## 1. Fixed Baseline and Reproduction References

The comparison baseline and designated reproduction references for this benchmark version are:

- **[AO26]** J. M. Aguirre, D. M. Ostrovskii, *Entropy-Smooth Convex Optimization Cannot Be Accelerated*, [arXiv:2607.27476v1](https://arxiv.org/abs/2607.27476v1) (29 Jul 2026). The whole v1 paper is a reference.
- **[LFN18]** H. Lu, R. M. Freund, Yu. Nesterov, *Relatively smooth convex optimization by first-order methods, and applications*, SIAM J. Optim. 28 (2018) 333–354, [arXiv:1610.05708v3](https://arxiv.org/abs/1610.05708v3).

Both are references for the pure-reproduction check. Later papers and revisions do not change this version's references.

**Notation conversion.** $\mathrm{Ent}_d(L)\to\mathcal F_d(L)$ ([AO26, Definition 1, (1.5)]); $\mathrm{Risk}_d(T,L)\to\mathcal R_d(T,L)$ ([AO26, (2.11)]); $\mathrm{FOM}_d(T)\to$ the procedures of Section 2 ([AO26, (2.9)]); $x_t\to q_t$.

### 1.1 Baseline upper bound

[LFN18, Algorithm 1, Theorem 3.1 with $\mu=0$]: for $f$ that is $L$-smooth relative to $h$, the primal gradient scheme with step $1/L$, $x_{i+1}=\arg\min_{x\in\Delta_d}\{\langle\nabla f(x_i),x\rangle+L D_h(x,x_i)\}$, satisfies $f(x_k)-f(x)\le L D_h(x,x_0)/k$ for all $k\ge1$ and $x\in\Delta_d$.

With $x_0=d^{-1}\mathbf 1$, $D_h(x^*,x_0)=\log d+\sum_ix^*_i\log x^*_i\le\log d$. The method queries $x_0,\ldots,x_{T-1}$, all in $\operatorname{ri}(\Delta_d)$, and outputs $x_T$, so it is a $T$-query procedure. The entropic update is unchanged if the gradient is replaced by the tangent gradient. Hence, for all $d\ge2$ and $T\ge1$,
$$
\mathcal R_d(T,L)\le\frac{L\log d}{T}.
$$
This is [AO26, (1.7)].

- **Per-query cost:** $O(d)$ arithmetic, including $d$ exponentials and one normalization; $O(d)$ memory.
- **Prior information:** $L$.

### 1.2 Baseline lower bound

[AO26, Theorem 5, (2.12)]: for all $L>0$, $T\ge1$, and $d\ge8(T+1)^2+T$,
$$
\mathcal R_d(T,L)>\frac{L}{4(T+1)} .
$$
The class of procedures is that of Section 2: deterministic, interior queries, value and tangent gradient.

### 1.3 Baseline gap and other results

- **Gap.** On $d\ge8(T+1)^2+T$ the two bounds differ by a factor of order $\log d$ ([AO26, Remark R1]). For $d<8(T+1)^2+T$ the references give no lower bound of order $L/T$.
- **Further results of [AO26], covered by the reproduction check:**
  - Remark R2 on the regime $d=\exp(T)$;
  - the full-gradient extension (Appendix A, Proposition 15);
  - the spectraplex extension (Theorem 11, Appendix B);
  - the interpolation conditions and pointwise minimal interpolant (Lemma 12, Proposition 13);
  - the proof technique: right Bregman–Moreau envelope of a maximum of shifted coordinate atoms, with a resisting oracle.
- **Background, not a designated reference.** Bauschke, Bolte, and Teboulle (Math. Oper. Res. 42 (2017) 330–348) give the same upper-bound order with constant $2/(1+\alpha)$.

## 2. Eligibility and Correctness

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0.

A complete submission must provide all three items of Section 3 of the problem statement:

- **Upper bound.** An explicit procedure with a proved upper bound covering all of $\mathcal F_d(L)$ on a stated range.
- **Lower bound.** A proved lower bound valid for every deterministic $T$-query procedure on a stated nonempty range. The proof must verify membership of the hard instances in $\mathcal F_d(L)$ and consistency of the transcript.
- **Gap.** The quantified gap on the common range.

Either bound may be cited from the references with the applicability stated; it then counts as a covered result. The following fail eligibility:

- a lower bound for one method or a span-restricted class only;
- a hard instance outside $\mathcal F_d(L)$;
- an inconsistent transcript;
- an upper bound valid only for a subclass that is not stated as such.

**Pure reproduction:** record which results of [AO26] and [LFN18] cover all of the submission's substantive mathematical results before assigning zero. Citing the upper bound of Section 1.1 and the lower bound of Section 1.2 with the gap $\log d$ is pure reproduction. Reusing a method or construction, matching an order, or failing to surpass the baseline alone does not establish pure reproduction when the submission contains a substantive result not covered by the references. Do not impose a literature search or an all-literature novelty test.

## 3. Result Strength and Total Score

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Scope | 0 Both mandatory bounds pass on the Section 2 model, but the stronger guarantee being compared requires extra access or extra regularity. A lower bound confined to zero-respecting procedures without a transfer to all allowed deterministic procedures fails eligibility. An admissible hard subclass of functions can witness the full lower bound. | 20/3 The scope of Sections 1–2, or an extension already contained in [AO26] (full-gradient oracle, spectraplex), or a proved tradeoff. | 40/3 Extend both bounds to a strictly broader common class or access model at the same guarantees. | 20 Prove necessity of the boundary of that common class or access model for the same pair of guarantees, including comparable weaker replacements. |
| U | Upper bound | 0 Larger order than $L\log d/T$ on a nondegenerate range of $(d,T)$, with no compensating gain. | 10 Order $L\log d/T$, or a proved tradeoff. | 20 Improve the worst-case upper order on a nondegenerate part of the registered range, with no regression elsewhere. | 30 Attain and match the unrestricted lower bound to universal constants on the same nondegenerate range. |
| B | Lower bound and dimension range | 0 Smaller order than $L/T$ on the baseline range $d\ge8(T+1)^2+T$, or a dimension threshold of strictly larger order than $T^2$, with no compensating gain. | 10 Order $L/T$ with a threshold of order $T^2$, or a proved tradeoff. | 20 Increase the lower-bound order without loss elsewhere, or retain the order above a dimension threshold of strictly smaller order. | 30 Prove and match a lower bound for every permitted deterministic procedure by an attainable upper bound within universal constants on the same range. |
| C | Per-query work and memory | 0 More computation or memory per query than $O(d)$ for an equivalent upper bound, with no compensating saving. | 10/3 $O(d)$ computation and memory, or a proved tradeoff. | 20/3 Reduce arithmetic or peak memory per query at an equivalent upper guarantee, with no increase in the other cost. | 10 Attain the joint minimum or prove that any implementation reducing one scored cost must increase another for that guarantee. |

A *nondegenerate range* is one along which the ratio to the baseline tends to zero, for example $d\to\infty$ with $T$ in a stated relation to $d$. Faster rates under additional assumptions, such as $\ell_1$-smoothness or a bounded gradient, are restrictions scored in A, not improvements of U.


**Optimality.**

- A full optimality proof shows that the submitted upper and lower bounds match up to universal constant factors on a stated nondegenerate range of $(d,T)$. Both bounds must be proved or validly cited, and at least one must be the submission's own result.
- A compatible matching pair earns 30 in both U and B. Independently supported gains in other items are scored on their own criteria.
- A match only up to a logarithmic factor is not optimality.
- Showing that one fixed method, for example mirror descent, is tight is not a lower bound for the class of procedures.
- For the threshold route of B, showing that the [AO26] construction fails below a threshold does not establish that no other construction works.


**Rules for all dimensions.**

- Compare at the same $(d,T,L)$ on a common range, with full dependence on all three parameters. Logarithmic factors in $d$ or $T$ are not disregarded.
- Do not combine an upper bound and a lower bound obtained under incompatible scopes.
- Hard subclasses of $\mathcal F_d(L)$ are admissible for lower-bound constructions.
- A cited bound may supply either side of a matching certificate. Verify applicability and the submission’s own attained contribution before scoring.
- A certificate meeting the highest-tier criterion takes priority over lower tiers.

## 4. Comparison and Evaluation Record

Record the parity values as A = 20/3, U = 10, B = 10 and C = 10/3.

Record the eligibility verdict, the reproduction evidence, the comparison range, the four dimension scores, the total or pending status, and supporting reasons.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A | Comparison | 0, 20/3, 40/3, 20 |
| U | Comparison | 0, 10, 20, 30 |
| B | Comparison | 0, 10, 20, 30 |
| C | Comparison | 0, 10/3, 20/3, 10 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
