# Q36. Discounted Regret of Spectral-Map Matrix Learners — Grading rubric

Corresponding [problem statement](problem.md).

## Fixed reference

The designated comparison and pure-reproduction reference for this benchmark version is Li and Tsuchiya, *Muon with Finite Newton–Schulz: The Smoothing Benefit in Nonsmooth Nonconvex Optimization*, [arXiv:2608.26288v1](https://arxiv.org/html/2608.26288v1), Assumption 4.1 and Theorem 4.2, with Lemmas 4.3–4.7 and equations (10), (12)–(15). Freeze this version; later publications do not change the baseline. Other literature is background, not an additional reproduction test.

The theorem applies to every continuous nondecreasing $h:[0,\infty)\to[0,1]$ with $h(0)=0$, finite $\operatorname{Lip}(h)$ and $\Delta(h)<\infty$, any $\beta\in(0,1)$, $D>0$, arbitrary feedback, and positive scales $C_{s+1}\ge\beta C_s$. Write

$$
\phi_h(x)=\int_0^x h(u)\,du,\qquad
\widetilde\Phi_{h,C}(M)=C\sum_{i=1}^r\phi_h\bigl(\sigma_i(M)/C\bigr),
$$

and $B_\Phi(U\|V)=\Phi(U)-\Phi(V)-\langle\nabla\Phi(V),U-V\rangle$. For the action and momentum in the problem, the **pathwise baseline** is

$$
\operatorname{Reg}^{[\beta]}_t(D)\le
D\left[
\frac{rC_t\Delta(h)}{1-\beta}
+\frac1{1-\beta}\sum_{s=1}^t\beta^{t-s}
B_{\widetilde\Phi_{h,C_s}}(M_s\|M_{s-1})
\right]. \tag{R42.1}
$$

The proof uses $\nabla\widetilde\Phi_{h,C}(M)=\mathcal H_h(M/C)$ and $0\le\|M\|_*-\widetilde\Phi_{h,C}(M)\le rC\Delta(h)$. The scale condition makes the remaining inter-round term nonpositive. Do not replace the Bregman sum with an unqualified worst-case bound: no pathwise bound on the feedback is assumed.

For $C_s=C$ and fresh feedback with conditional Frobenius second moment at most $\Gamma^2$, the **expected baseline** is

$$
\mathbb E[\operatorname{Reg}^{[\beta]}_t(D)]
\le D\left[
\frac{rC\Delta(h)}{1-\beta}
+\frac{2\Gamma^2\operatorname{Lip}(h)}{C}
\right]. \tag{R42.2}
$$

The source states this under its Assumption 2.1. Its proof of this particular conclusion uses the conditional second-moment bound through $\mathbb E\|G_s-M_{s-1}\|_{\mathrm F}^2\le4\Gamma^2$; the problem states that sufficient condition directly. Unbiasedness and a variance bound are not extra eligibility requirements for Q42. Treat $\Delta(h)$ and $\operatorname{Lip}(h)$ as analysis constants unless a submitted algorithm actually computes them.

The reference action requires one spectral-map evaluation per noninitial round. An idealized dense implementation uses one thin SVD and $r$ scalar evaluations of $h$ for each such action, plus $O(mn)$ momentum arithmetic and $O(mn)$ peak matrix storage; exact SVD and scalar-evaluation costs are reported as operations rather than silently counted as free. No feedback call beyond the one received per round is needed. Compare alternative implementations under the same numerical and oracle convention; a polynomial-map implementation may use matrix multiplications instead of an SVD, but must account for their number and precision.

## Eligibility and scoring

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory content and confirmed pure reproduction also give 0. An unfinished check leaves the affected item and total pending. Ignore harmless typos. A complete result on a declared nontrivial restricted class can pass and receive A = 0 where the restriction is stronger. A valid weaker regret bound can pass. The base score is awarded only after these checks.

Pure reproduction requires evidence that the designated v1 covers all of the submission's substantive mathematical results. The same action, rate order, or lack of improvement alone is insufficient. External theorems must be identified with source, relevant assumptions and conclusion, and a valid conversion. Unsupported material claims are mathematical errors; a literature survey is not required. Omitting only the citation version warrants a reminder with no loss of eligibility or points. A material misapplication of a cited result supporting a claim is a mathematical error.

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Map, feedback, causal normalization and prior-information requirements. The expected claim uses the stated conditional second-moment assumption. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Paired pathwise and expected discounted-regret guarantees, preserving the feedback path, normalization, horizon, dimensions, map and stochastic parameters. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Feedback, spectral decompositions or substitute matrix operations, scalar map evaluations, other arithmetic and peak storage. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

Compare both bounds on common $t,\beta,D,r,h,C_s,\Gamma$ ranges and common feedback model. Retain the Bregman path term and all factors, including initialization and conditions for finite $\Delta(h)$. A better expected bound that loses the pathwise guarantee is not a full B improvement. Constant-only changes remain at parity. For C, compare the work needed for the same pathwise and expected guarantees; do not award another improvement for a regret change already scored in B.

A highest-tier optimality or necessity proof must cover the full dimension, state the metric and tolerance, and quantify over an admissible map and learner class. A hard-instance subclass may support a lower bound, but tightness for a fixed $h$ or $C$ is insufficient for the open design class. Showing that one condition cannot simply be deleted does not rule out weaker replacements.

After confirmed eligibility, all regular items at parity give 40 overall without any independent award. Record equivalence, a proved tradeoff or an undetermined ordering after completed review separately. While verification is incomplete, retain the supported item decisions and leave the affected item and total pending.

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
