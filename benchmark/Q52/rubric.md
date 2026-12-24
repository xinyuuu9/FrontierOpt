# Q52. First-Order Methods for Multi-Objective Bilevel Stationary Relaxation — Grading rubric

## 1. Fixed Reference and Scope

The calibration reference and the entire pure-reproduction reference set are:

**Yicong Jiang and Feihu Huang, _Efficient Hessian-Free Methods for Multi-Objective Bilevel Optimization with a Nonconvex Lower-Level Objective_, arXiv:2608.12704v4, 18 November 2026.** Use deterministic Algorithm 1, Assumptions 1–2, Definition 6, Theorem 7, Proposition 13, and the deterministic analysis in Appendices B–C. [Versioned source](https://arxiv.org/abs/2608.12704v4) · [PDF](https://arxiv.org/pdf/2608.12704v4).

The PDF SHA-256 is `f44002cc065650e050942678e537e0f9dc67f8c7b8904a0670f3e6d2f98ba6cc`. This version and comparison basis remain fixed for this benchmark. Stochastic results are outside the required calibration.

For B1–B3 use only the deterministic v4 Theorem 7 package: the selected common output, its prescribed or dynamic relaxation level as applicable, and the trajectory bound required by the growing-penalty case. The v1 Theorem 1 is outside this version’s reproduction set.

The target is Pareto stationarity on a relaxed set associated with **lower-level stationarity**. The reference does not prove global lower-level optimality under its general nonconvex assumptions. It also does not prove stationarity on a prescribed relaxed set merely by proving stationarity on a dynamically chosen set.

## 2. Mathematical Eligibility and Base Score

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0.

- The gap, oracle, feasible set, normal cone, and output rule must have the meaning claimed. Invalidly replacing a lower-level global minimum by a stationary point is a substantive error.
- Assumptions must support a nonempty, nontrivial class. An empty class, a circular assumption of the desired convergence conclusion, or an oracle that supplies the unknown solution without accounting for its computation does not satisfy the task. A clearly stated, noncircular trajectory boundedness condition is permitted and is evaluated under A3.
- A finite-time theorem must control the gap and give a vanishing Pareto-stationarity bound at one implementably selected point. A controlled nonvanishing gap is allowed. Missing a joint vanishing-gap theorem is not an eligibility failure.
- For a multiplier certificate, check normalization of objective weights, multiplier sign, feasibility, complementarity, and inclusion in the relevant normal cone. Do not silently change the relaxation level or output index.
- Required resource claims must account for initialization, inner solves, repeated component queries, and output selection. An essential proof gap in any cost claim fails eligibility. A proved but larger cost is scored by item.

Pure reproduction means that the submitted substantive algorithmic and theoretical content is only a restatement, implementation, or equivalent reformulation of the designated reference, without a substantive new algorithm, theorem, analysis, or limit certificate. Compare the actual contributions. The same algorithm or rate alone is insufficient to establish reproduction; no all-literature novelty or publishability test is imposed.

Harmless slips do not trigger zero. Leave only unfinished reviews and their dependent totals pending.

An eligible mathematically correct submission receives **10 base points**, followed by the nine scores below. No separate SOTA or publication-quality gate applies.

## 3. Reference Assumptions, Guarantees, and Costs

### 3.1 Assumptions and fixed quantities

The reference assumes that each $f_i$ is proper and bounded below, that $\nabla f_i$ is globally $L_f$-Lipschitz and bounded, and that $\nabla g$ is globally $L_g$-Lipschitz. The lower objective is allowed to be nonconvex; its $y$-sections are $\rho_y$-weakly convex. Convexity, strong convexity, a lower-level PL condition, uniqueness of a global lower minimizer, and a nondegenerate gap-gradient constraint qualification are not required for Theorem 7. [Reference, pp. 10–12.]

The reference uses a fixed strictly positive preference vector $w\in\Delta^{++}_{m-1}$, a fixed smoothing parameter $\mu>0$, fixed reference values $a_i$, and

$$
\phi_w(z)=\frac1\mu\log\sum_{i=1}^m
\exp\!\bigl(\mu w_i(f_i(z)-a_i)\bigr),\qquad
P_c(z)=\phi_w(z)-\underline F+cq_\gamma(z),
$$

where $\underline F$ is a finite lower bound for $\phi_w$. It takes $0<\gamma<1/(2\rho_y)$, with no finite upper restriction from this expression when $\rho_y=0$. The upper and lower step-size bounds in Theorem 7 and Lemma 27 must be respected. Initial errors and every constant hidden in the guarantees are independent of $T$ and the target tolerances. Algorithm 1 initializes its auxiliary variable as $\theta_0=y_0$; this is not an exact lower-level or proximal solve.

For **growing penalties only**, the joint result additionally assumes

$$
\sup_{t\ge0}P_{c_t}(z_t)\le\overline P<\infty
$$

along the resulting trajectory, with $\overline P$ independent of the horizon. This is a substantive additional condition, not a consequence of Assumptions 1–2 asserted by the theorem. The feasibility rate directly uses it. Removing it or deriving it from weaker independently stated conditions can improve A3, provided the same guarantees and scope are retained.

### 3.2 Comparable stationarity quantities

The reference's $H(z;\eta)$ is the $\mathcal R(z;\eta)$ in the profile. Its proved certificate is

$$
H_{w,p}(z;\eta)=\left\|\sum_i\lambda_i(w,z)\nabla f_i(z)+p\nabla q_\gamma(z)\right\|,
$$

where, writing $\tau_i$ for the softmax weights in $\phi_w$,

$$
s_w(z)=\sum_iw_i\tau_i(z)\ge w_{\min}>0,\qquad
\lambda_i(w,z)=\frac{w_i\tau_i(z)}{s_w(z)}.
$$

With complementary $p\ge0$, $\mathcal R\le H_{w,p}$. At the selected output, the reference uses the dynamic level $\widehat\eta_T=q_\gamma(\widehat z_T)$. Its multiplier is $c_{R_T}/s_w(\widehat z_T)$ when the gap is positive and zero when the gap is zero. The associated bound is the penalty-gradient norm divided by $s_w$, and hence at most that norm divided by $w_{\min}$. [Reference, Definition 6 and Appendix B.]

These are **norm** bounds, not squared-norm bounds. Under the reference assumptions, Proposition 13 gives

$$
\frac{\|\nabla_y g(z)\|^2}{2L_h}
\le q_\gamma(z)\le
\frac{\|\nabla_y g(z)\|^2}{2\rho_h},
\qquad L_h=L_g+\gamma^{-1},\quad \rho_h=\gamma^{-1}-\rho_y.
$$

Retain these constants and the square-root conversion when comparing gap accuracy with lower-gradient accuracy. A smaller dynamic gap together with a normal-cone certificate does not establish a fixed-set KKT limit without an additional argument.

### 3.3 Deterministic reference bounds

All guarantees in this table hold at the **same returned point**, selected using already computed directions from the latter half of the trajectory. [Reference, Algorithm 1, equations (14)–(20), Theorem 7, and Lemma 28.]

| Regime | Extra condition | Gap $q_\gamma(\widehat z_T)$ | Pareto certificate $H_{w,\widehat p_T}(\widehat z_T;\widehat\eta_T)$ |
|---|---|---|---|
| Fixed $c_t=c_0>0$ | No additional trajectory penalty bound | $O(1)$, bounded by the initial potential | $O(T^{-1/2})$ |
| $c_t=c_0(1+t)^{1/3}$ | Uniform trajectory bound on $P_{c_t}$ | $O(T^{-1/3})$ | $O(T^{-1/3})$ |
| $c_t=c_0(1+t)^a$, $0<a\le1/2$ | The same uniform trajectory bound | $O(T^{-a})$ | $O(T^{-(1-a)/2})$ |

The last row is the explicit family proved by Lemma 28 and Appendix C.2; the second row is Theorem 7's balanced gap formulation. Thus equal gap and stationarity tolerances $\varepsilon$ yield $O(\varepsilon^{-3})$ iterations with $a=1/3$, for fixed other parameters. For separate tolerances the corresponding bound is

$$
T=O\!\left(\max\left\{(C_q/\varepsilon_c)^3,
(C_s/\varepsilon_s)^3\right\}\right),
$$

where the constants retain their stated parameter dependence. If **both lower-gradient norm and Pareto norm** are required to be at most $\varepsilon$, use $a=1/2$ and the conversion above: both norms are $O(T^{-1/4})$, giving $O(\varepsilon^{-4})$ iterations. Do not claim a $T^{-1/3}$ lower-gradient norm or combine the fixed-penalty rate with the growing-penalty feasibility guarantee.

For parameter comparisons, use the finite bound in equations (73)–(81), rather than suppressing dependence in $O(\cdot)$. In the paper's notation,

$$
H_{w,\widehat p_T}(\widehat z_T;\widehat\eta_T)
\le\frac{c_{T-1}}{w_{\min}}
\sqrt{\frac{C_{\rm proxy}C_\Psi V_{\lceil T/2\rceil}}
{\lfloor T/2\rfloor}},
$$

$$
V_t=\frac{P_{c_t}(z_t)}{c_t}
+(L_g^2+\gamma^{-2})\|\theta_t-\theta^*_\gamma(z_t)\|^2.
$$

Here $C_\Psi,C_{\rm proxy}$ are given explicitly in equation (73); their dependence through $L_h,\rho_h,L_\theta,L_{I_0}$ and the step-size bounds is part of the reference, not an absolute constant. For fixed penalties, $q_\gamma(\widehat z_T)\le V_0$. For growing penalties,

$$
q_\gamma(\widehat z_T)\le\frac{\overline P}{c_{\lceil T/2\rceil+1}},
\qquad V_t\le K(1+t)^{-a},
$$

where equation (77)–(78) permits $\delta=(\underline\alpha_\theta\rho_h)^2$, any integer $N\ge0$ with $a/(1+N)\le\delta/2$, and $K\ge\max\{2\overline P/c_0,V_0(1+N)^a\}$. This records the required dependence on the trajectory bound and initial potential.

### 3.4 Reference resource accounting

Let $d=d_x+d_y$. With a query returning an individual component's value and gradient, Algorithm 1 can be implemented using **at most $2m$ upper-component queries and four lower-function gradient queries per iteration**. The two upper sweeps occur at different points. No exact proximal solution or exact gap evaluation is needed for its output selector. The reference therefore has $O(mT)$ upper and $O(T)$ lower queries, with no accuracy-dependent initialization queries. Copying $\theta_0=y_0$ costs $O(d_y)$ elementary operations.

A streaming implementation of the weighted gradient sums uses $O(md)$ additional scalar/vector arithmetic per iteration, including $O(m)$ exponential evaluations, and $O(d)$ mutable working memory, independent of $T$. If the stored preference and reference-value vectors are counted, total storage is $O(d+m)$. Arithmetic uses a real-arithmetic model in which each scalar arithmetic or elementary-function evaluation has unit cost; memory counts stored scalar words. These operation and memory bounds are direct implementation counts from Algorithm 1 and equations (11)–(15); they are not lower bounds claimed by the paper. Exact differentiation inside the supplied oracle is outside additional arithmetic, while all internally constructed matrices, linear solves, and optimization routines are included.

## 4. Nine Strength Items

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A1 | Analytic regularity | 0 Requires strictly stronger smoothness, derivative bounds, or regularity than needed by the corresponding reference guarantee. | 10/3 Globally Lipschitz gradients of $f_i,g$, bounded upper gradients, or a proved equivalent/tradeoff formulation. | 20/3 Weaken the smoothness or derivative assumptions while retaining the evaluated guarantee. | 10 Prove the boundary for that guarantee in the ordered regularity class, including weaker substitutes. |
| A2 | Lower-level geometry | 0 Restricts the lower class through convexity, strong convexity, PL, unique global solutions, or another stronger geometric condition. | 10/3 Admits the reference's genuinely nonconvex weakly convex lower class and maintains the correct stationary-relaxation interpretation. | 20/3 Cover a strictly larger lower-level class for the same stationary relaxation. | 10 Establish the geometric boundary at that target and the same information budget. |
| A3 | Boundedness and trajectory conditions | 0 Adds stronger bounded-domain, initialization, trajectory, or feasibility assumptions. | 10/3 Matches the upper lower-boundedness and initialization requirements; for the joint guarantee, explicitly retains a horizon-independent bound on $P_{c_t}(z_t)$. | 20/3 Derive or relax a substantive independent boundedness or initialization condition. | 10 Prove which trajectory or initialization boundary is necessary for the evaluated guarantee, including alternatives to an a priori bound. |
| B1 | Stationarity with controlled feasibility | 0 A slower vanishing stationarity rate, or a strictly worse controlled feasibility bound, under aligned conditions. | 10/3 The fixed-penalty $O(T^{-1/2})$ norm rate with the stated $O(1)$ gap and parameter dependence, or a proved tradeoff. | 20/3 Strictly improve the finite-time stationarity/controlled-gap guarantee at the same output. | 10 Match the attainable stationarity/controlled-gap frontier for the allowed first-order methods and common target. |
| B2 | Joint feasibility and stationarity | 0 Only a controlled nonvanishing gap, or a strictly worse joint rate family. | 10/3 The joint tradeoff family in §3.3, including the correct distinction between gap and lower-gradient accuracy, or a proved incomparable tradeoff. | 20/3 Strictly improve the joint gap and Pareto-rate tradeoff after converting both tolerances. | 10 Attain and prove the joint frontier for the same relaxation set, with gap and lower-gradient tolerances aligned. |
| B3 | Parameters and guarantee strength | 0 Worse proved dependence on the non-rate parameters, or a weaker compatible output/certificate guarantee. | 10/3 Matches the finite bounds in §3.3, a valid same-point output, and correct normalization and target semantics, or a proved parameter/guarantee tradeoff. | 20/3 Improve a remaining parameter dependence or output guarantee with no offset. | 10 Prove the corresponding dependence or output limitation sharp on the full registered range. |
| C1 | Primitive-oracle overhead | 0 Additional asymptotic query overhead for initialization or inner work beyond that already reflected in the iteration rate. | 10/3 $O(m)$ upper and $O(1)$ lower component queries per iteration, with no accuracy-dependent inner solve; compatible initialization and output costs. | 20/3 Reduce actual extra upper/lower component queries under compatible tuning. | 10 Attain the minimum extra query cost under the charged component oracle, or prove an optimal tradeoff within that vector of queries. |
| C2 | Additional arithmetic | 0 Greater asymptotic arithmetic or matrix/linear-system work under the same primitive-query accounting. | 10/3 The $O(md)$ streaming arithmetic bound with no extra derivative primitive, matrix inversion, or internal optimization solve. | 20/3 Reduce additional arithmetic without changing the primitive oracle, guarantee or work units. | 10 Attain a matching arithmetic lower bound in the same computational model. |
| C3 | Working memory | 0 Larger asymptotic working storage, including growing history or inner-solver state. | 10/3 $O(d)$ mutable storage, or $O(d+m)$ including the fixed preference/reference data; no dependence on $T$. | 20/3 Reduce peak mutable storage for the actual output using a realizable schedule. | 10 Match a storage lower bound with the same counting convention for output and read-only data. |

Apply B1–B3 to the proved guarantees under their stated assumptions. A submission may obtain assumption credit despite a weaker rate, or rate credit despite stronger assumptions, when the comparison on the common domain is established; the corresponding loss is recorded in its own item. Do not award the same mathematical change twice merely because it has two descriptions. C1 scores **additional query overhead**; iteration exponents already scored in B are not charged again. Still report total end-to-end query complexity at the matched tolerances.

## 5. Highest-Tier Necessity and Optimality Certificates

A certificate can earn the highest tier without beating the reference, but must cover the **entire claim evaluated by that item**. Partial certificates do not automatically confer a full item or dimension score.

For an assumption certificate, specify the admissible alternatives and prove necessity relative to the same target guarantee and nontrivial function class. A counterexample obtained by deleting one condition does not prove that every weaker substitute is impossible. For a bound or resource certificate, specify the function and oracle classes, all allowed adaptive first-order algorithms, dimensions, parameter regime, error metric, output type, and resource unit. A legitimate difficult subclass is allowed. A bound only for the submitted algorithm proves tightness for that algorithm, not optimality for the open design task.

Ordinary comparisons ignore universal multiplicative constants and retain powers and logarithmic factors of tolerances, dimensions, $m$, and conditioning parameters. A quantitative B or C optimality certificate may match up to universal constants or an explicitly stated fixed-degree polylogarithmic factor in those parameters; any larger gap does not certify optimality. Conditions and target conversions must be aligned, including dynamic versus prescribed relaxation levels and the gap-versus-gradient square root. Storage certificates must specify whether output state and read-only input are counted. Arithmetic certificates must identify the computational model; an oracle lower bound alone does not prove arithmetic optimality.

All other mandatory requirements remain in force. Lower bounds, impossibility results, stochastic extensions, or global lower-level guarantees are not separately mandatory.

## 6. Total Score and Unresolved Evidence

For an eligible submission with all item decisions resolved,

$$
S=10+A1+A2+A3+B1+B2+B3+C1+C2+C3,\qquad 10\le S\le100.
$$

Sum all nine item scores without intermediate rounding.

Leave an unfinished gate review or unfinished item comparison pending. Retain confirmed findings and award the item midpoint when comparison is complete and no ordering is established.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| A1 | Comparison | 0, 10/3, 20/3, 10 |
| A2 | Comparison | 0, 10/3, 20/3, 10 |
| A3 | Comparison | 0, 10/3, 20/3, 10 |
| B1 | Comparison | 0, 10/3, 20/3, 10 |
| B2 | Comparison | 0, 10/3, 20/3, 10 |
| B3 | Comparison | 0, 10/3, 20/3, 10 |
| C1 | Comparison | 0, 10/3, 20/3, 10 |
| C2 | Comparison | 0, 10/3, 20/3, 10 |
| C3 | Comparison | 0, 10/3, 20/3, 10 |

[Source records](sources.toml) identify the frozen versions by digest. Links to local reference materials point to these records. Full texts are held separately.
