# Q46. Gradient-Tracking Algorithm Design over Static Networks — Grading rubric

Evaluator-only companion to [the problem statement](problem.md).

## 1. Fixed Setting and Permitted Assumptions

Design a method with an explicit distributed gradient-tracking mechanism. Define its tracking state, initialization, the aggregate gradient quantity it tracks, and the invariant or tracking-error recursion that connects this state to the primal updates. Acceleration, additional memory, mixing schedules, and alternative correction mechanisms are allowed. Exact equality between the tracker average and the current average gradient at every iteration is not mandatory if a different tracking relation is rigorously justified. A method with no explicit gradient-tracking mechanism is outside this task.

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

### B1: Gradient-tracking reference

Use Song et al., OGT, arXiv:2110.05282v4 as the in-class reference for B/C, using the local-output conversion in Section 8. OPAPC (Kovalev et al., NeurIPS 2020, Algorithm 2 / Corollary 1) supplies unrestricted first-order context and reproduction checks only; it is not the scoring baseline for this mechanism-restricted task.

### Supplemental references

[Song et al., Optimal Gradient Tracking for Decentralized Optimization, arXiv:2110.05282v4](https://arxiv.org/html/2110.05282v4) supplies the B/C comparison and is included in the reproduction check. Its expected gradient-query count and communication-round count have the orders

$$
N_\nabla=O\!\left(\sqrt\kappa\log\frac1\varepsilon\right),
\qquad
R_{\mathrm{comm}}=O\!\left(\sqrt{\kappa/\theta}\log\frac1\varepsilon\right),
$$

under its expected-Lyapunov accuracy convention. Its positive-semidefinite mixing requirement can be accommodated using $\widetilde W=(I+W)/2$, whose spectral gap is at least $(1-\sigma)/2$. Use the initialization, randomness, declared output and absolute-error conversion in Section 8 when scoring B/C.

[Scaman et al. (2017)](https://proceedings.mlr.press/v70/scaman17a.html) provides relevant lower-bound context. Do not identify a dual-oracle operation with a local gradient query, or apply a lower bound beyond its stated algorithm/oracle model.

B0 is diagnostic; OPAPC is context only; B/C scoring uses the OGT package and local-output conversion in Section 8. Additional subclass references may provide context, but do not change this version's scoring baseline or designated reproduction-check set. Do not combine resource minima from different algorithms into a fictitious jointly achievable baseline.

### Designated reproduction-check set

The reproduction check uses the four papers cited above in the following fixed versions:

- Tian, Chai, and Xu (AugDGM): arXiv:2607.23601v1.
- Kovalev et al. (including OPAPC): NeurIPS 2020 proceedings version.
- Song et al. (OGT): arXiv:2110.05282v4.
- Scaman et al.: ICML 2017, PMLR 70:3027–3036.

Scoring retains the B0/B1 roles and comparison rules above. Inclusion in this reproduction-check set does not change a paper's scoring role. Later publications or revisions do not expand the set for this benchmark version.

## 3. Eligibility and Correctness

Award the base score once all mandatory conclusions of the selected route have valid proofs and the designated reproduction check passes or is inapplicable. An independently confirmed substantive mathematical error or essential proof gap anywhere in the submission gives a total of 0. Confirmed missing mandatory content or pure reproduction also gives a total of 0.

Award **10 base points** only to a complete, correct submission passing these checks. It must supply the algorithm, initialization, parameters and assumptions, a quantitative convergence theorem with a self-contained proof, and the required cost accounting. The proof must justify implementability, convergence, parameter restrictions, and claimed costs. Numerical experiments or quadratic-only evidence cannot prove a general nonlinear theorem. Complete results within the permitted restricted settings remain eligible; weaker results are reflected in the dimension scores.

**Pure reproduction:** assess only against the designated reference set above and record which reference results cover all of the submission's substantive mathematical results before assigning zero. Reusing an algorithm, citing a theorem, or reproducing an auxiliary lemma alone does not make the whole submission pure reproduction. The same complexity order or failure to surpass the baseline alone does not establish reproduction. Judge mathematical coverage rather than textual similarity. Do not impose a literature search or an all-literature novelty test.

## 4. Score: 10 + A + B + C

For each item, check the attained optimum first and then strict net improvement on the common domain. An existing limit theorem can certify the submission’s attained result if its hypotheses, quantifiers, output and budgets apply. Award parity for equivalence, a proved tradeoff without dominance, or an ordering still undetermined after completed comparison. Record which applies. Unfinished verification leaves the item and total pending. With 10 base points, all items at parity total 40, all at strict improvement total 70, and all at their proved limits total 100.

For a jointly scored cost, full credit is earned by one implementation attaining the applicable resource minima or by an attainable cost vector for which every admissible further saving requires an increase in another scored resource. An isolated component lower bound leaves the whole item at the best level independently proved. For separately scored resources, assess each on its own evidence.

**Meaning of the three dimensions.** A evaluates admissible instances and prior information required for the fixed target guarantee. B evaluates the proved error-versus-resource guarantee, including its prefactor, parameter regime and guarantee type. C evaluates the implementation resources needed for a comparable guarantee: gradient queries, sequential communication, payload and memory. Keep each cost component explicit and do not rank expected and deterministic budgets as interchangeable. The registered comparison algorithm, not necessarily the historical source paper, defines the B/C equivalence tier.

Use the aligned OGT comparison for B and C and record the theorem and its common domain.

| Item | Metric | Weaker or unsupported | Parity | Strict net improvement | Attained and proved optimal |
| --- | --- | --- | --- | --- | --- |
| A | Assumptions and prior information | 0 Strictly smaller admissible class or stronger information requirements | 10 Equivalent scope and information requirements, or a proved tradeoff marked I | 20 Broaden the function/network class or reduce prior information with the same proved target and no offset. | 30 Establish the necessity boundary in the registered comparison hierarchy, including weaker substitutes at the same target and budgets. |
| B | Convergence guarantee | 0 Strictly weaker guarantee on the common domain under comparable resources | 10 Equivalent guarantee, or a proved tradeoff marked I | 20 Strictly improve the complete bound on the same node-primal error and probabilistic criterion over compatible network/function parameters. | 30 Attain and prove the best error or rate within the eligible explicit tracking method class and compatible resource and network ranges. |
| C | Algorithmic cost | 0 Greater resources for an equivalent guarantee, with no compensating saving | 10 Equivalent costs, or a proved resource tradeoff marked I | 20 Reduce matched-accuracy local gradients, rounds, payload, arithmetic or peak storage without increasing any other scored cost. | 30 Attain the joint minimum or a proved optimal tradeoff over legal neighbor protocols for the same node-primal guarantee. |

**Necessity and optimality:** a certificate must cover the full evaluated dimension and specify the metric, target guarantee, problem and algorithm classes, parameter range, and constant or logarithmic-factor tolerance. A certificate satisfying the highest-tier criterion takes priority over lower tiers and need not establish a strict improvement over the baseline. Tightness for a fixed algorithm does not establish optimality over the allowed algorithm class; a valid hard subclass may support a lower bound. Showing that an assumption cannot simply be deleted does not rule out weaker replacements, and a lower bound on one resource does not establish optimality of the full cost dimension. Lower bounds and tight examples remain optional and earn no separate bonus; all other mandatory requirements still apply.

Application rules:

1. For A, compare the submitted admissible class and required information with the task's reference setting. For B and C, compare on a common domain with the aligned OGT baseline; do not award improvement merely because assumptions became stronger.
2. Report gradient queries per agent (maximum over agents), sequential communication rounds, transmitted vector counts, and local memory. Include initialization, preprocessing, and inner iterations. Specify message volume per edge or across the network consistently.
3. Use the task's absolute accuracy $E_k\le\varepsilon$, with initialization dependence explicit. Expected, high-probability, and deterministic bounds are not automatically interchangeable.
4. Evaluate B under comparable resource budgets and C for comparable guarantees. Do not score a bound and its algebraic inversion as two independent improvements. The same proof may support both dimensions when it establishes separately the full B guarantee criterion and the full C resource criterion; record those conclusions explicitly. This rule must not exclude a valid joint optimality certificate merely because its proof is shared.
5. Different parameter tradeoffs are not global dominance. Assign 10 for proved incomparability, mark it I, and report the score vector. A score containing I does not establish a strict ordering.
6. Award 10 when a completed comparison establishes equivalence, establishes a tradeoff without dominance, or leaves the ordering undetermined. Record which case applies. Keep an unfinished item and its total pending. An unspecified big-O constant does not establish improvement.
7. For submissions building on OGT, compare their substantive results with the cited OGT version for supplemental assessment and reproduction checks; B/C scores use the same aligned OGT implementation.

## 5. Comparison Alignment and Evaluation Record

Use the OGT implementation and accuracy conversion below; OPAPC is not the scoring baseline for this mechanism-restricted task. Check the submission's common parameter domain, initialization dependence, guarantee strength, and costs at the task's absolute accuracy. Asymptotic orders alone are insufficient for exact finite-time scoring; apply the completed-comparison and unfinished-review rules in Section 4.

For every submission record: principal result; admissible class; eligibility and correctness decision; reproduction evidence; OGT comparison domain; A/B/C scores; I or pending flags; comparison evidence; resource table; and reviewer notes. Report the total and dimension scores, or the unresolved status where applicable.

## 6. Common resource convention

Count gradient queries per agent and across the network, sequential communication rounds, transmitted vectors and local memory. Initialization and synchronization are included. An expected saving is not a deterministic query budget. Compare one implementable algorithm and parameter choice at a time; do not combine OPAPC and OGT counts.

## 7. Comparison safeguards

Use the applicable sharper registered bound, including its prefactor and costs, when judging strict improvement; exceeding only the conservative presentation factor does not suffice. For assumption extensions, score scope under A and specialize B/C comparisons to the common domain. Absence of a reference guarantee outside that domain is not itself a B/C improvement. Explicitly labeled conjectures are not asserted proved theorems. External standard results may be cited with their assumptions and applicability justified; novel steps require proof. Omitting only the citation version warrants a reminder with no loss of eligibility or points. A material misapplication of a cited result supporting a claim is a mathematical error.

An order-optimality certificate must match all stated problem-parameter and accuracy dependencies up to universal multiplicative constants, without suppressing unmatched logarithmic factors. Exact-constant optimality requires an exact matching lower bound. For C, the certificate must cover the evaluated query, communication, payload and memory requirements, or leave C on its ordinary comparison route. A certificate for B does not automatically establish C; record separate conclusions for each. A-necessity concerns the fixed reference guarantee, not a stronger target chosen solely by the submitter.

## 8. In-class OGT reference and alignment condition



Frozen official source: Song, Shi, Pu, Yan, *Optimal Gradient Tracking for Decentralized Optimization*, arXiv:2110.05282v4, submitted revision 20 April 2024. `tex/Main.tex:356–364,413–449` supplies local regularity, doubly stochastic symmetric PSD mixing and the explicit lazy transformation. From the profile's possibly indefinite W, W_tilde=(I+W)/2 is implementable with one original weighted sum and local average; it has gap theta>= (1−sigma)/2.

`Main.tex:1218–1234` and `Appendix.tex:59–110` specify initialization and the actual OGT implementation; `Main.tex:1273–1282` counts three vectors per communication round. Global Bernoulli choices must be synchronized (source common-random-seed explanation at `Main.tex:500–504`); common randomness or its setup is explicit, not a new free data oracle.

Theorem 2 at `Main.tex:1776–1810` gives an **expected Lyapunov** contraction, `L^{k+1}<=(1−r)L^k`, with r the minimum of six specified terms and explicit parameters `1798–1804`: tau=1/2, p=q=tilde_theta/60750, alpha=1/(45 sqrt(kappa)), gamma=4alpha/(4−4tau−3alpha), eta=tilde_theta sqrt(kappa)/(50000L), beta=mu eta/2. The graph-dependent tilde_theta is defined at 1142–1146. The complexity statement is relative accuracy `L^K<=epsilon_rel L^0`. Expected gradient complexity is O(sqrt(kappa) log(1/epsilon_rel)); communication complexity is O(sqrt(kappa/theta) log(1/epsilon_rel)). `Main.tex:1836–1837` expressly uses expected query counts.

Return the maintained local rows of $Y^K$. Let $\mathcal L^k$ be the expected nonnegative potential of Theorem 2, $b_Y=c_4\,32(1-\tau)/[\tau(4-\tau)]$, and $H=\max\{2\gamma/\mu,1/(n b_Y)\}$. The potential contains both $\mathbb E[f(\bar y^k)-f^\star]/\gamma$ and $b_Y\mathbb E\|\Pi Y^k\|_F^2$. By strong convexity and the mean/disagreement identity,
$$\mathbb E E_K\le H\mathcal L^0(1-r)^K.$$
Evaluate $\mathcal L^0$ at the source initialization, including gradient disagreement. Take $K=0$ if $H\mathcal L^0\le\varepsilon$, and otherwise take $\lceil\log(H\mathcal L^0/\varepsilon)/[-\log(1-r)]\rceil$. These are a priori counts. With cached gradients each node makes at most $1+K(p+q-pq)$ gradient queries in expectation and at most $1+K$ in the worst case. Charge one three-vector gossip round per outer step, any common-seed setup, $O((\deg_i+1)d)$ auxiliary arithmetic per step and $O(d+\deg_i)$ streamed working storage. Compare expected costs and expected error on the corresponding guarantee model.


### Source-specific diagnostic: DIGing

Theorem 1 of [Tian, Chai and Xu, arXiv:2607.23601v1](https://arxiv.org/abs/2607.23601v1) concerns

$$
x^{k+1}=Wx^k-\alpha y^k,\qquad
 y^{k+1}=Wy^k+g(x^{k+1})-g(x^k),\qquad y^0=g(x^0),
$$

with $W$ lifted by $I_d$. It reports

$$
\gamma_{\mathrm{DG}}^\star=
\frac{\sigma v+\sqrt{1+v-\sigma^2v}}{1+v},\qquad
\alpha^\star=\frac{1-\gamma_{\mathrm{DG}}^\star}{\mu},\quad v=\mu/L.
$$

The lower bound is within constant-stepsize DIGing, not all gradient-tracking methods. The two pre-existing vectors $x^k,y^k$ can be mixed in one communication round with two vector payloads; one fresh gradient per iteration is needed after initialization. Count rounds and vector payloads separately when comparing with the two-stage AugDGM diagnostic. Source Theorems 1 and 2 are both included in reproduction checks.

### Interpretation of full-score certificates

- **A = 30:** show that the evaluated assumptions/information are minimal for the benchmark target within the declared admissible hierarchy. Proving failure after deleting a condition is insufficient if weaker replacements remain unaddressed. Minimality within a self-selected stronger target or an arbitrarily restricted family does not establish full A-optimality.
- **B = 30:** provide an achievable guarantee and a matching impossibility bound for improving it across the admissible method class, with compatible parameter ranges and resource budgets. A fixed algorithm's worst case is not an algorithm-class lower bound.
- **C = 30:** At the same guarantee, prove the charged vector is jointly minimal or prove its attainable Pareto boundary. An individual resource lower bound only supports the conclusion it establishes about that vector.

A valid lower bound against a broader algorithm class also applies to the task's subclass, provided the instance, output, accuracy and access models align. A lower bound against a narrower class does not establish task-wide optimality.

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
