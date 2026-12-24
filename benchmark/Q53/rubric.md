# Q53. Variable-Parameter Gradient Methods for Smooth Strongly Convex Optimization — Grading rubric

Corresponding [problem statement](problem.md).

## Fixed reference and comparison scope

The designated comparison and pure-reproduction reference for this benchmark version is Zhou, Ma, and Yang, *UGM: A Unified Framework and New Perspectives for Accelerated Gradient Methods in Smooth and Strongly Convex Optimization*, [arXiv:2608.27368v1](https://arxiv.org/html/2608.27368v1), Section 4, **Theorems 4.1–4.2**, equations (30), (33)–(37), and their proofs. Freeze this version for this benchmark. A newer revision does not change the reference. Other literature may be cited as background, but no all-literature novelty test is imposed.

Theorem 4.1 supplies the one-step estimate. With $H_k=f(x^k)-f^\star-\|\nabla f(x^k)\|^2/(2L)$, $a_k>0$, $0<\rho<1$, and $a_{k+1}\le\rho a_k/q_{k+1}$, its potential is

$$
G_k=H_k+\frac{a_k\mu}{2}\|z^{k+1}-x^\star\|^2.
$$

For $g=\nabla f(x^{k+1})$, $u=x^{k+1}-x^\star$, and $v=x^{k+1}-z^{k+1}$, define

$$
D_k=\frac{1-q_{k+1}}{q_{k+1}}a_k-\frac{1-\rho}{\rho},
\quad E_k=\frac{1+\rho}{2L\rho}
-\frac{a_k(1-q_{k+1})^2}{2q_{k+1}\mu},
\quad M_k=\theta_k^{-1}-(1-q_{k+1})a_k.
$$

The reference asserts

$$
G_k-\rho^{-1}G_{k+1}\ge
D_k\left(\langle g,u\rangle-\frac\mu2\|u\|^2\right)
+E_k\|g\|^2+M_k\langle g,v\rangle
+\frac{\mu(1-q_{k+1})a_k}{2}\|v\|^2. \tag{R1}
$$

Smoothness and strong convexity imply $H_k\ge0$ and

$$
\langle g,u\rangle-\frac\mu2\|u\|^2
\ge\frac{\|g\|^2}{L+\mu}. \tag{R2}
$$

Theorem 4.2 obtains $G_{k+1}\le\rho G_k$ from $D_k\ge0$, $E_k+D_k/(L+\mu)\ge0$, $M_k=0$, the weight condition above, and the source's stated $\theta_k\in(0,1)$. Its printed explicit rule (37) has a **scope inconsistency**: with $a_0=1$, it gives $a_k=1$, $q_{k+1}=\rho$, and $\theta_k=1/(1-\rho)>1$. Thus (37) must not be cited as satisfying *all literal conditions* of (36). This is a reference-scope issue, not an automatic error in a submission that proves the needed statement independently.

For scoring, use the following **verified instantiation of (R1)** as the common baseline. Let

$$
\rho_\star=\frac{\sqrt{1+8\kappa}-3}{\sqrt{1+8\kappa}+1},
\qquad a_k=1,\quad q_k=\rho_\star,\quad
\theta_k=\frac1{1-\rho_\star}\quad(k\ge0).
$$

For $\kappa>1$, $0<\rho_\star<1$. The weight condition is equality, $D_k=M_k=0$, and

$$
E_k=\frac{1+\rho_\star}{2L\rho_\star}
-\frac{(1-\rho_\star)^2}{2\rho_\star\mu}=0,
\qquad \kappa(1-\rho_\star)^2=1+\rho_\star.
$$

Consequently (R1) directly gives $G_{k+1}\le\rho_\star G_k$, without invoking the inconsistent $\theta_k<1$ clause. This is a fixed algebraic consequence of the source's Theorem 4.1 and explicit rule, not a claim that (37) literally satisfies (36).

To compare **objective gaps**, retain the conversion rather than equating $G_k$ with $f(x^k)-f^\star$. For any $a_k,\theta_k>0$, smoothness and convexity give

$$
f(x^{k+1})-f^\star\le
\max\!\left\{\frac{\theta_k}{1+\theta_k},
\frac{L}{a_k\mu(1+\theta_k)}\right\}G_k. \tag{R3}
$$

The baseline therefore satisfies, for $N\ge1$,

$$
f(x^N)-f^\star\le C_\kappa\rho_\star^{N-1}G_0,
\quad C_\kappa=\frac{\max\{1,\kappa(1-\rho_\star)\}}{2-\rho_\star}.
$$

If $\|x^0-x^\star\|\le R$ and $f(x^0)-f^\star\le\Delta_0$, the chosen $q_0=\rho_\star$ yields the analysis-only bound

$$
G_0\le U_0:=\Delta_0+
\frac\mu2\bigl[1+\kappa(1-\rho_\star)\bigr]^2R^2.
$$

If $\Delta_0\le\varepsilon$, the zero-update output $x^0$ already meets the target. Otherwise, for $U_0>0$, a sufficient budget is

$$
N_{\rm ref}(\varepsilon)=1+
\max\!\left\{0,
\left\lceil\frac{\log(C_\kappa U_0/\varepsilon)}{\log(1/\rho_\star)}\right\rceil\right\}.
$$

The reference uses one exact gradient query per update and no function-value query for its recurrence; $N$ updates use $N$ gradient queries, $O(Nd)$ vector arithmetic, and $O(d)$ peak vector storage, plus scalar setup. These are direct operation counts, not a claim about the cost of evaluating the oracle itself. The certificate uses $x^\star$ only in analysis; the algorithm does not query it.

## Eligibility and correctness

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0. Ignore harmless, unambiguous typos. A complete result on a declared nontrivial subclass can pass eligibility, with its restriction scored under A. Do not let stronger assumptions supply an exact solution. A valid but slower global linear rate can pass. A proof of contraction without an executable feasible parameter rule, or without the objective-gap and cost conversion, is incomplete.

For pure reproduction, identify which designated v1 results cover **all** substantive mathematical results in the submission. Reusing the update, matching a rate, or failing to improve the baseline does not alone establish reproduction. Substitution of (37) into Theorem 4.1 through (R1)–(R2) is already a routine consequence. Credit a different repair on the result it independently proves. Unsupported or misapplied external results are mathematical errors when material to the claim. A citation should state source/version, assumptions, conclusion, applicability, and any conversion; no literature review is required.

## Dimension scores

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions and information | 0 Stronger restrictions or more prior information | 10 Equivalent scope, or a proved incomparable tradeoff | 20 Relax a sufficient assumption or reduce prior information for the same certified gap. | 30 Prove the boundary for the same causal parameter class and target, allowing weaker substitutes. |
| B | Certificate and finite-time bound | 0 Weaker contraction/objective guarantee or worse complete update bound | 10 Baseline-equivalent bound, or a proved incomparable tradeoff | 20 Strictly improve the complete gap bound or integer accuracy budget including its prefactor and initialization. | 30 Attain and prove the worst-case objective-gap limit over the permitted causal rules and parameter regime. |
| C | Additional implementation cost | 0 Higher overhead for the same update budget and guarantee | 10 Equivalent overhead, or a proved resource tradeoff | 20 At equal update counts reduce extra queries, arithmetic or memory without increasing another charged cost. | 30 For that guarantee and horizon, attain a proved minimum or prove Pareto optimality of the complete cost vector. |

For B, compare the whole certified $\varepsilon$-complexity on a common class and initialization regime: contraction factor, prefactor, transient, $\kappa$, $R$, $\Delta_0$, and valid $\varepsilon$-range. Do not infer an objective-gap rate from $G_k$ alone. A new potential may be used if its objective-gap conversion and initialization are controlled. Constant-only gains stay in the middle tier. Assess a narrower upper-bound class under A as well; do not use a class-specific faster factor as a full-class improvement without a valid conversion.

For C, compare extra work at the **same number of updates** and compatible guarantee. Include initial gradients, rejected parameter trials, line searches, additional function values, vector arithmetic, and peak storage. Do not credit a smaller update budget under both B and C. Compare total costs at common target accuracy as a consistency check.

An optimality or necessity certificate earning 30 must cover the dimension's entire metric, guarantee, function class, admissible UGM parameter/protocol class, parameter range, and constant or logarithmic-factor tolerance. A lower bound for a legal hard-instance subclass may be used; tightness of one fixed recursion does not settle the open parameter-design class. Showing that a condition cannot be removed is not enough to exclude weaker substitutes. Other mandatory work and the reproduction rule still apply.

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
