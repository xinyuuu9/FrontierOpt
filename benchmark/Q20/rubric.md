# Q20. Accuracy and Query Complexity for Convex Optimization with an Inexact First-Order Oracle — Grading rubric

Evaluator-only companion to the [problem statement](problem.md).

## 1. Fixed Baseline and Reproduction References

The comparison baseline and designated reproduction references for this benchmark version are:

- **[DGN14]** O. Devolder, F. Glineur, Yu. Nesterov, *First-order methods of smooth convex optimization with inexact oracle*, Math. Program. Ser. A **146** (2014) 37–75, [DOI 10.1007/s10107-013-0677-5](https://doi.org/10.1007/s10107-013-0677-5).
- **[IGM13]** O. Devolder, F. Glineur, Yu. Nesterov, *Intermediate gradient methods for smooth convex problems with inexact oracle*, CORE Discussion Paper 2013/17 (22 April 2013), [Optimization Online 4279](https://optimization-online.org/2014/03/4279/).
- **[SIGM16]** P. Dvurechensky, A. Gasnikov, *Stochastic intermediate gradient method for convex problems with stochastic inexact oracle*, J. Optim. Theory Appl. **171** (2016) 121–145, [DOI 10.1007/s10957-016-0999-6](https://doi.org/10.1007/s10957-016-0999-6); [arXiv:1411.2876v2](https://arxiv.org/abs/1411.2876v2).
- **[UIGM21]** D. Kamzolov, P. Dvurechensky, A. Gasnikov, *Universal intermediate gradient method for convex problems with inexact oracle*, Optim. Methods Softw. **36** (2021) 1289–1316, [DOI 10.1080/10556788.2019.1711079](https://doi.org/10.1080/10556788.2019.1711079); [arXiv:1712.06036v2](https://arxiv.org/abs/1712.06036v2).

All four publications are designated for reproduction checks. Use the cited arXiv v2 texts for [SIGM16] and [UIGM21]. The corrected configurations below serve as strength comparators. Attribute a submitted repair to the fixed publications only when their applicable results or a demonstrated routine consequence cover it.

- The designated [IGM13] text is CORE Discussion Paper 2013/17.
- The oracle of the problem statement is the $(\delta,L)$-oracle of [DGN14, Definition 1, inequality (5)].

### 1.1 Baseline complexity

Write $\theta=\varepsilon/\delta>1$ and $\Lambda=LD/\delta$. The table records the switching-policy estimates of [IGM13, Section 5.5] for integer $1<\theta\le\Lambda+1$, using $D$ in the certificate. The iteration index is $k=n-1$ for $n$ calls. The middle and fast entries are real-valued estimates before rounding. For actual integer call counts use the stopping certificate below.

| Regime | Coefficients | Iterations $k$ |
|---|---|---|
| $1<\theta\le2$ | $\alpha_i=B_i=1$ (dual gradient method) | $\left\lceil\dfrac{\Lambda}{\theta-1}\right\rceil-1$ |
| $2<\theta<\theta_r$ | $\alpha_i=\frac{i+2}{2}$ for $i\le\theta-2$, then $\alpha_i=\frac\theta2$; $B_i=\alpha_i^2$ | between $\dfrac{4\Lambda}{\theta^2}-1$ and $\dfrac{6\Lambda}{\theta^2}$ |
| $\theta>2,\ \theta\ge\theta_r$ | $\alpha_i=\frac{i+2}{2}$, $B_i=\alpha_i^2$ (fast gradient method) | at most $2\sqrt{\dfrac{2\Lambda}{\theta-2}}$ |

Here $\theta_r$ is the unique root above 1 of $\frac23\theta^3+\frac12\theta^2-\frac{13}{6}\theta+1-4\Lambda=0$, so $\theta_r=\Theta(\Lambda^{1/3})$ as $\Lambda\to\infty$.

For real $\theta>1$, use [IGM13, Theorem 2] with $n$ oracle calls and $A_j=\sum_{i=0}^j\alpha_i$. For $1<\theta<2$ take $\alpha_i=B_i=1$ and $n=\max\{1,\lceil LD/(\varepsilon-\delta)\rceil\}$. For $\theta\ge2$ take $a=\theta/2$, $\alpha_i=\min\{(i+2)/2,a\}$ and $B_i=\alpha_i^2$. These satisfy (2.1)–(2.2). Stop once $(LD+\delta\sum_{i<n}B_i)/A_{n-1}\le\varepsilon$. Since $\sum B_i\le aA_{n-1}$ and $A_{n-1}\ge\min\{n^2/8,na/2\}$, $n=\max\{1,\lceil4\sqrt{LD/\varepsilon}\rceil,\lceil8LD\delta/\varepsilon^2\rceil\}$ suffices. The resulting reference order is
$$
N_{\mathrm{ref}}(\varepsilon)=
\begin{cases}
\Theta\!\left(1+\dfrac{LD}{\varepsilon-\delta}\right), & \delta<\varepsilon<2\delta,\\[8pt]
\Theta\!\left(1+\dfrac{LD\,\delta}{\varepsilon^2}+\sqrt{\dfrac{LD}{\varepsilon}}\right), & \varepsilon\ge2\delta .
\end{cases}
$$

### 1.2 Other results of the references relevant to scoring

- **Rates.** [DGN14, Theorems 2–3, (36)–(40)]: after $N$ calls, the primal average $\hat x_N$ and the dual average $\hat y_{N-1}$ each have gap at most $LR^2/(2N)+\delta$ in the Euclidean setting. [DGN14, Theorem 5, (44)]: the fast gradient method satisfies $f(y_k)-f^*\le\frac{4Ld(x^*)}{(k+1)(k+2)}+\frac{k+3}{3}\delta$.
- **Intermediate rates.** [IGM13, Section 7, power policy]: for every $p\in[1,2]$, $f(y_k)-f^*=O(Ld(x^*)/k^p)+O(k^{p-1}\delta)$.
- **Optimality within the method family.** [IGM13, Sections 4–5]: optimality of the coefficient policies within the IGM family, together with the relaxation lower bound $k\ge\frac{4\Lambda}{\theta^2}-1$ for that family. These are statements about coefficient choices, not lower bounds over all first-order methods.
- **Lower bounds for the full class.** [DGN14, Section 8.3] relates the exact-oracle error term $LR^2\Xi_1(k)$ and accumulation term $\delta\Xi_2(k)$. Under its hypotheses, use the order relation $\Xi_1(k)\Xi_2(k)=\Omega(1/(k+1))$.
  - **Nonsmooth Euclidean subclass.** DGN14 (17)–(20) bounds the variation of subgradients. To fix a valid normalization, take a ball of radius $R=\sqrt{2D}$ and a hard max of linear functions $h(u)=G\max_j\langle v_j,u\rangle$ with orthonormal $v_j$ and $G=\sqrt{L\delta}$. For an active slope $g$ the residual $h(v)-h(u)-\langle g,v-u\rangle$ is at most $\sqrt2 G\|v-u\|\le L\|v-u\|^2/2+\delta$. Thus $(h(u),g)$ is a valid oracle. Against $N$ deterministic calls in sufficiently high finite dimension, the resisting choice of $N+1$ orthogonal directions gives gap at least $GR/\sqrt{N+1}$. Hence $N+1=\Omega(LD\delta/\varepsilon^2)$. Use this order for scoring. The coefficient-policy relaxation in [IGM13, Section 4.2] applies within that method family.
  - **Exact-oracle bound.** Exact $L$-smooth functions belong to the class, so the classical bound $\Omega(\sqrt{LR^2/\varepsilon})$ also applies.
  - **Consequence.** The two lower-bound orders, together with the one-call minimum, match $N_{\mathrm{ref}}$ for $\varepsilon\ge2\delta$. For reproduction, check the actual lower-bound argument and its covered scope.
- **Near-floor complexity in the dimension-uniform black-box model (evaluator derivation).** Write $t=\varepsilon-\delta\in(0,\delta)$. Take a Euclidean ball of radius $\sqrt D$ for $u$ and the simplex $\Delta_m$ for $s$, with $m\ge\max\{2,\lceil\delta/t\rceil\}$. Use $d(u,s)=(\|u\|_2^2+D\|s-\mathbf1/m\|_2^2)/2$ and the corresponding product norm. All minimizers used below satisfy $d\le D$. For a convex $G$-Lipschitz hard instance $h$ with $G=\sqrt{Lt/2}$, set $F_i(u,s)=h(u)+(\delta-t)(1-s_i)$. Return $(h(u),(g,0))$, using a subgradient of norm at most $G$. The residual for $h$ is at most $2G r\le Lr^2/2+t$ for $r=\|u'-u\|_2$. The hidden term lies in $[0,\delta-t]$, so every $F_i$ has the same valid oracle. At the output choose $i$ with $s_i\le1/m$. An $\varepsilon$ guarantee would solve $h$ to accuracy at most $2t+(\delta-t)/m\le3t$. The deterministic nonsmooth black-box lower bound on the ball therefore gives $N+1=\Omega(G^2D/t^2)=\Omega(LD/t)$ in sufficiently high finite dimension. With the one-call minimum, this matches Section 1.1. With zero calls, affine functions of opposite slopes and arbitrarily large magnitude on a segment defeat a common output.
- Consequently $\delta$ is the infimum of dimension-uniform finite-call target accuracies. A finite uniform budget at $\varepsilon=\delta$ would also work at every $\delta+t$, contradicting the diverging lower bound. This derivation is evaluator evidence. For reproduction, use the designated publications.

### 1.3 Baseline prior information and costs

- **Stochastic and universal comparison methods.**
  - [SIGM16]: stochastic inexact oracle with variance $\sigma^2$, composite objective, and non-Euclidean prox-function. Expected objective-gap bound $O(LR^2/k^p+\sigma R/\sqrt k+k^{p-1}\delta)$ (Theorem 3.4), with large-deviation bounds and strongly convex restarts.
  - [UIGM21]: Hölder-smooth objectives with inexact oracle, composite objective, and inexact prox-mappings.
    - For strength comparisons use the following correction to [UIGM21, arXiv v2, Algorithm 1]. Compute the exact prox center $x_0$. After accepting the initial trial, set $z_0=y_0$ so that $z_0$ is the computed prox point for the initial model $\Psi_0$. The printed algorithm retains $z_0=x_0$, while the induction in Theorem 3.1 invokes the prox inequality for $\Psi_0$ at $z_0$. The correction reuses $y_0$. The algorithm then selects $L_k$ by backtracking from its initial estimate.
    - It uses one prox-mapping per inner iteration, with $B_k=\alpha_k^2L_k$.
    - With this correction, the base estimate holds at $y_0$ and the variational prox condition in [UIGM21] contributes at most $2\delta_p$ at each subsequent step. For internal tolerance $\eta>0$, (35)–(37) certify $\eta+2\delta_u\sum_{j\le k}B_j/A_k+(2k+1)\delta_p/A_k$ when $A_k\ge2D/\eta$. Use $\delta_p=0$ for exact solves. Compare only where the full expression meets the task target. For $\delta_u=\delta$, $\sum_{j=0}^k B_j\ge A_k$, so this certificate exceeds $2\delta$.
    - The switching policy (Section 6, Theorem 6.1) uses the internal tolerance $\eta$ and the error levels $\delta_u,\delta_p$. Its switched coefficients must satisfy both $c_k\ge1$ and $c_k\le\eta/(12\delta_u)$ when $\delta_u>0$.
- **Prior information.**
  - The switching policy of [IGM13] uses $L$ and $\theta=\varepsilon/\delta$; its stopping iteration uses $\Lambda=LD/\delta$ and $\theta$.
  - The corrected UIGM run uses an initial estimate $L_s$, the uncontrolled error $\delta_u$, an internal tolerance and $D$ for the stopping certificate. Charge the dependence on $L_s$ when bounding the number of calls. For a claim of unknown-$\delta$ adaptivity, check the information used in tuning and stopping and the accuracy range actually certified.
- **Costs per iteration.**
  - IGM Algorithm 1: one oracle call, one gradient-mapping solve ($\frac L2\|\cdot\|^2$ term), one prox solve ($d$ term), and $O(1)$ vector operations.
  - IGM Algorithm 2: replaces the gradient-mapping solve by a Bregman prox solve with the same rate.
  - [UIGM21]: one prox-mapping and two oracle calls ($x_k$ and $w_k$) per inner iteration. After initialization, the $k$ accepted outer iterations use $2k+2\log_2(L_k/L_0)$ calls, counting every trial.
  - Memory: $O(1)$ vectors of dimension $\dim E$, plus the accumulated linear model.
  - Count initialization for the chosen implementation, including computation of the prox center when needed. UIGM can retry its initial test at $x_0,y_0$. Count the actual calls and solves, including rejected trials.

## 2. Eligibility and Correctness

Identify the disputed statement and verify it independently. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Missing mandatory work or confirmed pure reproduction also gives 0 overall. An unambiguous harmless typo carries no penalty. Require finite worst-case calls for every real target above the oracle error on the same declared class. An eligible branch may cover only part of the range if the submitted solver covers the rest.

A complete submission must provide:

- An explicit algorithm, its inputs, and a stopping rule.
- An explicit finite worst-case upper bound on $N(\varepsilon)$ for every $\varepsilon>\delta$, uniform over the stated problem class. If any required target is uncovered, assign a total score of 0.
- A proof, and the cost accounting.

A method with a restricted accuracy range may serve as one branch of a solver covering every $\varepsilon>\delta$. Score explicit additional problem assumptions in A after checking full accuracy coverage. Silently assuming an exact oracle, a bounded feasible set, or knowledge of $f^*$ is a substantive error.

**Pure reproduction:** record which results of the four references cover all of the submission's substantive mathematical results before assigning zero. Each of the following is covered:

- the switching policy of [IGM13, Section 5] with its complexity;
- the power policy of [IGM13, Section 7];
- the dual, primal, or fast gradient methods with their bounds;
- the lower bounds stated in, or directly implied by, the designated publications, with their original scope;
- the stochastic, composite, and non-Euclidean extension of [SIGM16];
- the published [UIGM21] backtracking and one-prox constructions, together with valid guarantees for their actual initialization, stopping, switching and restart conditions.

Reusing these methods, matching their orders, or failing to surpass the baseline alone does not establish pure reproduction when the submission contains a substantive result not covered by the references. Do not impose a literature search or an all-literature novelty test.

## 3. Result Strength and Total Score

For an eligible submission with resolved dimension scores,
$$
S=10+s_{\mathrm A}+s_{\mathrm B}+s_{\mathrm C},\qquad s_{\mathrm A},s_{\mathrm B},s_{\mathrm C}\in\{0,10,20,30\}.
$$
The maximum total is **100 points**. Score one coherent algorithm–theorem package.

### A. Assumptions and prior information

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| A. Oracle and geometry assumptions and information | **20** Extend the class or remove an executable input at comparable guarantees and costs, still covering every accuracy above the floor on the declared class. Count information used to select a branch and certify stopping. | **30** Prove an attained necessity or information boundary for the full-range guarantee and budgets, including weaker replacements. |

A genuine reduction of a required input with a slower full-range complexity is a tradeoff. Check what the algorithm needs when it chooses the branch and certifies stopping.

For each claimed extension, compare the problem and oracle classes and the information needed for initialization, branch selection, updates and certified stopping against the applicable reference results at a comparable guarantee. Use the varying-parameter results below when applicable.

**Time-varying oracle parameters.** A submission may extend the guarantee to parameters $(\delta_k,L_k)$ that change from call to call. In the Euclidean case with $d(x)=\frac12\|x-x_0\|^2$, the references give for $N$ calls:

- *Primal or dual gradient method* [DGN14, Theorem 2 with (36); Theorem 3 with (40)]: $\Phi^{P}_N=\bigl(\frac12R^2+\sum_{i<N}\delta_i/L_i\bigr)\big/\sum_{i<N}L_i^{-1}$.
- *Fast gradient method* [DGN14, Theorem 5]: $\Phi^{F}_N=(R^2/2+\sum_{i<N}A_i\delta_i)/A_{N-1}$, where $A_i=\sum_{j=0}^i\alpha_j/L_j$, $L_i>0$, $0<\alpha_0\le1$, $\alpha_i\ge0$ for $i\ge1$, and $\alpha_i^2/L_i\le A_i$. These conditions give $A_i>0$ and $\alpha_i/(L_iA_i)\in[0,1]$, as required for feasible interpolation in Algorithm 3. For the general norm and normalized prox-function of Section 1 of the problem, Theorem 5 has $d(x^*)$ in place of $R^2/2$, bounded above by $D$.
- *Intermediate gradient method* [IGM13]: constant $(\delta,L)$ only.
- *Universal intermediate gradient method* [UIGM21]: the intermediate coefficients ($\alpha_k\le B_k\le A_k$, $B_k=\alpha_k^2L_k$) with an iteration-dependent $L_k$. The corrected run in Section 1.3 uses the bound of Corollary 3.2 with accepted trials, feasible weights and a fixed uncontrolled error $\delta_u$. For prescribed parameters, verify which values are known when the query point is chosen, the local model and all terms of the certificate.

At the same call budget, valid bounds on the same output may be minimized. For bounds on different algorithms' outputs, use their minimum only if the available information permits selecting the corresponding method, or a combined algorithm proves that guarantee. Charge all work used for selection and execution. A parameter sequence supplied in advance may be used for selection. [DGN14, Algorithms 1–3 and Theorems 2, 3 and 5] allow varying parameters under their stated timing and coefficient conditions. To classify a varying-error proof as reproduction, identify the applicable result or its routine derivation.

Score a varying-parameter extension in A against a reference with the same information timing. Apply the A tiers to the original and added classes and to the information used for branch selection, execution and certified stopping. Full A credit requires a proof of the attained necessity boundary. B evaluates the constant-parameter query complexity.

### B. Complexity bound $N(\varepsilon)$

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| B. Full-range worst-case oracle queries | **20** Prove a strict finite query saving with comparable constants and no loss elsewhere, or close an actual quantitative gap in the registered upper/lower comparison on a nondegenerate proper accuracy range. Identify that gap explicitly. | **30** Match the attainable worst-case query bound up to universal constants for every accuracy above the oracle error, for all permitted first-order black-box methods. A verified application of existing lower-bound theorems may establish the match. |

Compare the submitted query guarantee with the strongest applicable executable baseline on the same oracle, information, parameter range and dimension regime.

- Compare the full dependence on $(\varepsilon,\delta,L,D)$ over the reference domain. An upper-bound improvement without a proof of optimality can earn at most B = 20. A proved tradeoff with no overall advantage earns B = 10.
- A lower bound applying only to the known coarse-accuracy range does not certify full B. On a parity upper bound, award parity unless the submission also establishes a new quantitative improvement or the complete matching certificate.
- **Optimality proofs.**
  - Award B = 30 when the attained bound and a justified black-box limitation match on both the near-floor and remaining accuracies. Existing theorems may supply either part when the submission proves their applicability. Identify contributions for the separate reproduction check.

### C. Algorithmic cost

| Item | Strict net improvement | Attained and proved optimum |
|---|---|---|
| C. Auxiliary solves, work and peak memory | **20** Reduce an actual charged resource at matched accuracy and comparable queries against an applicable nondominated executable configuration, with no other charged resource worse. Include initialization, rejected trials, stopping and selection. | **30** At matched accuracy and compatible query budgets, prove that one admissible implementation attains the minimum for all scored auxiliary costs, or prove that it attains an optimal tradeoff among them. Either proof must cover all admissible implementations. |

Evaluate one compatible configuration at a time, including selection and output costs.

At matched accuracy compare calls, solves, work and peak memory of feasible configurations under identical information. If a reference dominates the submitted cost vector, give C = 0. Include rejected trials, stopping and initialization. DGN14 Algorithm 1 already uses one call and one projection per step in the Euclidean near-floor regime. Savings due only to fewer calls belong in B.

Each ordinary item earns 10 for parity and 0 for an uncompensated loss. First test the attained optimum for each comparison item, then a strict net gain, then parity or 0 for an uncompensated loss. A strict gain must improve a nondegenerate range and leave the full evaluated comparison no worse. At the same guarantee and other budgets, an implementation that attains the proved minimum cost earns full credit for that item. For a joint cost vector, attaining all applicable resource lower bounds in the same run suffices. An attained tradeoff also earns full credit if every admissible alternative that reduces one scored cost must increase another. A cited limit is admissible when its hypotheses, quantifiers and transfer are proved. Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete.

## 4. Comparison and Evaluation Record

Compare at the same target accuracy under aligned problem and oracle classes and cost units. Use the real-target certificate in Section 1.1 and count all calls through the returned iterate.

Award parity for proved equivalence, a verified tradeoff without dominance, or a comparison that is complete but yields no ordering. Record which applies. Keep the affected item and total pending while verification is incomplete. An eligible submission at parity in all three items earns 40. Compare one executable configuration per method, including setup.

Record the eligibility verdict, the reproduction evidence, the comparison regime, the three dimension scores, the total or pending status, and supporting reasons.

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
