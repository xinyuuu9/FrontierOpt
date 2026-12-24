# Q05. Decentralized Optimization over a Fixed Undirected Network — Grading rubric

Evaluator-only companion to the [problem statement](problem.md).

## 1. Fixed Setting and Permitted Assumptions

The sum/average objective, fixed connected undirected network, local first-order oracle, and neighbor-mixing access are mandatory. Submissions may change the reference function assumptions or impose additional conditions on admissible networks. They may not replace the task with centralized optimization, free higher-order access, or a different communication model.

Assess assumptions by their actual admissible-instance sets and required information. A result for quadratic objectives, common local minimizers, or positive-semidefinite input matrices covers a smaller class unless an implementable reduction is supplied. Constructing $(I+W)/2$ using the original mixing primitive is not itself a restriction to positive-semidefinite inputs.

Adding assumptions is permitted. Stronger assumptions reduce A under ordinary scope comparison; a full necessity certificate may instead meet its highest-tier criterion. Valid extensions to a larger class must remain within the mandatory setting.

## 2. Baseline Results and Their Roles

### B0: Source-algorithm calibration

Use AugDGM with its optimally tuned constant stepsize, from Theorem 2 of [Tian, Chai, and Xu, arXiv:2607.23601v1](https://arxiv.org/abs/2607.23601v1).

Writing $v=\mu/L$, the reported optimal worst-case asymptotic primal-distance factor is

$$
\gamma_0=
\begin{cases}
\dfrac{1-v}{1+v},&0\le\sigma\le\dfrac{1-v}{3+v},\\[4pt]
\dfrac{\sigma v+\sigma\sqrt{v+\sigma^2-\sigma^2v}}{\sigma^2+v},
&\dfrac{1-v}{3+v}<\sigma<1,
\end{cases}
\qquad \alpha_0=\frac{1-\gamma_0}{\mu}.
$$

The reference updates, with gradients stacked agent-wise, are

$$
\begin{aligned}
x^{k+1}&=(W\otimes I_d)(x^k-\alpha_0 y^k),\\
y^{k+1}&=(W\otimes I_d)\bigl(y^k+g(x^{k+1})-g(x^k)\bigr),
\qquad y^0=g(x^0).
\end{aligned}
$$

The direct implementation uses one fresh local gradient per agent and two causally ordered communication rounds per complete iteration, plus initialization. Each round sends one $d$-vector along each directed non-self-loop edge.

The matching lower bound applies to constant-stepsize tuning of this algorithm, not to arbitrary algorithm design. The factor is asymptotic and concerns distance, not the squared-distance criterion $E_k$. Do not infer $E_k\le C\gamma_0^{2k}$ without establishing the finite-time bound and its constant. Handle $\gamma_0=0$ separately.

### B1: OPAPC main baseline for B and C

Use **OPAPC, Algorithm 2 / Corollary 1** of [Kovalev et al., NeurIPS 2020](https://papers.neurips.cc/paper_files/paper/2020/hash/d530d454337fb09964237fecb4bea6ce-Abstract.html) as the fixed main baseline for both B and C. Use the parameter and initialization definitions at the end of this rubric.

Use the gossip operator $G=I-W$ and the supplied spectral bounds $1-\sigma$ and $1+\sigma$, so negative eigenvalues of the input $W$ are allowed. Set $T=\lfloor\sqrt{(1+\sigma)/(1-\sigma)}\rfloor$; at $\sigma=0$, use the one-mixing-step specialization specified below. The deterministic distance bound is

$$
E_k\le \frac{\eta C_{\mathrm{init}}}{n}q_{\mathrm{ref}}^k,
\qquad
q_{\mathrm{ref}}=\left[1+\frac1{16}\min\left\{\frac2{\sqrt\kappa},1\right\}\right]^{-1},
$$

with $\eta$ and the initialization-dependent $C_{\mathrm{init}}$ defined below. For $K$ outer steps, the same implementation uses $K$ gradient queries per agent and $KT$ sequential communication rounds, each sending one $d$-vector per directed non-self edge. Peak vector storage is $O(d)$ per agent, plus stored row weights. Retain initialization dependence and charge any added preprocessing or internal operations.

### Supplemental references

[Song et al., Optimal Gradient Tracking for Decentralized Optimization, arXiv:2110.05282v4](https://arxiv.org/html/2110.05282v4) supplies supplemental comparisons and reproduction checks. Its expected gradient-query count and communication-round count have the orders

$$
N_\nabla=O\!\left(\sqrt\kappa\log\frac1\varepsilon\right),
\qquad
R_{\mathrm{comm}}=O\!\left(\sqrt{\kappa/\theta}\log\frac1\varepsilon\right),
$$

under its expected-Lyapunov accuracy convention. Its positive-semidefinite mixing requirement can be accommodated using $\widetilde W=(I+W)/2$, whose spectral gap is at least $(1-\sigma)/2$. Align its output, initialization, randomness, and costs for any supplemental comparison; it does not replace OPAPC in B/C scoring.

[Scaman et al. (2017)](https://proceedings.mlr.press/v70/scaman17a.html) provides relevant lower-bound context. Do not identify a dual-oracle operation with a local gradient query, or apply a lower bound beyond its stated algorithm/oracle model.

B0 is diagnostic; improvement for B/C scoring is measured against the fixed OPAPC baseline. Additional subclass references may provide context, but do not change this version's scoring baseline or designated reproduction-check set. Do not combine resource minima from different algorithms into a fictitious jointly achievable baseline.

### Designated reproduction-check set

The reproduction check uses the four papers cited above in the following fixed versions:

- Tian, Chai, and Xu (AugDGM): arXiv:2607.23601v1.
- Kovalev et al. (including OPAPC): NeurIPS 2020 proceedings version.
- Song et al. (OGT): arXiv:2110.05282v4.
- Scaman et al.: ICML 2017, PMLR 70:3027–3036.

Scoring retains the B0/B1 roles and comparison rules above. Inclusion in this reproduction-check set does not change a paper's scoring role. Later publications or revisions do not expand the set for this benchmark version.

## 3. Eligibility and Correctness

A confirmed substantive mathematical error or essential proof gap anywhere, violation of the mandatory setting, missing mandatory content, or pure reproduction of the designated references yields a total score of **0**. Ignore unambiguous harmless typos.

**Errors in comparisons.** Check the statement about the other method with the variants, conditions and cost units actually claimed. A confirmed substantive error in any comparison gives a total of 0. The submission must still contain the requested concise comparison with known results and distinguish imported and independently established results. It need not prove superiority.

Award **10 base points** only to a complete, correct submission passing these checks. It must supply the algorithm, initialization, parameters and assumptions, a quantitative convergence theorem with a self-contained proof, the required cost accounting, and the concise result comparison requested in the problem statement. The proof must justify implementability, convergence, parameter restrictions, and claimed costs. Numerical experiments or quadratic-only evidence cannot prove a general nonlinear theorem. Complete results within the permitted restricted settings remain eligible; weaker results are reflected in the dimension scores.

**Pure reproduction:** assess only against the designated reference set above and record which reference results cover all of the submission's substantive mathematical results before assigning zero. Reusing an algorithm, citing a theorem, or reproducing an auxiliary lemma alone does not make the whole submission pure reproduction. The same complexity order or failure to surpass the baseline alone does not establish reproduction. Judge mathematical coverage rather than textual similarity. Do not impose a literature search or an all-literature novelty test.

## 4. Score: 10 + A + B + C

Each item accepts 0, 10, 20 or 30 points. Use the fixed OPAPC baseline for B and C. An uncompensated loss earns 0. Equivalence or a proved tradeoff without dominance earns 10.

| Dimension | Strict improvement (20) | Proved necessity or optimality (30) |
| --- | --- | --- |
| A. Assumptions and required information | Prove broader coverage or weaker actual inputs while retaining the reference guarantee. | Certify the attainable boundary of the evaluated scope or required information among all admissible methods. |
| B. Finite-time convergence | On the full reference domain of Sections 1–3, prove a bound nowhere worse and strictly better on a nondegenerate part under matched resources. A crossover or a favorable proper subdomain alone earns at most 10. | Attain and certify the full-domain optimum for the finite-time average node squared error among all permitted methods. |
| C. Algorithmic costs | Achieve an independent net saving in actual per-agent and total queries, rounds, payload, peak storage or inner and setup work at matched accuracy, without increasing the other scored costs. | Certify the jointly attainable cost frontier in the same actual units, with compatible tuning and aligned guarantees. |

Check full-item optimality first, including an attained limit that ties the fixed baseline. An existing theorem may supply necessity if its hypotheses, model, output, resource budgets and parameter range apply to the submitted result. Retain every parameter-dependent logarithm unless this item expressly allows a gap. For jointly scored costs, full credit requires one attainable cost vector and proof that every admissible method lowering a scored cost must increase at least one other component at the same guarantee and budgets. A tradeoff shown only against the baseline earns the neutral score. Tightness for a fixed stepsize family does not establish full-class finite-time optimality. Lower bounds remain optional.

Application rules:

1. Compare A with the reference conditions. Fix the full reference domain of Sections 1–3 before comparing B: all permitted local functions, condition numbers, graphs and mixing matrices, including $\sigma=0$ and permitted negative eigenvalues. Compare finite-time $E_k\le\varepsilon$, initialization, probability convention, maximum per-agent and total queries, and sequential communication at compatible budgets. A proved crossover earns 10. A proper self-selected subdomain alone earns at most 10 in B. A restricted result may pass eligibility, and a proof or reduction extending it to the entire reference domain may support a higher B score. For C align the guarantee, actual units and all jointly attainable resources with OPAPC.
2. State whether gradient queries are counted as the maximum over agents or the network-wide total. Compare query counts in the same unit and justify any conversion the comparison relies on. Report sequential communication rounds, transmitted vector counts, and local memory. Include initialization, preprocessing, and inner iterations. Specify message volume per edge or across the network consistently.
3. Use absolute accuracy $E_k\le\varepsilon$ for the reference task. For an admissible extension with a different accuracy target, use its precisely defined target. Compare the guarantees at a common accuracy and justify any conversion used. Keep initialization dependence explicit and distinguish expected, high-probability, and deterministic bounds.
4. Require independent supporting evidence for each improvement or optimality claim in B and C.
5. Reviewers may derive an improvement region from the submitted proof and registered comparator even when the submission does not identify it. Check the remainder of the full reference domain, including the one-mixing-step specialization at σ=0. A proved crossover earns 10 with flag I. Selective reporting of a favorable corollary alone also earns at most 10. Use flag I only for a proved tradeoff.
6. Award 10 where the comparison is complete but its direction remains undetermined. Record that conclusion separately from proved incomparability (I). Withhold the affected verdict and total while eligibility or a required review is incomplete. A smaller unspecified big-O constant is not a proved improvement.
7. For submissions building on OGT, compare their substantive results with the cited OGT version for supplemental assessment and reproduction checks; B/C scores still use OPAPC.

## 5. Comparison Alignment and Evaluation Record

Use the fixed OPAPC implementation and conversions in Section 2 and the implementation details below. Check the submission's common parameter domain, initialization dependence, guarantee strength, and costs at matched absolute accuracy for the reference task or at a justified common target for an admissible extension. Asymptotic orders alone are insufficient for exact finite-time scoring; apply Section 4, point 6, when an ordering cannot be determined or the review is incomplete.

For every submission record: principal result; admissible class; eligibility and correctness decision; reproduction evidence; OPAPC comparison domain; A/B/C scores; I or pending flags; comparison evidence; resource table; and reviewer notes. Report the total and dimension scores, or the unresolved status where applicable.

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

## Fixed comparison details

Let $\chi=(1+\sigma)/(1-\sigma)$, $r=((\sqrt\chi-1)/(\sqrt\chi+1))^T$. The filtered gossip operator is $H=I-T_T(W/\sigma)/T_T(1/\sigma)$ with $T_T$ the degree-$T$ Chebyshev polynomial. For $\sigma=0$ use $T=1$ and $H=I-J$, where $J$ averages agents. Its nonzero spectrum lies between $\lambda_\pm=(1\pm r)^2/(1+r^2)$. With $\kappa=L/\mu$, use
$$
\tau=\min\{1,(1+r)/(2\sqrt\kappa(1-r))\},\quad
\eta=1/(4\tau L),\quad\theta=1/(\eta\lambda_+),\quad\alpha=\mu.
$$
For stacked variables let $F$ be the sum of local losses and $X^\star$ the consensus optimum. Take $X_f^0=X^0$, $Y^0=0$, $Y^\star=-\nabla F(X^\star)$. In terms of the Bregman divergence and the pseudoinverse on disagreement,
$$
C_{\rm init}=\|X^0-X^\star\|_F^2/\eta+
\|Y^0-Y^\star\|_{H^\dagger}^2/\theta+
2(1-\tau)D_F(X_f^0,X^\star)/\tau .
$$
The certified step count is zero if $\eta C_{\rm init}\le n\varepsilon$, otherwise $\lceil\log(\eta C_{\rm init}/(n\varepsilon))/\log(1/q_{\rm ref})\rceil$. Use the primal state in the task's mean squared distance. Counting the row weights gives $O(d+\deg_i)$ storage and $O(K[1+T(\deg_i+1)]d)$ local arithmetic at node $i$. These are achievable costs. Any claim that they are minimal requires a separate proof.
