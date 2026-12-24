# Q38. Convex Decentralized Stochastic Optimization over Time-Varying Networks — Grading rubric

Corresponding [problem statement](problem.md). Maximum: 100 points.

## 1. Mathematical correctness and eligibility

A confirmed instance of any of the following gives a total of 0:

- A substantive mathematical error or essential proof gap is independently confirmed anywhere in the submission.
- The submitted method falls outside the profile's decentralized stochastic first-order model, for example by directly querying Hessians or additional objective values during execution. Curvature estimates constructed from allowed stochastic gradient queries, local history, and received messages are permitted at their actual cost.
- A missing finite-horizon upper guarantee for optimization error or disagreement, incompatible run settings for the two guarantees of the same method, or missing method, conditions, reasoning or resource evidence needed to verify them. Separate or joint bounds are allowed.
- All results follow by directly applying, restating, or taking routine consequences of the designated reference and the submission makes no substantive mathematical contribution. A correct and complete submission with a substantive mathematical contribution remains eligible even if its guarantee is weaker. Identify the source result, applicable hypotheses, and routine steps for each claim.

Existing methods and upper guarantees may be cited precisely with justified applicability; prove new results. Complete results under explicitly stated additional conditions remain eligible, with coverage changes scored in A. Lower bounds, necessity and optimality proofs are optional and may supply the main new contribution, but the mandatory applicable upper guarantees must still be given or cited. Neither reaching the baseline nor designing a new algorithm is an eligibility requirement.

## 2. Fixed scoring baseline

Sulaiman A. Alghunaim, [*Stochastic Gradient Tracking over Time-Varying Networks: One-Step Lyapunov Analysis*, arXiv:2608.16271v1](https://arxiv.org/html/2608.16271v1).

The sole scoring baseline is the gradient-tracking iteration in equations (7a)–(7b) and the joint finite-horizon bound for convex objectives in Theorem 2, equations (35)–(36). Use Appendices B.7–B.8 for component bounds and initialization. For horizon-dependent tuning, apply Corollary 3 where its conditions hold and account for the information needed to choose the stepsize.

Use this paper version as the sole reference for pure-reproduction checks. The baseline remains fixed for this version of the benchmark.

### 2.1 Reference model and iteration

The reference uses the objective assumptions in the problem, deterministic nonnegative doubly stochastic window mixing, conditionally centered gradient errors with bounded second moments, conditional independence of simultaneous samples across agents, and arbitrary deterministic initialization. It assumes no global bound on gradients or heterogeneity. The stepsize cap below can be implemented using an upper bound on L, an integer upper bound on τ and an upper bound on λ below 1; account separately for additional information used in horizon-dependent tuning. Using future matrices to define an analytical norm does not mean the algorithm needs future matrices.

The formulas below give the baseline iteration and its initialization. Submissions may use any method allowed by the problem.

```math
\begin{aligned}
s_i^k&=\nabla F_i(x_i^k;\xi_i^k), & g_i^0&=s_i^0,\\
x_i^{k+1}&=\sum_{j=1}^N w_{ij}^k(x_j^k-\alpha g_j^k),\\
g_i^{k+1}&=\sum_{j=1}^N w_{ij}^k g_j^k+s_i^{k+1}-s_i^k.
\end{aligned}
```

A fresh gradient is drawn at the new point; the previous gradient is stored and reused. The stepsize α > 0 does not vary with k within a run.

### 2.2 Quantities and initialization

K is a nonnegative integer counting updates. These comparison definitions do not prescribe notation, error measures or proof tools for candidates.

```math
\begin{aligned}
\bar{x}^k&=\frac{1}{N}\sum_{i=1}^N x_i^k,\\
X_k&=\mathbb{E}\bigl[\|\bar{x}^k-x^\star\|^2\bigr],\\
D_k&=\frac{1}{N}\sum_{i=1}^N\mathbb{E}\bigl[\|x_i^k-\bar{x}^k\|^2\bigr],\\
H^\star&=\frac{1}{N}\sum_{i=1}^N\|\nabla f_i(x^\star)\|^2,\\
\eta&=\frac{1-\lambda}{2\tau},\qquad \delta=\frac{1-\lambda^2}{\tau},\\
Q&=1+\frac{8}{\eta^2}=1+\frac{32\tau^2}{(1-\lambda)^2}.
\end{aligned}
```

Let x̂ᵏ stack the node deviations from their average and let G⋆ stack the local gradients at the optimizer. Both vectors have dimension Nd. In the following formulas, I denotes the identity of the indicated dimension and ⊗ denotes the Kronecker product.

```math
\begin{aligned}
\Psi_0(k)&=I_{Nd},\\
\Psi_r(k)&=(\widetilde W_{k+r-1}\cdots\widetilde W_k)\otimes I_d,\qquad r\geq 1,\\
R_k&=\delta\sum_{r=0}^{\infty}\Psi_r(k)^{\mathsf T}\Psi_r(k),\\
\|u\|_R^2&=u^{\mathsf T}Ru,\qquad \delta I_{Nd}\preceq R_k\preceq I_{Nd},\\
E_0&=\frac{1}{N}\left(\|\hat{x}^0\|_{R_0}^2+
\frac{2\alpha^2}{\eta^2}\|G^\star\|_{R_0}^2\right)\\
&\leq D_0+\frac{2\alpha^2}{\eta^2}H^\star.
\end{aligned}
```

Matrix inequalities use the positive-semidefinite order. E_0 follows from the reference initialization. H⋆ is a finite instance-dependent quantity, not a new uniform heterogeneity assumption or a free tuning input. Converting E_0 to an upper bound must retain the resulting parameter losses; improving a loosened comparator alone does not establish improvement over its exact initialization dependence.

### 2.3 Convex baseline

Theorem 2, equations (35)–(36), uses the following comparison conventions:

```math
\begin{aligned}
F_K&=\frac{1}{K}\sum_{k=0}^{K-1}\mathbb{E}\bigl[f(\bar{x}^k)-f(x^\star)\bigr],\\
D_{\mathrm{avg},K}&=\frac{1}{K}\sum_{k=0}^{K-1}D_k.
\end{aligned}
```

For every K ≥ 1, the following run-constant stepsizes give

```math
\begin{aligned}
0<\alpha&\leq\alpha_{\max}=\frac{\delta}{\sqrt{480}\,L\sqrt Q},\\
F_K+LD_{\mathrm{avg},K}&\leq B_K(\alpha),\\
B_K(\alpha)&=\frac{8X_0}{3\alpha K}+\frac{40LE_0}{\delta K}
+\frac{8\alpha\sigma^2}{3N}+\frac{40\alpha^2QL\sigma^2}{\delta}.
\end{aligned}
```

The first pair of bounds below follows by nonnegativity of the two errors in the joint bound. Component comparisons must also include the bounds from Appendix B.7, equations (129) and (131), given below.

```math
\begin{aligned}
F_K&\leq B_K(\alpha),\qquad D_{\mathrm{avg},K}\leq\frac{B_K(\alpha)}{L},\\
F_K&\leq\frac{2X_0}{\alpha K}+\frac{24LE_0}{\delta K}
+\frac{2\alpha\sigma^2}{N}+\frac{24\alpha^2QL\sigma^2}{\delta},\\
LD_{\mathrm{avg},K}&\leq\frac{8LE_0}{\delta K}+\frac{F_K}{3}
+\frac{8\alpha^2QL\sigma^2}{\delta}.
\end{aligned}
```

Eliminate F_K in the second inequality using the reference's own optimization bound. Convexity converts averaged function-gap bounds to a function-gap bound at the time-averaged point; the reverse implication requires proof.

Equations (126)–(127) in Appendix B.7 also give the following component bounds before the coefficients are relaxed. Use the same stepsize for both.

```math
\begin{aligned}
u&=\frac{\alpha^2QL^2}{\delta^2},\\
F_K&\leq\frac{1}{1-240u}\left[
\frac{X_0}{\alpha K}+\frac{12LE_0}{\delta K}
+\frac{\alpha\sigma^2}{N}+\frac{12\alpha^2QL\sigma^2}{\delta}\right],\\
LD_{\mathrm{avg},K}&\leq\frac{8LE_0}{\delta K}+160uF_K+\frac{8\alpha^2QL\sigma^2}{\delta}.
\end{aligned}
```

For K ≥ 1, X_0 > 0 and σ > 0, the stepsize in Corollary 3, equation (135), can be substituted into Theorem 2 or the component bounds above.

```math
\alpha_K=\min\left\{\sqrt{\frac{NX_0}{\sigma^2K}},
\left(\frac{X_0\delta}{15QL\sigma^2K}\right)^{1/3},\alpha_{\max}\right\}.
```

Retain the dependence on X_0 and other parameters, and count the information needed for tuning. If X_0 = 0 the formula gives a zero step. If σ = 0 it contains a zero denominator. Use a valid positive stepsize from Theorem 2 or a separately justified rule in these cases.

## 3. Result strength

An eligible submission receives 10 base points plus its actual item scores, up to 100. Check an attained full-item optimum first, then a strict net improvement. Check the submitted result and any imported necessity or lower-bound theorem on their common class, information, parameter range, output and budgets. A completed comparison at parity gives 40 overall when the regular items are all at parity and no independent award is claimed.

| Item | Scored quantity | Weaker or absent | Parity or award reference | Strict improvement | Attained and proved optimum |
| --- | --- | --- | --- | --- | --- |
| A | Convex objectives, noise, time-varying networks, initialization and known information at a baseline-level guarantee. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for strictly enlarged coverage or less prior information with matched guarantees and no new restriction. | 30 for a proved necessary boundary for the attained guarantee against all comparable relaxations, or proof of reaching the prespecified maximal class when full coverage is the express criterion. Merely working on the reference class establishes parity. |
| B | Both finite-horizon optimization and disagreement guarantees for compatible runs. Improvement in one with no loss in the other can establish a net gain. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict gain in the complete item on an identified nontrivial regime without deterioration elsewhere. | 30 for an attained sharp limit for the complete stated quantity, with all applicable parameters, outputs, methods and budgets matched. |
| C | Independent payload, auxiliary operations, preprocessing, coordination and peak storage at a baseline-level pair of guarantees. | 0 for an uncompensated loss in the scored quantity. | 10 for equivalence, a proved tradeoff or an ordering that remains undetermined after completed review. | 20 for a strict net saving in the complete resource vector at the same guarantee. | 30 for an attained minimum over admissible implementations or a proved optimal tradeoff for the complete cost vector. |

At matched guarantees and budgets, award full credit for an attained minimum over all admissible implementations. For a jointly scored cost vector, award the same credit for an attainable vector if reducing any scored cost would require increasing another. If a lower bound covers only part of the vector, grade the complete vector on its independent evidence of net savings, parity or a tradeoff.

An improvement or optimality award in A or C must retain a baseline-level guarantee. Compare B on the common applicable scope, using the baseline results applicable there; score changes in coverage separately in A. Explicitly stronger conditions may receive 0 in A while earning the appropriate scores elsewhere.

In B, evaluate both optimization and disagreement bounds. Improving one may earn the improvement tier if the other is no worse than the baseline under compatible settings. No joint formula, time-averaged output or particular metric is prescribed; justify any output conversion. A 1/K initialization decay or a matching leading noise rate alone does not establish parity of the complete guarantee.

For theoretical orders, retain relevant parameters and logarithms and allow universal constant factors independent of problem parameters; improving only such constants does not establish a strict gain or optimality in B. A larger stepsize range counts only if it improves the usable guarantee under the same parameterization. Methods without a natural stepsize are compared through their actual guarantees. Convert alternative error measures to the control required by the task; rescaling an error does not improve the noise dependence.

A submission may cite the baseline upper guarantee if it meets the mandatory requirements and its applicability is justified. Award 30 in the corresponding dimension for a rigorous proof that the applicable baseline is unimprovable. A concerns whether assumptions or prior information can be weakened at comparable guarantees and budgets. B concerns matching lower bounds for the evaluated guarantees. C concerns minimum resource costs at comparable guarantees. The proof must cover the complete evaluated dimension and state the metric, problem class, allowed algorithm or protocol class, parameter range, and constant or logarithmic tolerance. Tightness for a fixed algorithm does not establish optimality over the full method class allowed by the task; tightness of a leading term does not establish optimality of a complete finite-horizon bound. A valid hard subclass may establish the corresponding worst-case lower bound. Showing that an assumption cannot simply be deleted does not rule out weaker replacements. Lower bounds earn no separate bonus and do not automatically establish parity or optimality in other dimensions.

## 4. Resource accounting and comparison

For each side, the method, theorems, tuning, output and costs must be compatible. Each may use its own valid policy; do not combine best components that cannot hold together. Align target errors, probability guarantees and numerical precision. Count initialization, internal queries and communication, tuning and actual output formation; evaluation-only averages need not be computed. Batching or inner loops do not provide free outer-iteration acceleration.

Query and communication budgets enter the bounds in B; C compares independently accounted implementation costs. A tighter analysis of an unchanged method that reduces its certified budget does not earn the same improvement again in C. An existing method with verified costs equivalent to the baseline may receive 10 points in C without a new implementation or algorithm.

The reference costs for K complete state updates, derived from its iteration, are:

| Resource | Reference cost |
|---|---|
| Stochastic-gradient queries | K+1 per agent, N(K+1) network-wide, including initialization and the final tracker update. |
| Communication | K synchronous slots, at most one round of one-hop exchange per slot; empty slots carry no messages. |
| Payload | Each positive directed non-self edge carries two d-dimensional vectors per update. The total is given below. |
| Auxiliary arithmetic and storage | Streaming neighbor accumulation uses O(d(1 + deg_in(i,k))) non-oracle arithmetic per agent per update and O(d) model-vector working storage; deg_in is the in-degree. |

Let ℰₖ denote the positive directed non-self edges at step k. The following expression counts the scalars transmitted over K steps.

```math
2d\sum_{k=0}^{K-1}|\mathcal{E}_k|.
```

Add actual graph data, message buffers, tuning and output costs. Use common point-to-point or broadcast conventions and numerical precision; convert changed encodings to common cost units. The analytical time-varying norm need not be computed at runtime. If the final output does not need a complete final update or query, account for the executed prefix under the same termination convention.

When only x⁰ through x^(K−1) are used and no tracker is output, the reference needs K−1 communication slots and K−1 gradient queries per agent. At K = 1 it uses only the initial points. Count any extra work needed to form the actual output.

For positive target accuracies in optimization and disagreement, the following is a sufficient condition for the baseline.

```math
B_K(\alpha)\leq\min\{\varepsilon_f,L\varepsilon_d\}
\quad\Longrightarrow\quad F_K\leq\varepsilon_f
\quad\text{and}\quad D_{\mathrm{avg},K}\leq\varepsilon_d.
```

Alternatively, use the component bounds in Section 2.3 with a common stepsize. Each side must certify the same pair of accuracies in one compatible run.

Record candidate results, reference locations and reasons for each score. An incomplete review or an evaluation infrastructure failure leaves the affected dimension and total pending. Confirmed mathematical errors, missing mandatory content or pure reproduction still follow Section 1.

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
