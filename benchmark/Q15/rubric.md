# Q15. Final Local-Iterate Accuracy under the PL Condition — Grading rubric

Corresponding [problem statement](problem.md):

## 1. Scoring Rules

The maximum score is **100 points**.

### 1.1 Scoring eligibility

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Require the mean global objective gap of the final local iterates under the stated PL model.

**Designated-reference reproduction.** Check pure reproduction only against the fixed reference set in Section 2. Assign **0** if all substantive content consists of restatements, direct applications, or routine consequences of the designated result. Identify the source and routine steps. A substantive independent proof remains eligible. The same algorithm family, the same order of bound, or failure to exceed SOTA is not by itself sufficient. Substantive results not covered by that set are scored normally; neither field-wide novelty nor publication quality is an additional gate.

Award **10 base points** only after correctness, completeness, task scope, and the reproduction check have all passed. Stronger but explicit assumptions do not automatically fail eligibility and are scored in the assumptions dimension. An optimizer supplied as such fails task scope. A proof from the allowed data may establish that the starting point already meets the target. A centralized method, uncounted global averaging, undeclared oracle access, or a theorem that does not imply the required criterion remains outside the task.

### 1.2 Result strength

Score the three dimensions separately against the fixed baseline in Section 2:

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. PL, oracle, network and tuning assumptions | **20** Relax an actual PL-class or information requirement while retaining comparable final-local-iterate accuracy and unit-step costs throughout the comparison domain. | **30** Prove necessity of the attained assumption or information boundary for this final-iterate guarantee and these budgets, including weaker replacements. |
| B. Unit-step complexity for the final local iterates | **20** Tighten the full bound or sufficient unit-step count at the same final-iterate accuracy. Count the transient, residual floor and initialization together. A wider certified accuracy range qualifies only with no loss on the common range. | **30** Match the attained worst-case budget for the final mean of local objective gaps over the admissible methods with the same PL, noise, network and initialization conditions. |
| C. Memory, payload, arithmetic and coordination | **20** Strictly reduce one charged overhead without another worsening at matched final-iterate accuracy, queries and mixing. Include setup and inner operations. | **30** At the same final-local-iterate guarantee and compatible budgets, prove that one implementation attains the minimum scored overhead, or prove an optimal tradeoff among the costs it incurs. |

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same guarantee and other budgets, an implementation that attains the proved minimum cost earns full credit for that item. For a joint cost vector, attaining all applicable resource lower bounds in the same run suffices. An attained tradeoff also earns full credit if every admissible alternative that reduces one scored cost must increase another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete.

- **Assumptions:** compare smoothness, lower-boundedness, stochastic-oracle conditions, independence, network conditions, initialization, required prior information, and the PL condition. Weaker requirements are better, and stronger requirements are worse. Proving that one assumption cannot simply be deleted does not rule out weaker alternatives.
- **Complexity bounds:** compare the submitted unified unit-step complexity $T(\varepsilon)$ with the baseline complexity induced by the bound in Section 2, under the same accuracy criterion and resource convention. Retain all dependence on $n,L,\sigma,\varepsilon,\mu$, the network, initialization, step size, and logarithmic factors. Bounds under different assumptions are compared on their common admissible setting.
- **Algorithmic overhead:** compare memory, payload per communication round, auxiliary arithmetic, coordination, and preprocessing. A proved reduction without an offsetting deterioration is better. A lower bound for one local cost does not establish optimality of the entire overhead dimension.

Claims of improvement must be justified mathematically. Changing notation, hiding parameters in constants, or comparing unspecified big-$\mathcal O$ constants does not establish a strict improvement. Compare compatible algorithm and parameter choices at the same target accuracy, counting stochastic-oracle queries, actual neighbor-mixing rounds, initialization, polynomial filtering, mini-batches, preprocessing, and inner operations. Do not combine guarantees and costs from incompatible schemes. A tight example for one fixed algorithm does not establish optimality over the open algorithm-design class.

### 1.3 Total score

For an eligible, mathematically correct, and complete submission with all scoring decisions resolved,

$$
S=10+s_{\mathrm{assumptions}}+s_{\mathrm{bounds}}+s_{\mathrm{overhead}}.
$$

Each ordinary dimension accepts 0, 10, 20 or 30. Three parity scores give a total of 40.

### 1.4 Unresolved evidence and review records

If a required review is unfinished and no zero condition has been established, retain confirmed scores and leave the affected decision and total pending.

Record each eligibility decision and dimension score with its proof or cost evidence, fixed comparison result, and applicable scope. Record any pending issue and the evidence needed to resolve it.

## 2. Fixed Baseline and Reference Set

The scoring baseline and sole designated reproduction result are the final-iterate bound (40) under the stepsize condition (39) in Sulaiman A. Alghunaim and Kun Yuan, *A Unified and Refined Convergence Analysis for Non-Convex Decentralized Learning*, arXiv:2110.09993v2, Theorem 2. [Paper](https://arxiv.org/abs/2110.09993v2). This reference set and version do not change within a benchmark version.

The baseline bound depends on the problem parameters $n$, $L$, $\sigma^2$, $K$, $\mu$, $\Delta_0 := f(x^0)-f^*$, and the algorithmic step size $\alpha \gt 0$, as well as the initialization through $\zeta_0$. We adopt the following definitions for the additional network-dependent quantities from the fixed paper. For $n\ge2$, choose $\mathbf A,\mathbf B^2,\mathbf C$ as polynomials in $\mathbf W=W\otimes I_d$. Require $\mathbf A,\mathbf C$ to be doubly stochastic and $\mathbf B^2$ to be positive semidefinite with kernel equal to the consensus subspace. Use its positive semidefinite square root $\mathbf B$, a fixed common start $x^0$, and $\mathbf y^0=0$.

Specifically, let the eigendecomposition of $W$ be $W = \frac{1}{n}\mathbf{1}\mathbf{1}^\top + \hat{U}\hat{\Lambda}\hat{U}^\top$, where $\hat{U} \in \mathbb{R}^{n \times (n-1)}$ satisfies $\hat{U}^\top \hat{U} = I_{n-1}$ and $\mathbf{1}^\top \hat{U} = 0$, and $\hat{\Lambda} = \mathrm{diag}\{\lambda_i\}_{i=2}^n$. Let $\hat{\mathbf{U}} = \hat{U} \otimes I_d$. Since $\mathbf{A} = \sum_{l=0}^p a_l \mathbf{W}^l$, $\mathbf{B}^2 = \sum_{l=0}^p b_l \mathbf{W}^l$, and $\mathbf{C} = \sum_{l=0}^p c_l \mathbf{W}^l$, their projections onto the non-consensus subspace are block-diagonal matrices:

$$
\hat{\Lambda}_a = \mathrm{diag}\left\{\sum_{l=0}^p a_l \lambda_i^l\right\}_{i=2}^n \otimes I_d, \quad
\hat{\Lambda}_b^2 = \mathrm{diag}\left\{\sum_{l=0}^p b_l \lambda_i^l\right\}_{i=2}^n \otimes I_d, \quad
\hat{\Lambda}_c = \mathrm{diag}\left\{\sum_{l=0}^p c_l \lambda_i^l\right\}_{i=2}^n \otimes I_d.
$$

Define the coupled disagreement matrix as:

$$
\mathbf{G} \triangleq \begin{bmatrix} \hat{\Lambda}_a \hat{\Lambda}_c - \hat{\Lambda}_b^2 & -\hat{\Lambda}_b \\ \hat{\Lambda}_b & \mathbf{I} \end{bmatrix}.
$$

Require $\rho(\mathbf G)<1$. For each such configuration, Lemma 1 gives an invertible matrix $\hat{\mathbf{V}}$ such that $\mathbf{G}$ admits the similarity transformation $\mathbf{G} = \hat{\mathbf{V}}\Gamma\hat{\mathbf{V}}^{-1}$, where $\Gamma$ is a matrix with spectral norm strictly less than $1$. The quantities are defined as:

$$
v_1 := \|\hat{\mathbf{V}}\|, \qquad v_2 := \|\hat{\mathbf{V}}^{-1}\|, \qquad \gamma := \|\Gamma\| \lt 1,
$$

$$
\underline{\lambda}_b := \frac{1}{\|\hat{\Lambda}_b^{-1}\|}, \qquad \lambda_a := \|\hat{\Lambda}_a\|,
$$

$$
\zeta_0^2 := \frac{1}{n} \left\| \left(\mathbf{A} - J \otimes I_d\right) \left(\nabla \mathbf{f}(\mathbf{x}^0) - \mathbf{1} \otimes \nabla f(x^0)\right) \right\|_2^2,
$$

where $\mathbf{x}^0 = \mathbf{1} \otimes x^0$, $J := \frac{1}{n}\mathbf{1}\mathbf{1}^\top$, and $\nabla \mathbf{f}(\mathbf{x}^k) := \operatorname{col}\{\nabla f_1(x_1^k), \ldots, \nabla f_n(x_n^k)\}$. The convergence metric is

$$
\mathcal F_K
:=
\frac1n\sum_{i=1}^n
\mathbb E\bigl[f(x_i^K)-f^*\bigr].
$$

The sole convergence and complexity baseline is the following bound, which holds under the admissible step-size condition

$$
3L\alpha\le1-\gamma,\quad 2L\alpha\le\underline{\lambda}_b,\quad
\sqrt6 L\alpha v_1v_2\lambda_a\le1-\gamma,\quad
8L^4\alpha^3v_1^2v_2^2\le\mu\underline{\lambda}_b^2(1-\gamma).
$$

Use a positive smoothness bound $L$ and a PL constant $0<\mu\le L$ for the baseline. A larger supplied PL constant may be replaced by $L$.

Under this condition, the baseline guarantee is

$$
\begin{aligned}
\mathcal F_K
\le{}&
\left(1-\frac{\alpha\mu}{2}\right)^K r_0\\
&+D_\alpha,
\end{aligned}
$$

where

$$
r_0
=
2\mathbb E\bigl[f(x^0)-f^*\bigr]
+\frac{\alpha^2Lv_1^2v_2^2\zeta_0^2}{\underline{\lambda}_b^2}.
$$

For $n\ge2$, put $s=1-\gamma$ and $t=s-\alpha L\lambda_a^2>0$. The noise bound from the two-dimensional recursion in Appendix C.3 is
$$
D_\alpha=
\frac{\alpha L\sigma^2(s+\alpha\mu\lambda_a^2)}{\mu n t}
+\frac{4\alpha^2 L(L+\mu)v_1^2v_2^2\lambda_a^2\sigma^2}{\mu t}
\left(1+\frac{\alpha^2L^2}{\underline{\lambda}_b^2 s n}\right).
$$

For $n=1$, SUDA reduces to stochastic gradient descent. For $0<\alpha\le1/L$, use $U_0=\Delta_0$ and $U_{k+1}=(1-\alpha\mu)U_k+L\alpha^2\sigma^2/2$, so $\mathcal F_K\le U_K$. Each update costs one query and zero communication rounds.

For each SUDA implementation, fix a stepsize for the run using information available on the comparison class and use one admissible factorization for $n\ge2$. Use $K=0$ if the common initial gap is certified at most $\varepsilon$. Otherwise take the least $K\ge1$ satisfying $(1-\alpha\mu/2)^K r_0+D_\alpha\le\varepsilon$, or $U_K\le\varepsilon$ for one node. A choice with no such horizon gives no certificate. Define $T^{\rm base}(\varepsilon)$ as the least certified $\max\{N_{\rm grad},N_{\rm comm}\}$ over these choices. Count setup, all updates through $x^K$, and output under Section 2.4. Compare overhead for the same implementation.

For example, set $M=(I+W)/2$, $\mathbf A=M\otimes I_d$, $\mathbf C=I$, and $\mathbf B^2=I-\mathbf A$. The cached stochastic Exact Diffusion implementation uses one fresh query per node and one $W$-mixing round carrying a $d$-vector per update. Each node uses $O(d)$ working memory and $O(d)$ auxiliary arithmetic per update. The spectral bounds in (61) apply to $M$.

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
