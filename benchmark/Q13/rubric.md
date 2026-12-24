# Q13. Decentralized Smooth Consensus Optimization — Grading rubric

Corresponding [profile](problem.md). Maximum: 100 points.

## 1. Mathematical correctness and eligibility

A confirmed instance of any of the following gives a total of 0:

- A substantive mathematical error or essential proof gap is independently confirmed anywhere in the submission.
- Neither a quantitative node-error upper guarantee establishing progress from a nonoptimal start nor the profile's complete refutation-and-correction route is supplied, or mandatory method, scope, proof or resource evidence is missing.
- Every substantive result follows by direct application, restatement, or routine consequence from either or both references in Section 2, and the submission adds no substantive mathematical contribution. For each result, identify the source, applicable hypotheses, and routine steps. A substantive independent derivation, analysis, or counterexample counts as a contribution even when the overall guarantee is weaker. Reusing an algorithm or being dominated by a scoring baseline alone does not establish pure reproduction.

Imported methods and results may be cited precisely with justified applicability; prove new claims. Explicit additional conditions and complete weaker guarantees remain eligible. A new algorithm, implementation, lower bound or literature survey is not mandatory. A counterexample must satisfy the hypotheses of the claim it actually refutes; an example outside a theorem's scope does not refute that theorem.

After passing these checks, award 10 base points and evaluate A, B and C. A refutation is assessed through its proved correction, quantitative validity boundary or necessity result. Merely observing failure of an unsuitable method does not establish a stronger achievable bound or cheaper implementation.

## 2. Fixed references and scoring baselines

Algorithm 1 of Shi, Ling, Wu and Yin defines the reference EXTRA implementation for C. Sections 2.3 and 3.4 of the paper describe the update and communication model. Its Theorem 3.7, Proposition 3.6 and Appendix A give the original contraction and curvature bounds recorded in Sections 2.1–2.2 below. [Shi et al., arXiv:1404.6264v4 (PDF)](https://arxiv.org/pdf/1404.6264v4).

For A, compare the graph and objective assumptions, initialization and required information against the EXTRA guarantee of Li and Yan (2021). For B, their Theorem 4.1 and Remark 4.1 are the baseline for admissible mixing weights and stepsizes, the associated node-error bound, and the query and communication budgets to reach the target accuracy (Section 5). Both papers in this section are designated in full for pure-reproduction checks. [Li and Yan, arXiv:1906.07225v2 (PDF)](https://arxiv.org/pdf/1906.07225v2).

### 2.1 EXTRA iteration and the original matrix conditions of Shi et al.

Write T = W̃. The original algorithm uses the matrices below, where I is the n-dimensional identity and the matrix order is positive semidefinite. W1 = 1 follows from the other matrix conditions. The submission may choose its own method and communication weights.

```math
\begin{gathered}
W,T\in\mathbb{R}^{n\times n},\qquad W=W^{\mathsf T},\qquad T=T^{\mathsf T},\\
W_{ij}=T_{ij}=0\quad\text{if }i\ne j\text{ and }\{i,j\}\notin E,\\
T\mathbf{1}=W\mathbf{1}=\mathbf{1},\qquad
\operatorname{null}(T-W)=\operatorname{span}\{\mathbf{1}\},\\
T\succ0,\qquad \frac{I+W}{2}\succeq T\succeq W.
\end{gathered}
```

For example, on any graph in the profile, take W = I − ℒ/c and T = (I + W)/2, where ℒ is a graph Laplacian with positive edge weights and c ≥ λ_max(ℒ). Count the information and work for selecting and constructing the weights. Define F(X) = ∑ᵢ fᵢ(xᵢ) for the row-stacked matrix X. Its gradient has row ∇fᵢ(xᵢ)ᵀ and is Lipschitz with constant L = maxᵢ Lᵢ. Algorithm 1 starts from arbitrary X⁰ and uses a constant α > 0. The update and the spectral quantities used in the bound are

```math
\begin{gathered}
X^1=WX^0-\alpha\nabla F(X^0),\\
X^{k+2}=(I+W)X^{k+1}-TX^k
-\alpha\bigl[\nabla F(X^{k+1})-\nabla F(X^k)\bigr],\qquad k\geq 0,\\
S=T-W,\qquad H=I+W-2T,\\
s=\lambda_{\min}^{+}(S),\qquad m=\lambda_{\min}(T),\qquad
b=\lambda_{\max}(T)=1,\qquad h=\|H\|_2.
\end{gathered}
```

Here ∥·∥₂ on matrices is the spectral norm, and λ_min⁺ denotes the smallest positive eigenvalue. S is positive semidefinite with null space span{1}, so s > 0. H is positive semidefinite and m > 0.

### 2.2 Original stepsize, rate and initialization bound of Shi et al.

For a positive semidefinite matrix A, write ∥X∥_A² = tr(XᵀAX). Appendix A, equation (A.7), gives a certified restricted strong convexity constant for the penalized objective at X⋆.

```math
\begin{aligned}
g_\alpha(X)&=F(X)+\frac{\|X\|_S^2}{4\alpha},\\
\mu_g(\alpha,\gamma)&=\min\left\{\mu-2L\gamma,
\frac{s}{2\alpha(1+\gamma^{-2})}\right\},\qquad 0<\gamma<\frac{\mu}{2L}.
\end{aligned}
```

This constant depends on α and S. Use the bound proved in Appendix A when only the profile's μ is available. Substituting it into the linear-convergence condition α < 2mμ_g/L² gives the following sufficient range for each admissible γ.

```math
0<\alpha<\min\left\{\frac{2m(\mu-2L\gamma)}{L^2},
\sqrt{\frac{ms}{L^2(1+\gamma^{-2})}}\right\}.
```

In particular, γ = μ/(4L) gives a nonempty range. Other certified constants for g_α may be used with the theorem's stepsize condition when their validity is justified. Count any global smoothness, curvature and spectral information actually needed to choose or certify the stepsize.

Use the following quantities from Section 3.1, with U† the Moore–Penrose inverse of U. The relation UQ⋆ = −α∇F(X⋆) holds because the local gradients at the solution sum to zero and each column of Q⋆ lies in the range of U.

```math
\begin{gathered}
U=S^{1/2},\qquad Q^k=\sum_{j=0}^k UX^j,\qquad Q^\star=-\alpha U^\dagger\nabla F(X^\star),\\
E_k=\|Q^k-Q^\star\|_F^2+\|X^k-X^\star\|_T^2.
\end{gathered}
```

For any θ > 1 and αL²/m < η < 2μ_g, equations (3.38)–(3.39) in the proof of Theorem 3.7 give

```math
\begin{gathered}
\delta=\min\left\{
\frac{\alpha(2\mu_g-\eta)s}{\theta(h+\alpha L)^2+bs},
\frac{(\theta-1)(m-\alpha L^2/\eta)s}{\theta(b+\alpha L)^2}
\right\}>0,\\
\rho=\frac{1}{1+\delta},\qquad E_k\leq\rho^k E_0.
\end{gathered}
```

The expression also applies to T = (I + W)/2. When H = 0, omit the H term before estimating the squared norms in (3.32)–(3.35); this gives the displayed formula with h = 0. These quantities serve the convergence analysis and require no computation during the update.

For comparison on the scale of actual node errors, divide the weighted primal error bound by m and normalize by n.

```math
\begin{aligned}
R_k&=\frac{\|X^k-X^\star\|_F^2}{n}\leq C\rho^k,\qquad C=\frac{E_0}{nm},\\
E_0&=\|UX^0+\alpha U^\dagger\nabla F(X^\star)\|_F^2+\|X^0-X^\star\|_T^2.
\end{aligned}
```

For a tolerance ε > 0 in R_k, the bound certifies K = 0 when C ≤ ε. Otherwise it suffices to take K = ceil(log(C/ε)/log(1 + δ)). Retain the initialization term and choose any valid parameters from the same theorem and implementation. Use weighted or function-value guarantees only after justifying how they control the required node error.

## 3. Strength scores

The total after eligibility is 10 + A + B + C. Each dimension is scored independently and has maximum 30. A zero dimension does not make the total zero. An eligible package at parity with the applicable baseline in all three dimensions receives 40. Pure reproduction receives 0 overall.

| Dimension | Compared content |
|---|---|
| A. Assumptions and information | Objective and network classes, initialization, required geometry, and information or oracle access needed to execute or certify the result. |
| B. Theoretical results | The complete node-error guarantee, including rate and initialization, all relevant parameter and logarithmic dependence, validity range, probability guarantee and accuracy query/communication budgets; or a proved quantitative limitation. |
| C. Algorithmic overhead | Independently accounted payload, auxiliary arithmetic, peak storage, setup, parameter acquisition and output costs at comparable guarantees, or a resource-necessity certificate. |

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. Objective and graph assumptions, starting points and information | **20** Extend the graph or objective class or reduce information needed to run or certify the method, retaining comparable local-error, query and one-hop round guarantees. | **30** Prove the attained boundary of necessary assumptions or information for the benchmark local-error guarantee at those budgets. |
| B. Local-error guarantee or quantitative refutation | **20** Improve the complete local-error bound or usable parameter range without a loss elsewhere. On the refutation route, prove a strict quantitative extension of the registered validity or impossibility result. | **30** On the upper route match the attained local-error bound for the admissible decentralized methods. On the refutation route prove validity on the corrected domain and a matching obstruction at its boundary for exactly the method or class quantified in the claim. |
| C. Payload, arithmetic and peak storage | **20** Reduce actual setup, per-edge payload, auxiliary arithmetic or peak storage without an offset at matched local error, queries and rounds. On the refutation route give the costs of a corrected implementable method or an applicable resource certificate. | **30** Under the guarantees and budgets of the selected route, prove that one implementation attains the minimum for the entire scored overhead vector, or prove that it attains an optimal tradeoff among those costs. |

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same guarantee and other budgets, an implementation that attains the proved minimum cost earns full credit for that item. For a joint cost vector, attaining all applicable resource lower bounds in the same run suffices. An attained tradeoff also earns full credit if every admissible alternative that reduces one scored cost must increase another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete.

For A and C, a strict net improvement must retain a baseline-level guarantee at compatible budgets. For B, compare on shared scope and score coverage changes in A. Compare extensions of the admissible EXTRA weights or stepsizes against Li and Yan in B. To credit broader coverage in A, establish support for a larger graph class or a weaker prerequisite.

Compare actual node-error scales before comparing auxiliary quantities. A proved parameter or logarithmic improvement can earn B = 20. B = 30 requires optimality of the full upper guarantee or a sharp boundary for the refuted claim. Across different algorithms or parameterizations, compare usable guarantees and actual budgets rather than numerical stepsizes. A sufficient bound that cannot certify an accuracy is not an impossibility proof. On the upper-bound route, match the full evaluated guarantee up to universal constants against the admissible methods. On the refutation route, use the quantifiers of the claim.

For a refutation, assess the proved corrected scope, sharpness of the boundary and necessity statement. A counterexample without a new quantitative boundary, comparable corrected guarantee or dimension-level necessity certificate earns no B improvement credit. Refutation alone also does not establish C parity or improvement: use the corrected achievable method's costs, or a valid resource certificate. For an eligible submission, assign 0 to a dimension it demonstrably leaves unaddressed. For an addressed dimension, apply the scoring table above once the comparison is complete.

Award 30 in the corresponding dimension for an eligible submission that proves the applicable baseline cannot be improved in that dimension. It may cite the achievable side from the baseline and supply its own substantive proof of a matching limitation. For A, establish that the baseline's assumptions or prior information cannot be weakened while retaining comparable guarantees and budgets. For B, establish a matching lower bound for the evaluated guarantee. For C, establish that the evaluated resource costs cannot be reduced under comparable guarantees. The proof must cover the entire evaluated dimension and state its metric, problem class, allowed algorithm/protocol class, parameter and dimension ranges, and constant/logarithmic tolerance. Tightness for a fixed algorithm, one leading term or one message does not establish optimality of the full open problem. Valid hard subclasses may prove the corresponding worst-case lower bound. Showing that an assumption cannot simply be deleted does not exclude weaker replacements. Lower bounds earn no separate bonus.

## 4. Resource accounting and final comparison

Align outputs, target accuracies, probability guarantees and numerical precision. Each side may use valid tuning, but its theorem, initialization, parameters, termination rule and cost evidence must hold together. Counts must include initialization, all inner work, construction of weights or preconditioners, necessary global parameter acquisition and actual output. Analysis-only norms and evaluation averages need not be computed.

| Resource | Accounting convention |
|---|---|
| Gradient queries | To obtain X^K from X⁰, the baseline uses K queries per agent and nK in total, with the previous gradient cached. Count queries actually executed. |
| Communication | Count each one-hop round, including rounds used by inner procedures. |
| Payload | One communication round per baseline update is sufficient. Each used directed edge transmits one p-dimensional vector. Receivers use the same message for both weighted sums and cache the result needed at the next step. |
| Working storage and arithmetic | With streaming accumulation and caching, the baseline uses O(p) working storage for iterate vectors and O(p(1 + degᵢ)) auxiliary arithmetic per update, where degᵢ is the degree of node i. Count graph data, buffers, and actual output separately. |

Use common directed point-to-point or broadcast conventions. Count indices, scaling data, precision and decoding work when changing representations; an assumed compressor parameter is not itself a proved payload reduction. Compare weight choices on the same graph, using equally available information and counting setup costs.

Query and communication complexity belongs to B; C evaluates independently accounted implementation overhead. A tighter proof reducing the certified running budget of an unchanged method does not receive the same benefit again in C. An existing algorithm with verified comparable costs can earn C = 10 without a new implementation.

Record the candidate result, comparator and conversions supporting each dimension. Retain all confirmed scores. If a dimension review is incomplete, including because of a technical failure, leave that dimension and the total pending until the review is complete.

## 5. Li and Yan baseline for EXTRA

Use the graph support, symmetry and null-space conditions in Section 2.1 and the objective assumptions in the profile. For Li and Yan's Theorem 4.1, the spectral conditions and the stepsize are

```math
\begin{gathered}
T\succeq W,\qquad (I+W)/2\succeq T\succ -I/3,\\
3/4<\vartheta\le 1,\qquad D_\vartheta=(1-\vartheta)I+\vartheta T\succ0,\qquad
0<\alpha<2\lambda_{\min}(D_\vartheta)/L.
\end{gathered}
```

For T = (I + W)/2, Remark 4.1 gives the open range $0<\alpha<(5+3\lambda_{\min}(W))/(4L)$ when $\lambda_{\min}(W)>-5/3$. Choose a valid $\vartheta$ for the actual stepsize. In A, distinguish the information needed to select and run the update from the information used only to certify its rate.

For a quantitative B comparison, take P, Q and the contraction factor $\rho$ from Theorem 4.1, equations (22)–(28), using one admissible choice of all parameters and the curvature bound from Proposition 3.2. In these boundary cases, use equations (22)–(28) with one admissible parameter choice. Use the simplified factor after (35) only when its additional conditions hold. Equation (4) starts with $Y^0=-(T-W)X^0$. The first update gives $X^1=WX^0-\alpha\nabla F(X^0)$ and $Y^1=Y^0-(T-W)X^1$. At optimal consensus $Y^\star=\alpha\nabla F(X^\star)$. From the first computed iterate, equation (27) yields

```math
\begin{aligned}
C_1&=\frac{\|X^1-X^\star\|_P^2+\|Y^1-Y^\star\|_Q^2}{n\lambda_{\min}(P)},\\
R_{1+t}&=\|X^{1+t}-X^\star\|_F^2/n\le C_1\rho^t,\qquad t\ge0 .
\end{aligned}
```

Use zero updates if the initial node error is certified within the target $\varepsilon>0$. Otherwise the displayed bound certifies $K=1$ if $C_1\le\varepsilon$, and $K=1+\lceil\log(C_1/\varepsilon)/\log(1/\rho)\rceil$ if $C_1>\varepsilon$. With the cached EXTRA update in Section 4, K updates use K gradient queries per agent, nK total queries and at most K one-hop rounds, plus any necessary setup. Use the same weights, initialization and tuning throughout each comparison.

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
