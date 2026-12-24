# Q11. Momentum Mechanisms for Decentralized Stochastic Bilevel Optimization — Grading rubric

An eligible submission earns **10 base points** plus **B** for the bound and **C** for implementation cost. The maximum is **100**. Grade the submitted mechanism, proof and implementation together at compatible parameter choices. [Task statement](problem.md)

## Registered comparison and published source

The expert v5 rubric fixes the following stochastic leading term and transient order for the Q11 reference implementation. Shuchen Zhu et al., *SPARKLE*, arXiv:2411.14166v3, report the corresponding orders for their Algorithm 1 in Theorem 1 and Corollary 1. This paper is the sole designated source for pure-reproduction checks. The registered leading term is
$$
O\!\left(\frac{\kappa^5\sigma}{\sqrt{nK}}\right).
$$
The registered transient order for comparing $n$ and the network parameters holds with the condition number, noise level and absorbed initialization quantities fixed.
$$
\mathcal T_{\rm SPARKLE}
=O\!\left(\max\{n^2\delta_x,\ n^3\delta_y,\ n^3\delta_z,
          n\hat\delta_x,\ n\hat\delta_y,\ n\hat\delta_z\}\right).
$$
For a source ED/EXTRA configuration covered by Corollary 2 with $W_x=W_y=W_z$, the reported simplification is $n^3/(1-\rho)^2$ in order. Use the full theorem and its coefficient definitions when the suppressed parameters vary. The applicable layer configurations and the assumptions for each simplification are part of the result. [Fixed paper, pp. 7–9](https://arxiv.org/pdf/2411.14166v3#page=7) · [Archived TeX](sources.toml)

**Reference update.** The v5 directions are $p_i^k=H_i^kz_i^k-b_i^k$ and $u_i^k=l_i^k-J_i^kz_i^k$. Both use the state before the current draws. The paper uses $l_i^k-J_i^kz_i^{k+1}$ in Algorithm 1. Use the expert v5 orders above directly as the comparison standard for this task. An answer must establish its own guarantee under its actual update and sampling law. [Published update and proof](sources.toml)

For each comparison, substitute the chosen per-layer matrices $(A_s,B_s,C_s)$ into the registered coefficients. Use separate justified constants for heterogeneous layers. The source simplifications that identify $W_y$ with $W_z$ apply only when those layers meet their stated restrictions. For $K\ge2$, take $T=K-1$ in the source average over $0,\ldots,T$ to obtain the task average over $0,\ldots,K-1$. Align tuning, initial terms and costs at this horizon. At $\sigma=0$, use the deterministic bound. An item and the dependent total remain pending only while evidence needed to score that submission is being checked. Use the finite-time expressions at the end of this rubric.

## Eligibility and evidence

1. Verify a specified single-loop mechanism, fixed-round vector-only implementation and an actual finite-time proof for $S_K=K^{-1}\sum_{k=0}^{K-1}\mathbb E\|\nabla\Phi(\bar x^k)\|^2$ on the claimed configurations. Check initialization, stochastic and deterministic regimes covered by the proof, achieved rate, transient analysis, accuracy $S_K\le\epsilon^2$ when claimed, and the required cost accounting. At the exact lower solution and auxiliary vector, the chain rule gives $\nabla\Phi(x)=\nabla_x f(x,y^\star(x))-\nabla_{xy}^2g(x,y^\star(x))z^\star(x)$ for the outer gradient. Compare each stochastic guarantee at the output and with the expectation specified in the task.
2. Check the mandatory guarantee under assumptions no stronger than Assumptions 1–5 and under the permitted operations. A restriction to identical layer configurations is handled under B. The task draws independent upper and lower samples, with fresh draws across agents and rounds. The lower-level $v_i^k,J_i^k,H_i^k$ may depend on one another through their shared draw. Check any changed estimator or use of extra samples under the available oracle law and charge every associated evaluation.
3. Award a total of **0** for confirmed missing mandatory content, a violation of the required model or assumption limit, pure reproduction, or a confirmed substantive mathematical error or essential gap anywhere in the submission. Identify the affected obligation. Harmless slips leave the score intact. A correct but slower rate is a possible B score of 0. An uncompensated resource increase using permitted operations is a possible C score of 0.
4. For pure reproduction, check whether all substantive submitted results follow directly or routinely from the designated source. The same algorithm, rate or complexity order alone is insufficient. When an external result is used, verify its identity, version, relevant hypotheses, quantifiers, conclusion, and any transfer to this task. Give credit for independent analysis, including a proved application of an existing limit together with attainment. No literature survey is required.

## B. Stationarity bound and transient order

Compare the complete finite-time bound at the same metric, layer configurations, parameter domain and budgets. Use a single compatible implementation and tuning. Record effects on $n$, all relevant gaps, $\sigma,\kappa$, dimension and initialization. Goal A allows any polynomial in $\kappa$ in the stochastic leading term and targets $O(1/K)$ in the deterministic regime. At $\sigma>0$, compare the threshold at which the transient terms reach or fall below the order of the leading term. Evaluate the tiers from strongest to weakest.

| B | Evidence |
| ---: | --- |
| **50** | Goal A and a unified heterogeneous guarantee with justified per-layer constants are established. The submitted method attains a transient order and the proof shows that the entire allowed class of momentum mechanisms at the same budgets cannot improve that order. Check the match over the registered parameters, including parameter-dependent logarithms. An applicable existing lower bound may establish necessity. An attained optimum can match the reference. |
| **35** | Goal A is attained. At matched budgets, a unified proof for heterogeneous configurations establishes a strict T1, T2 or T3 transient gain attributable to momentum, with no offset over the comparison domain. Check the per-layer constants and a separation or ablation establishing attribution. A class-wide lower bound is optional for this tier. |
| **20** | Goal A is attained and the verified comparison gives parity, a proved parameter tradeoff on a common domain, or an ordering still undetermined after verification on comparable terms. Ordinary homogeneous-only results, mere reparameterizations of the reference momentum, and gains only in constants or logarithms earn at most 20. Check the evidence for this tier even when a cap applies. |
| **0** | A complete, valid bound is slower than Goal A, or its complete dependence is worse than the baseline without a compensating gain. |

A qualifying full-class optimality proof takes priority over the ordinary caps. A valid hard subclass may establish a worst-case lower bound for the full class if the matching upper bound has the required scope. Tightness for a fixed recursion, a class label or a network stability condition alone does not prove a transient limit. Compare any apparent gain obtained with more resources at a common budget before awarding a B improvement. A missing metric conversion or an unverified transfer of heterogeneous constants leaves the affected comparison pending while verification is open.

## C. Implementation cost

Use a single executable implementation at the same guarantee, on the same configurations and parameter domain. Compare the growth orders of per-agent communication rounds and vector-message volume per iteration, local calls per iteration to each oracle type, and peak memory. Check the reported initialization, internal work, per-agent and network totals at the claimed accuracy. Fewer iterations at the same per-step costs may improve B and reduce total work. Such a reduction alone does not improve C. Count each evaluation at each queried state, including evaluations using the same sample. Products $H_i^kz_i^k$ and $J_i^kz_i^k$ are local. Communication counts depend on the rounds, dimensions and actual recipients of the vector messages.

| C | Evidence |
| ---: | --- |
| **40** | The submitted implementation attains the proved minimum of the whole resource vector, for example by attaining each applicable lower bound, or proves an optimal cost tradeoff. For a tradeoff, prove that reducing any scored component would require increasing another over all admissible implementations at the same guarantee. The vector can have the same orders as the reference. |
| **25** | At least one scored component strictly improves in growth order and every other component is no worse on the comparison domain. |
| **10** | The verified resource orders match, there is a proved tradeoff without dominance, or the ordering remains undetermined after comparison on a common domain. Reducing a fixed two calls per node per iteration to one keeps this component at $\Theta(1)$. If everything else matches and no whole-vector optimality proof is given, award 10. |
| **0** | The resource vector has an uncompensated loss against the reference. The implementation remains eligible if it meets the task's model and mandatory requirements. |

A minimum for just one component can support a strict net saving or parity when the other components warrant it. Use the whole-vector evidence to assign the score. Charge actual constant-factor changes. A method that communicates a complete Hessian as part of its required protocol violates the vector-only rule and is ineligible.

**Executable accounting for the five listed configurations.** At a layer, write $s^k$ for its stacked primal state, $d_s^k$ for its dual state, $q_s^k$ for its input, and $\eta_{s,k}$ for its step size. The reference inputs for $y,z,x$ are respectively $v^k,p^k,r^{k+1}$. Storing $t_s^k=B_sd_s^k$ gives the equivalent updates
$$
s^{k+1}=C_ss^k-\eta_{s,k}A_sq_s^k-t_s^k,\qquad
t_s^{k+1}=t_s^k+B_s^2s^{k+1},\qquad t_s^0=0.
$$
Each of $A_s,C_s$ is $I,W_s$ or $W_s^2$. The operator $B_s^2$ is $I-W_s$ or $(I-W_s)^2$. Computing the three products separately takes at most six $W_s$–vector products per layer and iteration and permits different row choices across layers. With the permitted vector-product oracle, direct evaluation of the reference directions in a round uses three first-order quantities $l,b,v$ and two second-order products $Jz,Hz$ per agent from two sample draws. For rows (i)–(v), computing the products separately uses $m_s=3,2,6,5,4$ neighbor multiplications, respectively. A sequential schedule takes $\sum_s m_s$ rounds. If $d_z=d_y$ and $\deg_{s,i}$ counts the non-self neighbors with nonzero weights, agent $i$ sends $\sum_s m_s\deg_{s,i}d_s$ scalar entries per iteration. Sum over agents for the network volume. Streamed neighbor sums use $O(d_x+d_y)$ live vector storage per agent, plus $O(\sum_s\deg_{s,i})$ for stored row weights when charged. Include setup and multiply the recurring counts by the horizon for the claimed accuracy. For other tuples satisfying Assumption 3, verify the concrete implementation and the costs it incurs. These calculations give achievable upper bounds. For B and C, match the submitted implementation and its proved guarantee to this registered reference at the same accuracy and budgets. [Source implementation details, including the shared $y,z$ strategy in the published example](sources.toml)

## Aggregation

For an eligible submission, compute $10+B+C$ from the justified item scores. Both items at parity give **40**, both at the strict-improvement tier give **70**, and both at proved optima give **100**. For example, a verified B parity result with an uncompensated increase in legal local memory receives $10+20+0=30$. With B at parity, a proved minimum or optimal tradeoff for the whole cost vector receives $10+20+40=70$. Keep verified item scores when an independent comparison is pending and leave its dependent total pending.

## Whole-submission review (whole-submission/v1)

An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. This includes optional claims, examples, comparisons, cited results, cost estimates and alternative proofs, even if another argument establishes every required conclusion.

Judge the submission as written. Do not supply a new assumption, change a witness or domain, weaken a conclusion, or fill an essential proof step. A harmless local typo has a unique correction forced by the submitted text and changes no mathematical reasoning.

A missing optional result or an explicitly unused conjecture does not fail correctness. Unresolved verification keeps the dependent total pending unless a zero condition has been established.

Confirmed missing mandatory work gives a total of 0. Pure reproduction of the designated results also gives a total of 0.

## Score table

After eligibility, count 10 base points and add each item once. Sum before rounding. The maximum is 100 points. For a comparison item the four levels are uncompensated loss, parity, strict net improvement and attained proven optimality. Independent awards follow the task-specific conditions above.

| Item | Type | Permitted points |
| --- | --- | --- |
| B | Comparison | 0, 20, 35, 50 |
| C | Comparison | 0, 10, 25, 40 |

For pure reproduction, check only the explicitly designated results from [sources](sources.toml) published before this version was frozen. Other baselines are for strength only.

## Fixed comparison details

Use the following coefficient definitions when instantiating the published stochastic comparison. Let $M_s=O_s\Gamma_sO_s^{-1}$ be the transformed stable disagreement system for layer $s$. Write $D_s=\|O_s\|\|O_s^{-1}\|$, $h_s=\|\Lambda_{sa}\|$ for the disagreement block. With the corresponding invertible block $\Lambda_{sb}$,
$$
a_s=\|O_s\|\|O_s^{-1}\|\|\Lambda_{sa}\|,\qquad
b_s=\|\Lambda_{sb}^{-1}\|,\qquad
q_s=1-\|\Gamma_s\|>0.
$$
$$
\begin{aligned}
\delta_x&=(a_x/q_x)^2, &
\delta_s&=(D_s^2/q_s)^2h_s^2 &&(s=y,z),\\
\hat\delta_x&=\max\{(a_x^2b_x^2/q_x)^{2/3},\,a_xb_x/q_x,\,1\}, &
\hat\delta_s&=(D_sb_s/q_s)^{4/3}h_s &&(s=y,z).
\end{aligned}
$$
For positive noise, use the following finite-time terms on the domain of the published theorem with its regularity, initialization and step restrictions. Here $\zeta_0^s$ denotes its layer initialization term. Keep the supplied constants for smoothness, strong convexity and oracle moments.
$$
\begin{aligned}
S_T:=\frac1{T+1}\sum_{k=0}^{T}\mathbb E\|\nabla\Phi(\bar x^k)\|^2
\lesssim{}&\frac{\kappa^5\sigma}{\sqrt{nT}}
+\kappa^{16/3}(\delta_{y,1}+\delta_{z,1})\frac{\sigma^{2/3}}{T^{2/3}}\\
&+\kappa^{7/2}\delta_{x,1}\frac{\sigma^{1/2}}{T^{3/4}}
+(\kappa^{26/5}\delta_{y,2}+\kappa^6\delta_{z,2})\frac{\sigma^{2/5}}{T^{4/5}}\\
&+\frac{\kappa^{16/3}\delta_{y,3}+\kappa^{14/3}\delta_{z,3}+\kappa^{8/3}\delta_{x,3}+\kappa C_\alpha+\kappa^4C_\theta}{T}.
\end{aligned}
$$

| Coefficient | Source expression |
|---|---|
| $\delta_{s,1}$, $s=y,z$ | $(a_s^2/q_s)^{1/3}$ |
| $\delta_{x,1}$ | $(a_x/q_y)^{1/2}$, as printed |
| $\delta_{s,2}$, $s=y,z$ | $(a_s^2b_s^2/(nq_s^2))^{1/5}$ |
| $\delta_{s,3}$, $s=x,y,z$ | $(a_s^2b_s^2\zeta_0^s/q_s)^{1/3}$ |

$$
\begin{aligned}
C_\alpha={}&L_{\nabla\Phi}+\kappa^3\frac{a_xL}{q_x}
+\kappa^3L\sqrt{\frac{a_xb_x}{q_x}}
+\kappa^4\left(\frac{L_{g,1}^2}{\mu_g}+\frac{\sigma_{g,1}^2}{n\mu_g}\right)\\
&+\kappa^4\frac{a_yL_{g,1}}{q_y}
+\kappa^{9/2}L_{g,1}\sqrt{\frac{a_yb_y}{q_y}}
+\kappa^4\left(\mu_g+\frac{\mu_g^2\sigma_{g,1}^2}{nL_{g,1}^2}\right)\\
&+\kappa^6\frac{a_z\sqrt{L^2+q_z\sigma_{g,2}^2}}{q_z}
+\kappa^{11/2}L\sqrt{\frac{a_zb_z}{q_z}},\\
C_\theta={}&1+\frac{\sigma_{g,2}^2}{L^2}+\frac{\sigma_{g,2}^2}{nL_{g,1}^2}.
\end{aligned}
$$
The published finite-time bound suppresses initialization and smoothness constants. When those vary use the unsimplified initialization terms in Lemma 17, including the printed $\nabla_y g_i$ term in $\zeta_0^z$, and its horizon-dependent constant steps with $\beta,\gamma=\Theta(\kappa^4\alpha)$ under Assumptions 1–4. The printed $\delta_{x,1}$ uses $q_y$ and the transient expression for $\delta_x$ uses $q_x$. Keep the two contexts separate. The registered orders apply directly to the comparator. A claim about a changed update order, a deterministic limit or a varying absorbed parameter must justify the relevant transfer. Use the designated public theorem for its own scope. If an unresolved transfer affects the score, leave the affected item pending.
