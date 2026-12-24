# Q19. Randomized Low-Rank Subspace Optimization — Grading rubric

## Reference Paper

[He et al., *Subspace Optimization for Large Language Models with Convergence Guarantees*, arXiv:2410.11289v2](https://arxiv.org/html/2410.11289v2). Use **GoLore with momentum SGD and momentum projection**, Algorithm 5, Assumptions 1–3, Theorems 8 and 14, and Corollary 15 (Appendix B.5), as the fixed calibration reference. Use this baseline for A, U and C. For pure reproduction, check whether all substantive results follow directly or routinely from applicable results in this v2 paper.

### Algorithm-Specific Conditions

The reference uses the standard smoothness, lower-bound, and stochastic-gradient assumptions. It draws orthonormal bases uniformly on the shorter side of each block at common refreshes, reuses them for $\tau$ steps, and projects the old momentum into the new subspace. Equation (72) gives admissible parameters for Theorem 14. Use the Corollary 15 choices of $\beta_1,\tau,\eta$ together for the displayed rate and its costs. A full-rank block has the identity projector, so the same estimates cover $r_\ell=p_\ell$. These are conditions for that comparison, not requirements on a new method.

### Reported Result

With $\delta=\min_\ell r_\ell/\min\{m_\ell,n_\ell\}$ and $\sigma^2=\sum_\ell\sigma_\ell^2$, the reference gives

$$
\frac1T\sum_{t=0}^{T-1}\mathbb E\|\nabla f(x_t)\|_2^2
=O\!\left(\frac{L\Delta}{\delta^{5/2}T}
+\sqrt{\frac{L\Delta\sigma^2}{\delta^{7/2}T}}\right).
$$

If $2L\Delta\le\epsilon^2$, the reference can return $x_0$ at its incurred cost. Otherwise take integer $T\ge 2+128/(3\delta)+(128\sigma)^2/(9\sqrt{\delta}L\Delta)$ and $K=\lceil T/\tau\rceil$. Extending the analysis to $K\tau$ steps in (73) bounds the first-$T$ average by $B_T=16\Delta/(\delta\eta T)+(K\tau/T)\,32\beta_1\sigma^2/(3\delta)$. For a sufficient reference budget at accuracy $\epsilon$, use the least such $T$ with $B_T\le\epsilon^2$ and count its $T$ executed steps. Use the same supplied parameter bounds in tuning and accounting. An independent uniform index over the first $T$ iterates gives the same expected squared-gradient guarantee, with no best-iterate oracle or stored trajectory. With the profile's tolerance $\epsilon^2$, the two accuracy-driven query terms are $L\Delta/(\delta^{5/2}\epsilon^2)$ and $L\Delta\sigma^2/(\delta^{7/2}\epsilon^4)$, in addition to the minimum horizon and integer rounding.

### Resource Reference

Algorithm 5 calls the one-sample full block-gradient oracle once per step. At common period $\tau$, the first $T$ updates use $N\lceil T/\tau\rceil$ block basis draws, including initialization. Use the same tuning for both query and refresh comparisons. Per block, a dense implementation stores the basis and compressed momentum in $O(r_\ell(m_\ell+n_\ell))$ words and uses $O(m_\ell n_\ell r_\ell)$ arithmetic per step for projection and lifting. At a refresh, generating the basis by Gaussian sampling and thin QR costs $O(\min\{m_\ell,n_\ell\}r_\ell^2)$ arithmetic; forming the basis overlap and applying it to momentum costs $O((m_\ell+n_\ell)r_\ell^2)$. These are implementation counts, excluding the oracle's own evaluation cost. Include dense gradients, temporary bases, and actual workspace in peak memory; persistent optimizer storage excludes the model parameters themselves.

## Allowed Assumptions and Scope

- In A, compare the problem class, oracle access and required prior information. Conditions implied by the stated model add no restriction. A moment or regularity condition that excludes admissible instances narrows the class. If a variant also needs access beyond the fresh-sample oracle (for example, paired evaluations of one sample), state that model change separately and charge every state evaluation. Do not score an improvement obtained with stronger access as a like-for-like result.
- The class and inputs must leave a qualifying stationary point to be found. An instance already at the target may terminate immediately.
- Claims limited to isotropic noise, convex or PL objectives, or a fixed favorable gradient subspace do not establish a general result for the profile's stochastic nonconvex class. Assess the loss of scope explicitly. A deterministic or noise-free bound is a useful special case, not a substitute for the stochastic guarantee.
- Rank, draw, work, and persistent state budgets are part of the declared model. Hard instances may be a subclass. A lower bound for a narrower update or refresh rule applies to that rule unless a transfer proof is supplied.

## Scoring

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Require a feasible positive-accuracy stochastic guarantee under the rank and persistent-storage constraints. L_MATCH is optional. The eligible total is 10 + A + U + L_MATCH + C.

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. Assumptions, tuning and oracle access | **15** Relax a genuine objective, information or stochastic-oracle prerequisite at comparable query, rank, storage and refresh budgets. | **20** Prove the attained necessity boundary for these prerequisites at the required stochastic output guarantee and budgets. |
| U. Stochastic queries | **15** Strictly improve the complete query budget at matched squared-gradient accuracy, ranks, dimensions, noise, storage and refresh budgets. Include any active minimum horizon. | **20** Match the attainable query upper bound up to universal constants over the full evaluated range and admissible methods, including positive noise, genuine rank reduction and every active horizon term. |
| C. Auxiliary costs | **20** Reduce a separately charged overhead without an offset at the same accuracy and query and refresh budgets. Include basis construction, transport, dense temporary workspaces and peak live storage. | **30** At those budgets, including genuine rank reduction, prove that one implementation attains the minimum for the full overhead vector, or prove an optimal tradeoff among its charged costs. |

- **L. Independent matching lower bound.** **0** No applicable quantitative limitation is established. **10** Prove an applicable quantitative limitation with partial coverage or a remaining polynomial gap in an active parameter. **20** Match the attained upper bound up to explicitly identified logarithmic factors on the declared common domain. Align the oracle and allowed algorithms, accuracy, noise, ranks, dimensions and refresh and storage budgets. Include a nontrivial proper-rank family and account for every active polynomial dependence of the claimed match.

C = 0 for a verified uncompensated fixed-factor increase at unchanged asymptotic order or an uncompensated asymptotic loss.

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same guarantee and other budgets, an implementation that attains the proved minimum cost earns full credit for that item. For a joint cost vector, attaining all applicable resource lower bounds in the same run suffices. An attained tradeoff also earns full credit if every admissible alternative that reduces one scored cost must increase another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete. L is optional and adds 0, 10 or 20 points. Award 10 for an applicable quantitative limitation with partial coverage or a remaining polynomial gap. Award 20 for matching the submitted upper bound up to explicit logarithmic factors on a common domain including genuine rank reduction. At ordinary parity the total is 40, 50 or 60.

## Comparison and Accounting Rules

- Compare accuracy, variance, all block ranks and dimensions, and the admissible refresh and oracle budgets on a common domain. Treat an improvement in query complexity bought by additional refreshes, computation, or memory as a tradeoff, with the costs shown explicitly.
- Separate uniform expected energy at a fresh draw from the energy of a gradient correlated with a reused basis. Do not assume that fresh-draw projection identities hold at every later step. Count a mini-batch of size $b$ as $b$ full block-gradient queries; distinguish updates, calls, and basis draws.
- Compare the upper and lower bounds in the answer's declared setting, with the same resource and output criterion. Grade L on its stated common domain and tolerance. Award the U maximum only when a matching argument covers the complete evaluated query guarantee. Record both scopes if the same proof supports both items. A lower bound ignoring ranks can still apply to a rank-constrained class, but does not establish rank optimality if the upper bound has an unmatched polynomial rank factor.
- Include preprocessing, basis generation, transport, dense temporary storage, and output selection. Count changes to the proved rate under $U$ and separate implementation overhead under $C$; do not penalize the same cost twice.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A | Comparison | 0, 10, 15, 20 |
| U | Comparison | 0, 10, 15, 20 |
| L_MATCH | Independent award | 0, 10, 20 |
| C | Comparison | 0, 10, 20, 30 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
