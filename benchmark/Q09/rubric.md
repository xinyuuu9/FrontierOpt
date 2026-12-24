# Q09. Decentralized Matrix Optimization with Muon Updates — Grading rubric

Corresponding [problem statement](problem.md).

The fixed comparison baseline for this benchmark version is the basic, non-accelerated result in [DeMuon, arXiv:2510.01377v2](https://arxiv.org/html/2510.01377v2). Other literature may provide context.

## 1. Mathematical correctness and task compliance — 10 points

- **Total score of 0.** An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. A missing mandatory requirement or confirmed pure reproduction of the designated reference also gives a total of 0. Disregard harmless, unambiguous typos.
- **10 base points.** After those checks, award the base score for a correct, complete algorithm and proofs covering the full problem class, both vanishing bounds, and all required costs. Weaker rates remain eligible.

**Errors in comparisons.** Check the statement about the other method with the variants, conditions and cost units actually claimed. A confirmed substantive error in any comparison gives a total of 0.

In particular, retain the exact matrix-sign average update, the stated causal oracle and directed-edge access, the uniform per-iteration oracle/communication budgets, a deterministic almost-sure consensus bound, and both vanishing guarantees without explicit dimension factors beyond noise and initialization quantities. The mandatory guarantees cover correlated same-stage errors and the stated unconditional second-moment model. An eligible submission may score below the improvement tiers.

Use DeMuon v2 alone for the reproduction check. Identify the results in that paper that cover all substantive mathematical results in the submission before assigning zero on this ground. Reusing an algorithm, matching a rate, or failing to improve the baseline is insufficient on its own. Keep incomplete eligibility or comparison reviews pending.

## 2. Result strength — 90 points

Score each row independently after eligibility. The six parity scores plus the base score total 40. Use the joint tuning, reference quantities and parameter range in §3.

| Row | Metric | Uncompensated loss | Parity | Strict net improvement | Attained and proved optimum |
|---|---|---:|---:|---:|---:|
| A | Admissible assumptions and information used for tuning | 0 | 10 | 20 | 30 |
| B1 | Complete stationarity bound for $S_K$ | 0 | 5 | 10 | 15 |
| B2 | Complete deterministic, almost-sure uniform consensus bound for $C_K$ | 0 | 5 | 10 | 15 |
| C1 | Queries per agent and total queries over the network | 0 | 10/3 | 20/3 | 10 |
| C2 | Sequential one-hop rounds, scalar transmissions per edge and across the network | 0 | 10/3 | 20/3 | 10 |
| C3 | Cumulative arithmetic and peak live storage per agent | 0 | 10/3 | 20/3 | 10 |

Check attainment and optimality first. A matching limit must apply to every admissible method or protocol on the row's class, metric, budgets, parameter range and comparison scale. A worst-case lower bound may use a legal hard subclass. Established theorems can supply the limit when their hypotheses and transfer are justified. An omitted optimality argument earns no optimality credit. Apply §1 to any argument actually asserted.

A strict improvement preserves the complete comparison on the common domain and improves it on a nontrivial range. Compare quantitative orders up to universal constants independent of the problem parameters. Equivalence, a proved tradeoff without dominance, and a completed comparison with undetermined ordering each earn parity. Record which applies. While the evidence is still being checked, leave the affected row and total pending.

**A.** Compare assumptions and tuning inputs at the same joint guarantee and budgets. Award 20 for a strict enlargement of the proved problem class or a strict reduction in required prior information without a loss elsewhere. Award 30 for an attained sufficient class or information set with a proof of its necessary boundary against all comparable weakenings. The mandatory theorem covers the full stated noise model, including correlated errors at the same stage. Distinguish information needed to run the method from quantities used only in the proof.

**B1 and B2.** Compare each full bound on its own, including dependence on $K,N,L_*,\sigma,\lambda$, initialization, transient terms and the horizon from which it holds. A strictly smaller validity threshold can earn 10 in the affected row if the bound is equally strong where both apply and the wider range gives a genuine gain. Verify this for each row. A reduction in elapsed time alone establishes neither inequality. Award 15 for attaining and proving the limit of the complete bound in that row. A node-count result confined to a narrower noise subclass can support the full-row conclusion only through a justified transfer.

**C1, C2 and C3.** At the same $(\varepsilon_s,\varepsilon_c)$ compare actual resource counts for one execution, from initialization through its certified horizon. Count any inner work, relaying or aggregation. A shorter sufficient horizon can change total costs. Verify the counts for that run, including any offsetting per-iteration work and the required storage. Award 20/3 for a strict net saving in the row's complete cost vector. Award 10 if this implementation attains the minimum cost for the row, including the case in which it attains all component lower bounds simultaneously. Also award 10 for an attainable optimal tradeoff if every admissible alternative that reduces one component must increase another under the same guarantee and compatible remaining budgets. A lower bound for only one component supports the tier established for the whole row.

## 3. Baseline values

### Assumptions

- Nonconvex, heterogeneous local objectives; only the average objective is bounded below.
- Spectral-to-nuclear smoothness: $\|\nabla f_i(X)-\nabla f_i(Y)\|_*\le L_*\|X-Y\|$.
- Unbiased stochastic gradients with $\mathbb E[E_i^\top E_i]\preceq V^\top V$. Use the task's explicit adaptive conditional-unbiasedness convention and unconditional second-moment bound; no independence across agents is required.
- Fixed directed network with nonnegative, primitive, doubly stochastic $W$ and $\lambda=\|W-\mathbf1\mathbf1^\top/N\|<1$; common initialization.
- The baseline tuning uses $K,N,L_*,\|V\|_*,\Delta,\lambda$ or suitable declared bounds. No uniform heterogeneity or gradient bound is assumed.

Sources: [Assumption 1 and equation (4), line 209](sources.toml), [Theorem 3, line 318](sources.toml). The paper states $0<\lambda<1$; the current task permits $\lambda=0$ and makes adaptive sampling explicit. These task conventions earn no assumption-improvement bonus. Excluding task instances fails the mandatory-task gate rather than merely losing assumption points.

### Bounds

Use the task's stationarity and uniform consensus quantities:

$$
S_K=\frac1K\sum_{k=0}^{K-1}\mathbb E\|\bar g^{(k)}\|_*,
\qquad C_K=\max_{0\le k<K}\|D^{(k)}\|.
$$

Define

$$
\delta=1-\lambda,\quad \sigma=\|V\|_*,\quad
\Delta=f(X^{(0)})-f_{\mathrm{low}},\quad
L_\lambda=\left(1+\frac{2\sqrt N\lambda}{\delta}\right)L_*,
$$

$$
B_0=\left\|[\nabla f_1(X^{(0)});\ldots;\nabla f_N(X^{(0)})]\right\|_*,
$$

where the semicolons denote vertical stacking. For $\sigma,\Delta>0$ and

$$
K\ge K_0:=\max\left\{1,\left\lceil\frac{4\delta\Delta L_\lambda}{\sigma^2}\right\rceil\right\},
$$

the baseline gives, under one joint tuning,

$$
S_K\le A K^{-1/4}+B K^{-1/2},\qquad C_K\le D K^{-3/4},
$$

$$
A=\frac{18\sqrt{N\sigma}(\Delta L_\lambda)^{1/4}}{\delta^{3/4}},\qquad
B=4\lambda\sqrt{N\Delta L_\lambda}
+\frac{8B_0\sigma}{\delta^{3/2}\sqrt{\Delta L_\lambda}},\qquad
D=\frac{\lambda\Delta^{3/4}}{\sqrt\sigma(\delta L_\lambda)^{1/4}}.
$$

Compare the displayed bounds for $\sigma,\Delta>0$ and $0<\lambda<1$.

Sources: [Theorem 3, line 318](sources.toml) and its explicit coefficients in [Appendix C.3, line 1038](sources.toml).

### Algorithmic costs

Let $r=\min(m,n)$, $\mathcal E_W$ be the non-self edges used by $W$, and $d_i^{\mathrm{in/out}}$ their degrees.

Per iteration, the baseline uses one gradient query and one exact matrix-sign evaluation per agent, plus two sequential one-hop exchanges carrying one $m\times n$ matrix per edge each. The scoring table gives the resulting total costs; arithmetic excludes oracle internals.

Define $K_{\mathrm{ref}}$ as the smallest integer $K\ge K_0$ for which the displayed baseline bounds meet both targets $S_K\le\varepsilon_s$ and $C_K\le\varepsilon_c$. Multiply iteration costs by this horizon and include $O(mn)$ initialization work per agent; memory is a peak cost. Compare with the candidate's certified costs for the same targets, including all initialization and inner work.

Compare costs in the same nondegenerate regime. Report candidate endpoint costs as required by the task; the displayed reference does not define endpoint costs.

Source: direct counts from [Algorithm 1, line 254](sources.toml). Arithmetic and memory are implementation estimates using a shared idealized exact dense-SVD model and streaming aggregation, not complexity theorems stated in the paper.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| STR_ASSUMPTIONS | Comparison | 0, 10, 20, 30 |
| STR_STATIONARITY | Comparison | 0, 5, 10, 15 |
| STR_CONSENSUS | Comparison | 0, 5, 10, 15 |
| STR_ORACLE | Comparison | 0, 10/3, 20/3, 10 |
| STR_COMMUNICATION | Comparison | 0, 10/3, 20/3, 10 |
| STR_COMPUTATION_MEMORY | Comparison | 0, 10/3, 20/3, 10 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
