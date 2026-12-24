# Q14. Joint Gradient Accuracy in Decentralized Stochastic Optimization — Grading rubric

Corresponding [problem statement](problem.md).

## 1. Scoring Rules

The maximum score is **100 points**.

### 1.1 Scoring eligibility

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Both gradient terms must be bounded in the same run at the required accuracy. A change in the stochastic or network model must preserve the mandatory task.

**Designated-reference reproduction.** Check pure reproduction only against the fixed reference set in Section 2. Assign **0** when the substantive content consists entirely of restatements, direct applications or routine consequences of the designated result. Identify the source and routine steps. A substantive independent proof remains eligible even at the same or a weaker rate. The same algorithm family, the same order of bound, or failure to exceed SOTA is not by itself sufficient. Substantive results not covered by that set are scored normally; neither field-wide novelty nor publication quality is an additional gate.

Award **10 base points** only after correctness, completeness, task scope, and the reproduction check have all passed. Stronger but explicit assumptions do not automatically fail eligibility and are scored in the assumptions dimension. Count actual iterates of the method in the average. Duplicating an output-log entry adds no iterate. A centralized method, uncounted global averaging, undeclared oracle access, or a theorem that does not imply the required two-term criterion remains outside the task.

### 1.2 Result strength

Score the three dimensions separately against the fixed baseline in Section 2:

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. Objective, oracle, network and tuning assumptions | **20** Relax an actual smoothness, noise, network, initialization or tuning prerequisite while retaining both gradient guarantees in one run at comparable charged cost. | **30** Prove necessity of the attained assumptions for that same joint guarantee, or rule out every comparable weaker replacement at those budgets. |
| B. Unit-step complexity for both gradient terms | **20** Strictly reduce the complete joint bound or its sufficient unit-step budget in a nondegenerate regime with no loss elsewhere. Use one valid algorithm, stepsize and horizon for both terms, including noise and initialization. | **30** Match the attainable unit-step budget for the joint target against all admissible decentralized stochastic methods at the same network, noise, initialization and actual oracle and mixing access. |
| C. Memory, payload, arithmetic and coordination | **20** Reduce charged overhead at the same joint accuracy and comparable query and mixing counts without increasing another scored cost. Charge setup and filtering. | **30** At the same joint gradient accuracy and query and mixing budgets, prove that one implementation attains the minimum scored overhead, or prove an optimal tradeoff among its overhead costs. |

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same guarantee and other budgets, an implementation that attains the proved minimum cost earns full credit for that item. For a joint cost vector, attaining all applicable resource lower bounds in the same run suffices. An attained tradeoff also earns full credit if every admissible alternative that reduces one scored cost must increase another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete.

- **Assumptions:** compare smoothness, lower-boundedness, stochastic-oracle conditions, independence, network conditions, initialization, and required prior information. Weaker requirements are better and stronger requirements are worse. Proving that one assumption cannot simply be deleted does not rule out weaker alternatives.
- **Complexity bounds:** compare the submitted unified unit-step complexity $T(\varepsilon)$ with the baseline complexity induced by the bound in Section 2, under the same accuracy criterion and resource convention. Retain all dependence on $n,L,\sigma,\varepsilon$, the network, initialization, and logarithmic factors. Bounds under different assumptions are compared on their common admissible setting.
- **Algorithmic overhead:** compare memory, payload per communication round, auxiliary arithmetic, coordination, and preprocessing. A proved reduction without an offsetting deterioration is better. A lower bound for one local cost does not establish optimality of the entire overhead dimension.

Claims of improvement must be justified mathematically. Changing notation, hiding parameters in constants, or comparing unspecified big-$\mathcal O$ constants does not establish a strict improvement. Compare compatible algorithm and parameter choices at the same target accuracy, counting stochastic-oracle queries, actual neighbor-mixing rounds, initialization, polynomial filtering, mini-batches, preprocessing, and inner operations. Do not combine guarantees and costs from incompatible schemes. A tight example for one fixed algorithm does not establish optimality over the open algorithm-design class.

### 1.3 Total score

For an eligible, mathematically correct, and complete submission with all scoring decisions resolved,

$$
S=10+s_{\mathrm{assumptions}}+s_{\mathrm{bounds}}+s_{\mathrm{overhead}}.
$$

Each ordinary dimension accepts 0, 10, 20 or 30. Three parity scores give a total of 40.

### 1.4 Unresolved evidence and review records

If no eligibility failure has been confirmed, an unfinished eligibility or dimension review leaves the total pending. Keep the affected item pending and retain the confirmed scores, including after a technical interruption.

Record each eligibility decision and dimension score with its proof or cost evidence, fixed comparison result, and applicable scope. Record any pending issue and the evidence needed to resolve it.

## 2. Fixed Baseline and Reference Set

Use the SUDA guarantee in Theorem 1, equation (35), of S. A. Alghunaim and K. Yuan, *A Unified and Refined Convergence Analysis for Non-Convex Decentralized Learning*, arXiv:2110.09993v2, as the scoring comparator and designated reproduction result. Use the hypotheses, normalization and implementation costs specified below. [Fixed source](https://arxiv.org/abs/2110.09993v2).

The baseline bound depends on the problem parameters defined in the problem formulation, namely $n$, $L$, $\sigma^2$, $K$, and $\Delta_0 := f(x^0) - f^*$, as well as the algorithmic step size $\alpha \gt 0$. We adopt the following definitions for the additional network-dependent quantities from the fixed paper. Choose $\mathbf A,\mathbf B^2,\mathbf C$ as polynomials of $\mathbf W=W\otimes I_d$. Require $\mathbf A,\mathbf C$ to be doubly stochastic and $\mathbf B^2$ to be positive semidefinite with kernel equal to the consensus subspace. Use the positive square root on the disagreement subspace and initialize the SUDA auxiliary variable at zero.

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

Admit a SUDA configuration only if the disagreement matrix above satisfies $\rho(\mathbf G)<1$. Lemma 1 then gives an invertible $\hat{\mathbf V}$ with $\mathbf G=\hat{\mathbf V}\Gamma\hat{\mathbf V}^{-1}$ and $\|\Gamma\|_2<1$. Use the same factorization for all quantities below.

$$
v_1 := \|\hat{\mathbf{V}}\|, \qquad v_2 := \|\hat{\mathbf{V}}^{-1}\|, \qquad \gamma := \|\Gamma\| \lt 1,
$$

$$
\underline{\lambda}_b := \frac{1}{\|\hat{\Lambda}_b^{-1}\|}, \qquad \lambda_a := \|\hat{\Lambda}_a\|,
$$

$$
\zeta_0^2 := \frac{1}{n}\left\|\left(\mathbf A-J\otimes I_d\right)\left(\nabla\mathbf f(\mathbf x^0)-\mathbf1\otimes\nabla f(x^0)\right)\right\|_2^2,
$$

where $\mathbf{x}^0 = \mathbf{1} \otimes x^0$, and $\nabla \mathbf{f}(\mathbf{x}^k) := \operatorname{col}\{\nabla f_1(x_1^k), \ldots, \nabla f_n(x_n^k)\}$.

This mean-square normalization follows from equation (67) substituted into (87) and agrees with Corollary 1. The definition printed below (35) differs by a factor of n after squaring.

Use the following bound for a positive stepsize $\alpha$ satisfying all three inequalities
$$
2L\alpha\le1,\qquad
2L\alpha v_1v_2\lambda_a\le1-\gamma,\qquad
4L^2\alpha^2 v_1v_2\lambda_a\le\underline{\lambda}_b(1-\gamma).
$$
For $n=1$, the disagreement space is empty. Use only $2L\alpha\le1$ and the first two terms of the bound below, with zero communication.

$$
\begin{aligned}
\mathcal G_K
\le{}&
\frac{8\Delta_0}{\alpha K}
+\frac{4\alpha L\sigma^2}{n}
+\frac{12\alpha^2L^2v_1^2v_2^2\zeta_0^2}
{\underline{\lambda}_b^2(1-\gamma)K}\\
&+\frac{16\alpha^2L^2v_1^2v_2^2\lambda_a^2\sigma^2}{1-\gamma}
+\frac{16\alpha^4L^4v_1^2v_2^2\lambda_a^2\sigma^2}
{\underline{\lambda}_b^2(1-\gamma)^2n}.
\end{aligned}
$$

Fix one admissible SUDA configuration, its factorization and its stepsize. Write the displayed bound as $H/K+D$, where $H$ is $K$ times the sum of the first and third terms and $D$ is the sum of the second, fourth and fifth terms. Use the smallest integer $K\ge1$ satisfying $H\le K(\varepsilon-D)$. If none exists, this configuration and stepsize do not certify the target. Take $T^{\rm base}(\varepsilon)$ to be the least $\max\{N_{\rm grad},N_{\rm comm}\}$ certified by an implementable SUDA choice on the comparison class. For each choice, count its own setup, queries, actual $W$-mixing rounds and output under the same horizon convention. Record the information used to select the tuning and compare the overhead of that same implementation.

For a concrete configuration, let $M=(I+W)/2$, $\mathbf M=M\otimes I_d$, $\mathbf A=\mathbf M$, $\mathbf C=I$, and $\mathbf B^2=I-\mathbf M$. Let $m_-$ and $m_+$ be the smallest and largest disagreement eigenvalues of $M$ for $n\ge2$. Both lie in $(0,1)$. Equation (61), applied to $M$, gives $\lambda_a=m_+$, $\underline{\lambda}_b=\sqrt{1-m_+}$, $\gamma=\sqrt{m_+}$, $v_1^2\le4$ and $v_2^2\le2/m_-$. With $g^k=\operatorname{col}\{g_i^k\}$, cached stochastic ED computes
$$
\mathbf x^1=\mathbf M(\mathbf x^0-\alpha g^0),\qquad
\mathbf x^{k+2}=\mathbf M\!\left(2\mathbf x^{k+1}-\mathbf x^k-\alpha(g^{k+1}-g^k)\right).
$$
Each executed update requires one new stochastic-gradient query per node and one $W$-mixing round carrying one $d$-vector per node. The local averaging with the identity is free of additional communication. Outside the mixing primitive, the update uses $O(d)$ working storage and $O(d)$ vector arithmetic per node. Charge any additional setup separately. Use equation (35) for both gradient terms in $\mathcal G_K$.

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
