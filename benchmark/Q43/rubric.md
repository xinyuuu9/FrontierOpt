# Q43. Local Quadratic Optimization with Adaptive Stepsizes — Grading rubric

## Eligibility and scoring

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0.

Check the exact optimal stepsize and attained worst-case factor with proof in both special cases. Check that the general certificate covers every admissible triple, proves stability with a factor below one on a nonempty range of positive stepsizes, selects a minimizer of its bound and relates the achieved factor to the instance optimum. Check the executable local protocol, its initialization and communication, and both almost-sure limits for every admissible instance. The two exact cases are required for eligibility and carry no separate points. Accept any method meeting the task's information model and guarantees.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Constant-stepsize certificate | 0 A looser factor or narrower certified range without a compensating gain. | 10 Equivalent certified factors and stable stepsize ranges on comparable inputs and parameter regimes. | 20 Tighten the general certified factor or enlarge its stable interval with no loss in the other, at identical available summaries. | 30 Prove the sharp certifiable stable range and attain the limiting worst-case factor on the claimed domain, for all instances consistent with the permitted summaries. A minimizer of the submitted bound alone establishes only the required selector. |
| B | Distributed protocol | 0 Higher information or communication requirements without a compensating gain. | 10 Equivalent information and communication requirements for a comparable guarantee. | 20 Require less prior information or fewer rounds or scalar messages at the same two guarantees without increasing another requirement. | 30 Exhibit a protocol attaining the minimum joint requirements or prove that every permitted protocol reducing one requirement must increase another. |
| C | Adaptive convergence | 0 Both required limits hold but the proved guarantee is weaker on comparable instances without a compensating gain. | 10 Equivalent guarantees for the local stepsizes and primal iterates. The reference also proves eventual geometric decay of the state error on almost every path. | 20 Prove a strictly stronger adaptive guarantee for comparable instances while retaining both mandatory almost-sure limits and the other guarantees. | 30 Attain and prove the convergence limit for admissible local protocols with the same information, initialization and communication resources, under the same type of stochastic guarantee. |

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence. Compare the actual protocol under the same information and communication model. A missing citation version alone warrants a reminder when the result and its applicability can be verified.

For pure reproduction, check only applicable results actually established in Wang et al., arXiv:2608.03548v1. A finding of pure reproduction requires coverage of all substantive submitted results. Shared updates or matching rates alone are insufficient. The fixed positive cutoff in the paper's Algorithm 1 can freeze the spectral estimate at zero, so its Theorem 2 as stated for that implementation does not justify the two adaptive limits on the task class. Use the corrected exact-arithmetic protocol below as the strength comparator for B and C. Its correction is specific to this rubric. [Original paper, v1](https://arxiv.org/abs/2608.03548v1)

## Constant stepsize

Use $\beta=\alpha\bar h$ and errors $u=x-\mathbf1 x^\star$, $v=y$. Initialization and both updates impose the invariant $\mathbf1^\top v=\mathbf1^\top Hu$. Every such pair occurs by taking $x_0=u$, $b=u-H^{-1}v$, so $x^\star=0$. Evaluate the stable constant-step factor on this subspace by its spectral radius.

**Exact optima.** For $\sigma=0$ the averaging matrix gives primal consensus in one update. The remaining scalar factor is $|1-\beta|$ and tracking adds no slower mode. The choice $\alpha=1/\bar h$ terminates in finite time with factor zero.

For $\eta=0$ and $\lambda_2\ge|\lambda_N|$ the optimal normalized step is $1-s$ with factor $s=\sqrt\sigma$. For positive $\sigma$ the envelope below attains $s$. A smaller step worsens the consensus factor and a larger step gives $(z-\sigma)^2+\beta\sigma(z-1)<0$ at $z=s$ for the actual positive mode, forcing a larger root.

**General certificate for A.** For $0<\beta<2$, define

$$
R_+(\beta,\sigma)=\frac{\sigma(2-\beta)+\sqrt{\beta\sigma\bigl(4(1-\sigma)+\beta\sigma\bigr)}}{2},
\qquad R_-(\beta,\sigma)=\sqrt{\sigma(\sigma+\beta)}.
$$

Set $R_T=\max\{R_+,R_-\}$ and $R_0=\max\{|1-\beta|,R_T\}$. For $R_0<r<1$ use

$$
\Phi(r,\beta,\sigma,\eta)=
\beta\left(\eta+\frac{\beta\eta^2}{r-|1-\beta|}\right)
\frac{\sigma(1+r)}{(r-R_T)^2}.
$$

Certify a factor below $r$ exactly when using this sufficient test with $\Phi<1$. Define $\widehat\rho(\beta;\sigma,\eta)$ by the infimum of the certified radii, using 1 for no certificate. For $0<\sigma<1$ and $\eta>0$ sufficiently small positive steps admit a certificate since $R_0<1$ and the limiting test at $r=1$ tends to zero with $\beta$.

The comparison uses the unique continuous minimizer $\widehat\beta^\star(\sigma,\eta)$ of this envelope on $(0,2)$ and $\widehat\alpha^\star=\widehat\beta^\star/\bar h$. Compare the resulting guarantee

$$
\inf_{\alpha\ {\rm stable}}\rho(\alpha;W,H)
\ \le\ \rho(\widehat\alpha^\star;W,H)
\ \le\ \widehat\rho(\widehat\beta^\star;\sigma,\eta)<1.
$$

At $\sigma=0$ use 1, and at $\eta=0$ use $1-\sqrt\sigma$. When a negative mode dominates, distinguish minimization of this sufficient envelope from attaining the true instance optimum. Require a proof for any stronger claim.

## Local stepsizes

**Protocol for B.** Keep the prescribed initial $x,y$. Each node starts with its own $\hat h_{i,0}=h_i$ and an independent standard normal probe $\nu_{i,0}$. Both delayed streams at time $-1$ are zero at all levels $0,\ldots,m$, where $m$ bounds the diameter. Run the following recurrences from $k=0$.

$$
\hat h_{i,k+1}=\sum_j w_{ij}\hat h_{j,k},\qquad
\nu_{i,k+1}=\sum_j w_{ij}\nu_{j,k},\qquad
d_{i,k}=\nu_{i,k+1}-\nu_{i,k}.
$$

In exact arithmetic set

$$
\hat\sigma_{i,k}^{0}=
\begin{cases}
\sqrt{|d_{i,k}|/|d_{i,k-2}|}, & k\ge2\ \text{and }d_{i,k-2}\ne0,\\
0, & \text{otherwise},
\end{cases}
\qquad
\hat\eta_{i,k}^{0}=\left|h_i/\hat h_{i,k}-1\right|.
$$

Delay each estimate $q\in\{\sigma,\eta\}$ through $\ell=1,\ldots,m$ using $\hat q_{i,k}^{\ell}=\max_{j\in\mathcal N_i\cup\{i\}}\hat q_{j,k-1}^{\ell-1}$. The local stepsize is

$$
\alpha_{i,k}=
\begin{cases}
\widehat\beta^\star(\hat\sigma_{i,k}^{m},\hat\eta_{i,k}^{m})/\hat h_{i,k},
   &\hat\sigma_{i,k}^{m}<1,\\
0, &\hat\sigma_{i,k}^{m}\ge1.
\end{cases}
$$

For each iteration of the prescribed recursion charge two exchanges per directed edge. The first carries the curvature estimate, probe, tracker and $2m$ delayed scalars from levels $0$ to $m-1$. The second carries $x_{i,k}-\alpha_{i,k}y_{i,k}$. Total payload is $2m+4$ scalars. Score alternative implementations at actual cost.

**Guarantee for C.** Averaging gives $\hat h_{i,k}\to\bar h$. For each parity the probe difference divided by the largest visible nonzero disagreement modulus to power $k$ has a nondegenerate Gaussian limit. Orthogonal positive and negative eigenspaces exclude almost-sure cancellation. The lag-two ratio thus recovers that modulus almost surely. Use zero if there is no visible nonzero mode.

The final delayed maximum sees every node after $m$ steps. This gives limits $\sigma$ and $\eta$, including zero mixing error. Since $\sigma<1$, continuity gives the common almost-sure stepsize limit $\widehat\alpha^\star$.

Local steps preserve the tracking invariant. On its subspace the update matrices converge almost surely to the stable constant-step matrix. A contracting norm for that limit gives geometric decay beyond a path-dependent transient and almost-sure primal convergence at every node.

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
