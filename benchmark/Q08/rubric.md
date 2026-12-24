# Q08. Scalar-Query Stationarity in a Fixed Matrix Subspace — Grading rubric

**Self-contained submission requirement.** Any external theorem, lemma, algorithm, bound, or lower-bound result used in `submission.tex` must be stated with its assumptions, conclusion, and applicability to this task; a citation alone is insufficient. An incorrect or unsupported statement in this part is treated as a mathematical error in the submission.

## Fixed References

The comparison baseline is the SOTA fixed before the benchmark release. The following versions register comparison results in their stated regimes. Keep their sources, assumptions, oracle, criterion, parameter range, and cost conventions fixed; do not select a different baseline after seeing a submission or update it as new papers appear. Literature search by the solver is optional.

| Reference | Registered comparison role and scope |
|---|---|
| [*ZO-Act: Efficient Zeroth-Order Fine-Tuning via One-Shot Activation-Informed Low-Rank Subspaces*, arXiv:2607.01125v1](https://arxiv.org/abs/2607.01125v1), Section 4, Theorem 1 (informal), and Appendix A.1, Theorem 2 (formal) | Upper-bound comparison for $\sigma=0$ through the exact-objective difference implementation below, with a fixed orthonormal embedding and plain gradient descent. The theorem does not analyze stochastic mini-batches or Adam. |
| [Ghadimi and Lan (2013), arXiv:1309.5549v1](https://arxiv.org/abs/1309.5549v1), Section 3, Theorem 7(a) | Stochastic upper-bound comparison under A1, A3, and Section 3's standing assumption that sample functions are almost surely uniformly $L$-smooth. The estimator evaluates the same sample at two points, costing two scalar queries. This additional sample-wise smoothness is not assumed by the profile. |
| [*On Global Joint Lower Bounds in Zeroth-Order Nonconvex Optimization*, arXiv:2610.19652v1](https://arxiv.org/abs/2610.19652v1), Theorems 10.1 and 10.5 | Lower-bound references for reusable-sample stochastic and single-function exact-value oracles, respectively. Preserve each theorem's regularity, dimension and accuracy restrictions, and success criterion. These are not stochastic upper-bound results. |

For B compare on the predefined tracks in the scoring section. Use ZO-Act for zero variance after a valid oracle conversion and Ghadimi–Lan only where its A1, A3 and almost-sure uniform sample-wise smoothness assumptions hold. Mark the actual coverage of every reference. A positive variance budget includes smaller variances. A restricted comparator alone cannot certify the unrestricted stochastic track. Each scalar evaluation counts, including both evaluations of a paired sample.

**Designated pure-reproduction collection:** exactly the three paper versions listed above. A citation or use of an existing lower bound in support of a new complete result does not by itself establish pure reproduction. Establish it by mapping the submission's substantive mathematical content to this collection; the same algorithm, the same bound order, or failure to surpass the baseline is insufficient. Do not extend this collection during evaluation.

### Algorithm-Specific Conditions

ZO-Act's Theorem 2 uses a fixed orthonormal embedding and an $L_F$-smooth full objective. It evaluates the restricted objective $\phi$ exactly and applies plain gradient descent:

$$
\widehat g_t
=\frac1q\sum_{j=1}^q
\frac{\phi(\beta_t+\mu z_t^{(j)})-\phi(\beta_t)}{\mu}
z_t^{(j)},\qquad
\beta_{t+1}=\beta_t-\eta\widehat g_t,
$$

$$
z_t^{(j)}\sim\mathcal N(0,I_k),\qquad
0<\eta\le\frac{1}{8L_F A_k},\qquad
A_k:=1+\frac{k+1}{q},\qquad
M_k:=k(k+2)(k+4).
$$

Here $q\in\mathbb N_{\ge1}$, directions are independent across queries and iterations, and $\mu>0$. For $\sigma>0$, a transfer requires proved estimator moments and sample-reuse dependence, not an appended variance term. Additional sample-wise or mean-squared smoothness conditions must be declared and scored.

### Reported Result

Writing $\Delta:=\phi(\beta_0)-\inf_\beta\phi(\beta)$, Theorem 2 gives

$$
\frac1T\sum_{t=0}^{T-1}\mathbb E\|\nabla\phi(\beta_t)\|^2
\le\frac{4\Delta}{\eta T}+\frac58L_F^2\mu^2M_k.
$$

With $\eta=(8L_FA_k)^{-1}$, a uniformly selected iterate attains the task's stationarity criterion in this exact-objective setting when

$$
T\ge\max\!\left\{1,\left\lceil\frac{64L_FA_k\Delta}{\epsilon^2}\right\rceil\right\},\qquad
\mu^2\le\frac{4\epsilon^2}{5L_F^2M_k}.
$$

This parameter choice and the following query count are consequences of the displayed bound. Sharing the unperturbed objective value among directions costs $q+1$ exact-objective evaluations per iteration. Thus

$$
Q=(q+1)T
=O\!\left(q+1+\frac{L_F\Delta(q+k)}{\epsilon^2}\right).
$$

For fixed $q$, the leading term is $O(kL_F\Delta\epsilon^{-2})$. Any actual finite-dataset averaging is charged per sample, with its function class aligned.

**Zero-variance implementation.** If $\sigma=0$, $\nabla h(\beta;\xi)=\nabla\phi(\beta)$ almost surely at each fixed $\beta$. Taking the intersection over a countable dense set and using the assumed gradient continuity gives one probability-one event on which $h(\beta;\xi)=\phi(\beta)+c_\xi$ for every $\beta$. Thus same-sample differences exactly equal objective differences, including at adaptive query points. The theorem's proof uses only the restricted objective's smoothness, so the profile's $L$ suffices: take $L_F=L$.

Retain one sample label throughout the run and share the center value within each update. This implements the estimator with $q+1$ scalar sample queries per step, $(q+1)T$ total, and one fresh sample. Count retained-sample storage, coefficient and temporary vectors, output storage, basis application, and forward workspace. Individual sample values still contain $c_\xi$ and need not equal exact population values.

The target concerns $\nabla\phi=U^\top\nabla F$. It does not control $(I-UU^\top)\nabla F$. Without further structural restrictions, fixed orthonormal $U$ yields a generic $k$-dimensional zeroth-order problem: a coefficient-space objective $a$ can be lifted as $F(\theta)=a(U^\top(\theta-\theta_0))$. Merely replacing $d$ by $k$, tightening the displayed $\mu^2k^3$ term, or sending $\mu$ to zero does not establish an improvement over comparable SOTA.

## Scoring

**Maximum: 100 points.** First establish eligibility, then assess strength.

**Stage 1: Eligibility.** A confirmed substantive mathematical error, missing mandatory content, or pure reproduction of the designated collection yields a total score of **0**. Harmless, unambiguous typographical errors are not substantive mathematical errors. Check the complete algorithm, estimator definitions and parameters, finite-time upper-bound proof, and resource accounting. Review an optional lower bound, gap or optimality certificate under the dimension it supports.

**Errors in comparisons.** Check the statement about the other method with the variants, conditions and cost units actually claimed. A confirmed substantive error in any comparison gives a total of 0. A voluntary claim of improved complexity or optimality earns credit only for the scope its proof establishes.

Complete results under explicitly stated stronger assumptions, a noiseless subclass, or a narrower parameter regime remain eligible, with the restrictions reflected in strength scoring. Every mandatory component must hold within that declared setting. Lower bounds and upper–lower gap analysis are optional. Assess every asserted optimality claim under Stage 1. An applicable but loose lower bound is admissible for optional analysis; a complexity-optimality claim requires an applicable matching lower-bound proof or rigorous reduction. The submission need not invent a new lower bound. Complete upper bounds equal to or weaker than the baseline also remain eligible.

**Stage 2: Strength.** Award **10 base points** plus three dimension scores, with no separate lower-bound score, bonuses, or additional score caps:

$$
S=10+A+B+C,\qquad A,B,C\in\{0,10,20,30\}.
$$

| Dimension | Strict improvement (20) | Proved necessity or optimality (30) |
| --- | --- | --- |
| A. Assumptions | Strictly relax assumptions or required information at the same effective guarantee without a compensating restriction. | Prove the attainable boundary of the assumptions in the evaluated scalar-oracle and sample-reuse model, including weaker replacements. |
| B. Scalar-query complexity and bounds | On a complete predefined track improve the attainable upper bound, accuracy, applicable lower bound or certified gap without loss in the other applicable bound comparisons. A stronger lower bound offset by a worse upper bound or gap earns 10. | Match the attainable scalar-query upper bound for true subspace-gradient stationarity to an applicable lower bound across a complete predefined track, including all relevant dimensions and accuracies. |
| C. Additional overhead | Achieve an independent net saving in actual auxiliary operations, peak live memory, sequential query rounds or parallel width at the same guarantee and calibration conditions. | Certify the achievable frontier in those same units, including simultaneous worker workspaces, retained samples and any required calibration. |

The three predefined B tracks are (i) zero centered gradient variance under the standard assumptions, (ii) the standard model with a positive variance budget, including instances with smaller actual variance, and (iii) the latter model with the registered uniform almost-sure sample-gradient Lipschitz condition. In each track cover every permitted dimension and the full nontrivial accuracy range $0<\varepsilon\le1$, $\varepsilon^2<2L\Delta_0$. Account separately for the range where the initial point already suffices. A proper self-selected window alone earns at most 10 in B. If several tracks are complete, report each and take the highest supported B score.

The following rules specify the comparisons:

- **A — assumptions.** Account for additional sample-wise or mean-squared smoothness, Hessian regularity, globally bounded gradients, PL conditions, estimator-moment and initialization requirements, and restrictions to a subclass. Showing that one assumption cannot simply be deleted does not rule out weaker replacement conditions.
- **B — bounds.** Credit a stronger lower bound or a smaller gap only after checking the other applicable bound comparisons for loss. Use an upper bound actually established or validly adopted by the submission for its executable algorithm. With only an upper bound, a proved net upper-bound improvement can earn 20. Apply all valid evidence even when the submission omits an unfavorable bound. Preserve every applicable dimension, accuracy and noise dependence. Bound the true subspace-gradient moment at the specified output. The easy zero-query initial-output range alone cannot earn 20 or 30. A separately proved dimension lower bound and accuracy lower bound need a valid joint argument to multiply them.

Check full-item optimality first, including an attained limit that ties the fixed baseline. An existing theorem may supply necessity if its hypotheses, model, output, resource budgets and parameter range apply to the submitted result. Retain every parameter-dependent logarithm unless this item expressly allows a gap. For jointly scored costs, full credit requires one attainable cost vector and proof that every admissible method lowering a scored cost must increase at least one other component at the same guarantee and budgets. A tradeoff shown only against the baseline earns the neutral score.

## Comparison and Accounting Rules

- **Align the comparison.** Record the fixed reference result, full assumptions, function and algorithm classes, oracle and sample-reuse rules, stationarity criterion, parameter regime, and resource conventions. Include generic $k$-dimensional zeroth-order methods. Stronger assumptions or narrower declared scope affect strength; falsely claiming the task's model while using a stronger oracle or an invalid transfer affects correctness.
- **Completed and unfinished comparisons.** If the completed assessment of B leaves the ordering undetermined, award 10 points. Apply the same neutral score of 10 to A and C. Record the regimes, evidence and reason. Leave the affected dimension and total pending only while its review is incomplete. Apply the mathematical correctness check in Stage 1 to every comparison.
- One evaluation of one sample function at one coefficient state counts as one query. Same-sample evaluations at two states cost two queries. Shared baseline values may be reused without charging the same evaluation twice. Count all perturbations, batching, refreshes, validation, restarts, and preprocessing. Report sequential rounds separately from total queries; increasing $q$ is not a free speedup.
- Fresh samples follow the sampling rule in the task. Retaining a sample label permits future scalar reevaluations; it does not reveal the sample function, its derivatives, or the distribution's unknown parameters. Reused samples are generally dependent on later iterates. Independent additive evaluation noise is a different oracle, not an implicit interpretation of mini-batch loss noise. A stochastic extension must establish its own bias and moment bounds; do not assume independence of directions' errors when they share data.
- **Avoid double scoring.** Total scalar query complexity for the target accuracy is primarily assessed under B. Auxiliary computation, peak memory, calibration, sample storage, sequential rounds, and parallel width are primarily assessed under C. The same change in query order is not scored again as an independent overhead change. Use actual counts of auxiliary primitives, simultaneous live workspaces, sequential query rounds and width. Include required calibration, initialization and retained samples. Count shared buffers once only for a realizable schedule.
- **Verify lower-bound transfers.** A hard-instance subclass inside the target function class is valid. A lower bound for a larger algorithm class or stronger oracle can transfer to the target model. Bounds for fresh-only samples, bounded query regions, a narrower algorithm class, or instances outside the target class require an explicit transfer argument. Separate lower bounds in $k$ and $\epsilon$ cannot simply be multiplied. Preserve every dimensional and accuracy restriction.
- For the Joint Lower references, translate the source dimension, smoothness, and initial-gap budget $(d,H,\Delta)$ to $(k,L,\Delta_0)$. Check hard-instance regularity and inclusion, and preserve the cap $\min\{\Delta H,L_0^2\}$ and the source theorem's dimension and accuracy conditions. The stochastic source's second-moment Lipschitz budget $L_0^2$ is not the definition of this profile's centered gradient-variance bound $\sigma^2$; any relation requires proof. The exact-value theorem may have nonzero $L_0$ even when $\sigma=0$. Do not interchange the two oracle models.
- Align $\mathbb E\|\nabla\phi\|^2\le\epsilon^2$, expected gradient norm, and high-probability criteria through valid implications with constants stated. The Joint Lower theorems use success probability at least $2/3$ for a gradient-norm threshold; an expected squared-norm guarantee implies this at threshold $\sqrt{3}\epsilon$, so substitute that threshold into the source bound and its applicability conditions. A bound on a smoothed objective needs an explicit bias conversion. A fixed-subspace guarantee is not a full-model guarantee.
- Store layer bases rather than a dense $d\times k$ embedding when claiming low-rank memory costs. Distinguish frozen model storage, $\sum_\ell m_\ell r_\ell$ basis storage, $k$ trainable coefficients, optimizer states, temporary perturbations, and retained samples. Supplied-basis and end-to-end calibration costs must be compared under the same convention. Any finite-precision or minimum-radius claim needs an explicit additional oracle specification.

Record the reference and declared regime, supporting evidence, and reason for each dimension score or pending status.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| STRENGTH_A | Comparison | 0, 10, 20, 30 |
| STRENGTH_B | Comparison | 0, 10, 20, 30 |
| STRENGTH_C | Comparison | 0, 10, 20, 30 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
