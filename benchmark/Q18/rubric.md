# Q18. First-Order Stationarity in Nonconvex Matrix Optimization — Grading rubric

## 1. Fixed Reference

Use Shen et al., [*On the Convergence Analysis of Muon*, arXiv:2505.23737v3](https://arxiv.org/html/2505.23737v3), Algorithm 2 and the finite-time inequality of Theorem 4.14. Appendix B.3 contains the proof and the two curvature regimes. For pure reproduction, check only applicable results in v3. Determine whether they cover all substantive results of the submission. Sharing an algorithm or a rate order is insufficient evidence of pure reproduction.

The reference uses deterministic exact gradients and an exact singular-vector step. The bounded third derivative in Assumption 4.13 gives the Hessian Lipschitz condition in the profile with the same constant, by integration along a line. For A, use the Hessian-Lipschitz class stated in the task. The finite-time inequality extends to this class by the integral Taylor remainder. A substantive A improvement must weaken the conditions actually used to certify the bound or the information needed for tuning.

## 2. Reference Guarantee

For $t=0,\dots,T-1$, let $G_t=\nabla f(W_t)$ and form its compact SVD $G_t=U_t\Sigma_tV_t^\top$ over the nonzero singular values. Set $D_t=U_tV_t^\top$ and $W_{t+1}=W_t-\eta D_t$ at a constant $\eta>0$. Set $D_t=0$ if $G_t=0$. Thus $\langle G_t,D_t\rangle=\|G_t\|_*$ and $\|D_t\|_{\mathrm F}^2=\operatorname{rank}(G_t)\le r$. Use the best evaluated gradient in nuclear norm, which the reference can track during its SVD computations.

Write $H_t=\nabla^2 f(W_t)$ as an operator on matrices and

$$
J_T=\frac1T\sum_{t=0}^{T-1}\langle D_t,H_t[D_t]\rangle .
$$

$J_T$ is signed and depends on the run. The finite-time reference bound is

$$
\frac1T\sum_{t=0}^{T-1}\|\nabla f(W_t)\|_*
\le \frac{f(W_0)-f(W_T)}{\eta T}
   +\frac{\eta J_T}{2}
   +\frac{s\eta^2r^{3/2}}{6}.
$$

The first term is at most $\Delta_0/(\eta T)$. The key one-step check is the linear decrease $\eta\|G_t\|_*$, the signed quadratic term $\eta^2\langle D_t,H_t[D_t]\rangle/2$, and a Taylor remainder bounded above by $s\eta^3\|D_t\|_{\mathrm F}^3/6$. Sum the resulting descent inequalities. The target is the unsquared nuclear norm. For a Frobenius-only bound, a generic conversion uses $\|G\|_*\le\sqrt{r}\|G\|_{\mathrm F}$. A bound on the average certifies the best iterate under the stated output rule.

### Target-accuracy benchmark on a certified curvature regime

Use this conversion when an a priori bound $\bar J\ge0$ certifies $J_T\le\bar J$ for the reference's chosen run, with the prescribed $T$ and $\eta$. The same conversion applies if the cap holds uniformly for the reference directions on the declared class. For $\epsilon>0$, take

$$
\eta=\min\left\{\frac{2\epsilon}{3\bar J},
                 \sqrt{\frac{2\epsilon}{s r^{3/2}}}\right\},
\qquad
T=\max\left\{1,\left\lceil \frac{3\Delta_0}{\eta\epsilon}\right\rceil\right\}.
$$

Omit a step-size constraint when its denominator is zero, and take $\eta=1$ if both are omitted. This makes each term of the upper bound with $J_T$ replaced by $\bar J$ at most $\epsilon/3$. One gradient query is used per iteration. When at least one constraint is active the query bound is

$$
T=O\!\left(1+\Delta_0\max\left\{\frac{\bar J}{\epsilon^2},
                 \frac{\sqrt{s}\,r^{3/4}}{\epsilon^{3/2}}\right\}\right).
$$

When $\bar J=s=0$ the displayed fallback step gives $T=O(1+\Delta_0/\epsilon)$. These are reviewer-derived query benchmarks conditional on the stated advance information. For a conditional finite-time submission, verify the output rule and the nonvacuous condition under which its bound certifies the requested accuracy. A stepsize involving an observed $J_T$ needs a separate argument for how it is selected. The $\epsilon^{-2}$ curvature-dominated expression alone misses the remainder-dominated regime. Additional curvature information used by a candidate method must be justified and its cost recorded. Assess a genuinely conditional finite-time result at the finite-time level.

### Reference auxiliary resources

Freeze one gradient call and one compact SVD per reference iteration. Count the SVD as an idealized primitive with arithmetic cost $C_{\mathrm{svd}}(m,n)$ and workspace $M_{\mathrm{svd}}(m,n)$. For a conventional dense comparison, use the economy SVD cost model $C_{\mathrm{svd}}(m,n)=O(mnr)$ and $M_{\mathrm{svd}}(m,n)=O(mn)$. Forming the dense direction and applying the step take at most $O(mnr)$ additional work per iteration. Initializing buffers and retaining the best iterate take $O(mn)$ storage and $O(mn)$ initialization work. A reference run of $T$ updates therefore has auxiliary work $O(mn+T[C_{\mathrm{svd}}(m,n)+mnr])$ and peak additional storage $O(mn+M_{\mathrm{svd}}(m,n))$ excluding the common gradient evaluator. Count the evaluator and any additional evaluation work under a common convention when they matter to the claimed improvement. Use one compatible implementation and tuning policy. If an approximate decomposition is used, charge the work to obtain the needed accuracy and account for its effect on the convergence guarantee.

## 3. Eligibility and Strength

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Require the deterministic finite-horizon theorem, an implementable selected iterate and the actual costs of that route. A separately claimed target budget or parallel advantage is checked against the evidence it uses. A missing citation version alone is a reminder. Complete nontrivial stronger classes are eligible, and a run may stop at a qualifying initial point.

For eligible work, give 10 base points and assess each row independently. Award 10 points in a dimension for equivalence, a proved tradeoff with no overall advantage, or a completed comparison with no established ordering. Record which applies. An unfinished comparison and the total depending on it remain pending.

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. Matrix objective class and information | **20** Enlarge the nontrivial function class or remove a genuinely needed tuning input at comparable finite-horizon or certified target guarantees and budgets. | **30** Prove the necessity boundary for the attained matrix objective or information class at the same benchmark guarantee and resources. |
| B. Mean unsquared gradient nuclear norm | **20** Strictly improve the full finite-horizon guarantee at a common horizon, or the certified query budget for the selected iterate at a common target. Compare trajectory-dependent curvature only through a justified common bound or class. | **30** Match the attained finite-horizon mean unsquared nuclear norm bound, or the implementable target query bound, over admissible deterministic first-order methods on the evaluated regime, with the same curvature information, dimensions and initial gap. |
| C. Auxiliary work, storage and parallel resources | **20** Reduce actual auxiliary work, peak extra storage or depth with no offset at a comparable guarantee. Charge selection, decomposition and every live parallel workspace, including width and total queries. | **30** On the same regime and at the same returned-iterate guarantee, prove that one feasible schedule attains the minimum for the full scored resource vector, or prove that its tradeoff among those costs is optimal. |

Compare the complete dependence on accuracy, horizon, dimension, gap, and curvature. For methods with different paths, a claimed improvement in directional curvature must be tied to a common certified class or a justified common parameter bound. A smaller curvature number measured on one trajectory provides empirical evidence only. Count total gradient queries in B. For C, compare total auxiliary costs at a common horizon for comparable finite-time guarantees, or at a common target accuracy certified for both methods. Count SVD and other inner work, peak memory, and parallel resources in C. Count each claimed gain once. For a claimed parallel gain, include all simultaneously live workspaces and count buffers once only if the schedule establishes sharing.

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same guarantee and other budgets, an implementation that attains the proved minimum cost earns full credit for that item. For a joint cost vector, attaining all applicable resource lower bounds in the same run suffices. An attained tradeoff also earns full credit if every admissible alternative that reduces one scored cost must increase another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete. A finite-horizon comparison must use its proved scope. A claimed parallel gain must use one feasible schedule with all working memory charged.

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

For pure reproduction, check only the explicitly designated results from [sources](sources.toml) published before this version was frozen. Other baselines are for strength only.
